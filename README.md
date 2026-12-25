# Vehicle Import Trust MVP

Operated by **Alapo Unique Integrated Computers** (CAC Business Name No. BN 2747926, Nigeria), led by **Engr. I.A. Abdulhameed**, CEO & Founder (Ibadan, Oyo State, Nigeria).

Live Swagger docs: https://vehicle-import-trust-mvp.onrender.com/docs

## Live Capabilities

- Risk scoring and 17-character VIN validation across `KR -> NG` exports and `NG -> NG` domestic sales (`POST /v1/vehicles/verify`).
- Ordered 5-stage milestone hash chaining (`LISTED_VERIFIED -> INSPECTION_LOCKED -> IN_TRANSIT -> PORT_CLEARED -> DELIVERED`) using SHA-256 digests and HMAC-SHA256 server attestations (`POST /v1/vehicles/{case_id}/milestones`).
- Opt-in buyer readiness scoring (`READY_TO_BUY`, `WARMING`, `BROWSING`) via `POST /v1/predict/buyer-intent` with contact redaction below `READY_TO_BUY`.
- Android Retrofit client contract in `android/VehicleContract.kt`.

## Status & Ownership

SHA-256 hash chaining, HMAC-SHA256 server attestations, and buyer-intent scoring run live on Render; zero-knowledge proof fields remain simulated (`SIMULATED_VALID`). Developed independently in Nigeria without university or third-party laboratory IP.


## Contact

- Email: uniqueness2014@gmail.com
- GitHub: https://github.com/idris0001/
- LinkedIn: https://www.linkedin.com/in/idris-abdulhameed/
