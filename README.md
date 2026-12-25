Vehicle Import Trust MVP

Owner & Operator: Alapo Unique Integrated Computers (CAC Business Name No. BN 2747926, Nigeria)
Leadership: Engr. Idris Adedamola Abdulhameed, CEO & Founder (Ibadan, Oyo State, Nigeria)
Sector: Information & Communication — Cross-Border Trade Trust, AI Risk Scoring & Privacy-Preserving Verification
Prototype API and Android data contract extending idris0001/NAFDAC-AI-Fake-Drug-Checker (AI-06) from anti-counterfeit verification to cross-border vehicle import trust checks (e.g., Korea to Nigeria).

Included

• backend/main.py: FastAPI prototype with VIN format checks, seed registry lookup, risk/anomaly scoring (VERIFIED, REVIEW, HIGH_RISK), and sequential milestone transitions (LISTED_VERIFIED -> INSPECTION_LOCKED -> IN_TRANSIT -> PORT_CLEARED -> DELIVERED).
• android/VehicleContract.kt: Retrofit models and API interface.

Prototype Note

Milestone commitment hashes and ZKP fields are simulated for local prototype validation, with sensitive buyer/margin fields redacted from the response payload.

Q1 2027 Roadmap

• Replace simulated commitment hashes with SHA-256 hash chaining and signed server attestations across all five export stages.
• Add Korean export inspection fields (deregistration reference, mileage, accident and flood flags) to the scoring payload.
• Deploy a hosted FastAPI demo with live Swagger docs (/docs) and link a 60-second Android client walkthrough.

Ownership & Independence

Developed independently in Nigeria by Alapo Unique Integrated Computers (registered January 2, 2019; BN 2747926). Contains no university-owned or third-party laboratory intellectual property.

Contact

• Email: uniqueness2014@gmail.com
• GitHub: https://github.com/idris0001
• LinkedIn: https://www.linkedin.com/in/idris-abdulhameed/
