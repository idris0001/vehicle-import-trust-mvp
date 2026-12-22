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
    @SerializedName("commitment_hash") val commitmentHash: String,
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

interface VehicleApiService {
    @POST("/v1/vehicles/verify")
    suspend fun verifyVehicle(@Body request: VehicleVerifyRequest): VehicleVerificationResponse

    @POST("/v1/vehicles/{caseId}/milestones")
    suspend fun advanceMilestone(
        @Path("caseId") caseId: String,
        @Body request: MilestoneUpdateRequest
    ): VehicleVerificationResponse
}
