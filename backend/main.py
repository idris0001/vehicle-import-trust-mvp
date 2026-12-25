import hashlib
import hmac
import json
import os
import re
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Vehicle Import Trust API (Prototype)", version="0.2.0")

VIN_REGEX = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")
ATTESTATION_SECRET = os.getenv("ATTESTATION_SECRET", "change-me-in-env").encode("utf-8")

# Mock authoritative registry for local MVP testing
VERIFIED_REGISTRY = {
    "KMHXX00XXXX000001": {"make": "Hyundai", "model": "Avante", "year": 2021, "export_cleared": False},
    "KNDJP3A50H7000002": {"make": "Kia", "model": "Sportage", "year": 2020, "export_cleared": True},
}

MILESTONE_ORDER = [
    "LISTED_VERIFIED",
    "INSPECTION_LOCKED",
    "IN_TRANSIT",
    "PORT_CLEARED",
    "DELIVERED",
]

CASES = {}


class TrustStatus(str, Enum):
    VERIFIED = "VERIFIED"
    REVIEW = "REVIEW"
    HIGH_RISK = "HIGH_RISK"


class VehicleVerifyRequest(BaseModel):
    case_id: str = Field(..., min_length=3)
    vin: str
    origin_country: str = "KR"
    destination_country: str = "NG"
    listed_price_usd: float = Field(..., gt=0)
    freight_estimate_usd: float = Field(..., ge=0)
    duty_tariff_estimate_usd: float = Field(..., ge=0)
    has_export_attestation: bool = False


class MilestoneUpdateRequest(BaseModel):
    next_state: str
    inspector_ref: str
    private_buyer_id: Optional[str] = None
    exporter_margin_usd: Optional[float] = None


class BuyerIntentRequest(BaseModel):
    buyer_alias: str = Field(..., description="Redacted handle shown to sellers")
    preferred_make: str
    preferred_model: str
    max_landed_budget_usd: float = Field(..., gt=0)
    target_days_to_buy: int = Field(..., ge=1, le=365)
    deposit_ready: bool = False
    clearing_agent_assigned: bool = False
    repeat_importer: bool = False


class VehicleListingSummary(BaseModel):
    vin: str
    make: str
    model: str
    estimated_landed_usd: float = Field(..., gt=0)
    risk_status: TrustStatus


class BuyerIntentMatchBody(BaseModel):
    buyer: BuyerIntentRequest
    listing: VehicleListingSummary


def compute_commitment(payload: dict) -> tuple[str, str]:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest()
    signature = hmac.new(ATTESTATION_SECRET, digest.encode("utf-8"), hashlib.sha256).hexdigest()
    return "0x" + digest, signature


@app.post("/v1/vehicles/verify")
def verify_vehicle(req: VehicleVerifyRequest):
    vin = req.vin.strip().upper()
    reasons: List[str] = []
    score = 0.10

    if not VIN_REGEX.match(vin):
        return {
            "case_id": req.case_id,
            "vin": vin,
            "trust_verdict": {
                "status": TrustStatus.HIGH_RISK,
                "risk_score": 0.95,
                "reason_codes": ["INVALID_VIN_FORMAT"],
            },
        }

    registry_hit = VERIFIED_REGISTRY.get(vin)
    if not registry_hit:
        score += 0.35
        reasons.append("VIN_NOT_IN_SEED_REGISTRY")
    elif not registry_hit["export_cleared"] and not req.has_export_attestation:
        score += 0.20
        reasons.append("EXPORT_CERT_PENDING_ATTESTATION")

    freight_ratio = req.freight_estimate_usd / max(req.listed_price_usd, 1.0)
    if freight_ratio > 0.25:
        score += 0.22
        reasons.append("FREIGHT_ESTIMATE_ABOVE_MEDIAN")

    score = round(min(score, 0.99), 2)
    if score >= 0.70:
        status = TrustStatus.HIGH_RISK
    elif score >= 0.30:
        status = TrustStatus.REVIEW
    else:
        status = TrustStatus.VERIFIED

    recorded_at = datetime.now(timezone.utc).isoformat()
    milestone_hash, server_sig = compute_commitment(
        {
            "case_id": req.case_id,
            "vin": vin,
            "prev_hash": "GENESIS",
            "state": "LISTED_VERIFIED",
            "score": score,
            "recorded_at": recorded_at,
        }
    )

    record = {
        "case_id": req.case_id,
        "vin": vin,
        "route": {
            "origin_country": req.origin_country.upper(),
            "destination_country": req.destination_country.upper(),
        },
        "trust_verdict": {
            "status": status,
            "risk_score": score,
            "reason_codes": reasons,
        },
        "milestone": {
            "current_state": "LISTED_VERIFIED",
            "previous_hash": "GENESIS",
            "commitment_hash": milestone_hash,
            "server_signature": server_sig,
            "recorded_at": recorded_at,
            "zk_proof_status": "SIMULATED_VALID",
            "private_fields_redacted": ["buyer_national_id", "exporter_margin_usd"],
        },
    }
    CASES[req.case_id] = record
    return record


