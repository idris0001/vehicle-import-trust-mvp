import hashlib
import json
import re
from enum import Enum
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Vehicle Import Trust API (Prototype)", version="0.1.0")

VIN_REGEX = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")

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


def compute_commitment(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True).encode("utf-8")
    return "0x" + hashlib.sha256(canonical).hexdigest()[:18]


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

    milestone_hash = compute_commitment(
        {"case_id": req.case_id, "vin": vin, "state": "LISTED_VERIFIED", "score": score}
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
            "commitment_hash": milestone_hash,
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

    # Redact sensitive fields before hashing commitment (never store raw secrets in record)
    commitment = compute_commitment(
        {
            "case_id": case_id,
            "prev_hash": record["milestone"]["commitment_hash"],
            "next_state": body.next_state,
            "inspector_ref": body.inspector_ref,
        }
    )

    record["milestone"] = {
        "current_state": body.next_state,
        "commitment_hash": commitment,
        "zk_proof_status": "SIMULATED_VALID",
        "private_fields_redacted": ["buyer_national_id", "exporter_margin_usd"],
    }
    return record
