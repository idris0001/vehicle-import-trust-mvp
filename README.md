# Vehicle Import Trust MVP

Prototype API and Android data contract extending `idris0001/NAFDAC-AI-Fake-Drug-Checker` (`AI-06`) from anti-counterfeit verification to cross-border vehicle import trust checks (e.g., Korea to Nigeria).

## Included
- `backend/main.py`: FastAPI prototype with VIN format checks, seed registry lookup, risk/anomaly scoring (`VERIFIED`, `REVIEW`, `HIGH_RISK`), and sequential milestone transitions (`LISTED_VERIFIED` -> `INSPECTION_LOCKED` -> `IN_TRANSIT` -> `PORT_CLEARED` -> `DELIVERED`).
- `android/VehicleContract.kt`: Retrofit models and API interface.

## Prototype Note
Milestone commitment hashes and ZKP fields are simulated for local prototype validation, with sensitive buyer/margin fields redacted from the response payload.