@app.post("/v1/vehicles/{case_id}/milestones")
def update_milestone(case_id: str, body: MilestoneUpdateRequest):
    record = CASES.get(case_id)
    if not record:
        raise HTTPException(status_code=404, detail="Case not found")

    current = record["milestone"]["current_state"]
    curr_idx = MILESTONE_ORDER.index(current)
    if body.next_state not in MILESTONE_ORDER:
        raise HTTPException(status_code=400, detail="Invalid milestone state")

    next_idx = MILESTONE_ORDER.index(body.next_state)
    if next_idx != curr_idx + 1:
        raise HTTPException(
            status_code=409,
            detail=f"Invalid transition: {current} -> {body.next_state}",
        )

    prev_hash = record["milestone"]["commitment_hash"]
    recorded_at = datetime.now(timezone.utc).isoformat()
    # Redact sensitive fields before hashing commitment (never store raw secrets in record)
    commitment, server_sig = compute_commitment(
        {
            "case_id": case_id,
            "prev_hash": prev_hash,
            "next_state": body.next_state,
            "inspector_ref": body.inspector_ref,
            "recorded_at": recorded_at,
        }
    )

    record["milestone"] = {
        "current_state": body.next_state,
        "previous_hash": prev_hash,
        "commitment_hash": commitment,
        "server_signature": server_sig,
        "recorded_at": recorded_at,
        "zk_proof_status": "SIMULATED_VALID",
        "private_fields_redacted": ["buyer_national_id", "exporter_margin_usd"],
    }
    return record


@app.post("/v1/predict/buyer-intent")
def predict_buyer_intent(payload: BuyerIntentMatchBody):
    buyer = payload.buyer
    listing = payload.listing
    score = 0

    if buyer.preferred_make.lower() == listing.make.lower():
        score += 20
    if buyer.preferred_model.lower() == listing.model.lower():
        score += 15
    if buyer.max_landed_budget_usd >= listing.estimated_landed_usd:
        score += 25
    if buyer.target_days_to_buy <= 30:
        score += 15
    elif buyer.target_days_to_buy <= 60:
        score += 8
    if buyer.deposit_ready:
        score += 15
    if buyer.clearing_agent_assigned:
        score += 5
    if buyer.repeat_importer:
        score += 5

    if listing.risk_status == TrustStatus.HIGH_RISK:
        score = min(score, 39)

    tier = (
        "READY_TO_BUY" if score >= 75
        else "WARMING" if score >= 45
        else "BROWSING"
    )
    return {
        "vin": listing.vin.strip().upper(),
        "buyer_alias": buyer.buyer_alias,
        "intent_score": score,
        "readiness_tier": tier,
        "contact_redacted": tier != "READY_TO_BUY",
    }
