package com.alapo.vehicletrust.data

import com.google.gson.annotations.SerializedName
import retrofit2.http.Body
import retrofit2.http.POST
import retrofit2.http.Path

data class VehicleVerifyRequest(
    @SerializedName("case_id") val caseId: String,
    val vin: String,
    @SerializedName("origin_country") val originCountry: String = "KR",
    @SerializedName("destination_country") val destinationCountry: String = "NG",
    @SerializedName("listed_price_usd") val listedPriceUsd: Double,
    @SerializedName("freight_estimate_usd") val freightEstimateUsd: Double,
    @SerializedName("duty_tariff_estimate_usd") val dutyTariffEstimateUsd: Double,
    @SerializedName("has_export_attestation") val hasExportAttestation: Boolean = false
)

data class TrustVerdict(
    val status: String, // VERIFIED | REVIEW | HIGH_RISK
    @SerializedName("risk_score") val riskScore: Double,
    @SerializedName("reason_codes") val reasonCodes: List<String>
)

data class MilestoneProof(
    @SerializedName("current_state") val currentState: String,
    @SerializedName("previous_hash") val previousHash: String,
    @SerializedName("commitment_hash") val commitmentHash: String,
    @SerializedName("server_signature") val serverSignature: String,
    @SerializedName("recorded_at") val recordedAt: String,
    @SerializedName("zk_proof_status") val zkProofStatus: String,
    @SerializedName("private_fields_redacted") val privateFieldsRedacted: List<String>
)

data class VehicleVerificationResponse(
    @SerializedName("case_id") val caseId: String,
    val vin: String,
    @SerializedName("trust_verdict") val trustVerdict: TrustVerdict,
    val milestone: MilestoneProof
)

data class MilestoneUpdateRequest(
    @SerializedName("next_state") val nextState: String,
    @SerializedName("inspector_ref") val inspectorRef: String
)

data class BuyerIntentRequest(
    @SerializedName("buyer_alias") val buyerAlias: String,
    @SerializedName("preferred_make") val preferredMake: String,
    @SerializedName("preferred_model") val preferredModel: String,
    @SerializedName("max_landed_budget_usd") val maxLandedBudgetUsd: Double,
    @SerializedName("target_days_to_buy") val targetDaysToBuy: Int,
    @SerializedName("deposit_ready") val depositReady: Boolean = false,
    @SerializedName("clearing_agent_assigned") val clearingAgentAssigned: Boolean = false,
    @SerializedName("repeat_importer") val repeatImporter: Boolean = false
)

data class VehicleListingSummary(
    val vin: String,
    val make: String,
    val model: String,
    @SerializedName("estimated_landed_usd") val estimatedLandedUsd: Double,
    @SerializedName("risk_status") val riskStatus: String
)

data class BuyerIntentMatchBody(
    val buyer: BuyerIntentRequest,
    val listing: VehicleListingSummary
)

data class BuyerIntentResponse(
    val vin: String,
    @SerializedName("buyer_alias") val buyerAlias: String,
    @SerializedName("intent_score") val intentScore: Int,
    @SerializedName("readiness_tier") val readinessTier: String,
    @SerializedName("contact_redacted") val contactRedacted: Boolean
)

interface VehicleApiService {
    @POST("/v1/vehicles/verify")
    suspend fun verifyVehicle(@Body request: VehicleVerifyRequest): VehicleVerificationResponse

    @POST("/v1/vehicles/{caseId}/milestones")
    suspend fun advanceMilestone(
        @Path("caseId") caseId: String,
        @Body request: MilestoneUpdateRequest
    ): VehicleVerificationResponse

    @POST("/v1/predict/buyer-intent")
    suspend fun predictBuyerIntent(
        @Body payload: BuyerIntentMatchBody
    ): BuyerIntentResponse
}
