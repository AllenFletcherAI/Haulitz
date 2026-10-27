# Hard Safety Constraints (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 07

## 1. NEVER Rules
- **NEVER** write or commit API keys, database passwords, or private tokens into git-tracked files or repository history.
- **NEVER** write AI-extracted records directly into primary production ERP tables without prior deterministic validation.
- **NEVER** delete, comment out, or weaken failing verification tests to force a build to pass.
- **NEVER** permit an unverified shipping container number with an invalid ISO 6346 Modulo-11 check digit to receive a `VERIFIED_CLEAN` status.
- **NEVER** approve a customs shipment where declared Gross Weight is less than Net Weight.
- **NEVER** execute destructive database operations (`DROP TABLE`, `TRUNCATE TABLE`, `DELETE FROM`) against operational databases.

## 2. ALWAYS Rules
- **ALWAYS** compute and persist a SHA-256 cryptographic digest for every ingested document to satisfy GoBD § 147 AO compliance requirements.
- **ALWAYS** enforce the statutory ≤ 50 kg tare tolerance under ADSp 2017 and § 412 HGB when cross-auditing Bills of Lading against Packing Lists.
- **ALWAYS** generate a formal, pre-filled carrier discrepancy notice whenever cross-document discrepancies exceed statutory bounds.
- **ALWAYS** keep the user workspace aligned with Hick's law: exactly one dominant action per operational stage.
- **ALWAYS** record supervisor override justification, operator identity, and UTC timestamp in the immutable audit ledger before releasing a quarantine hold.

## 3. ONLY Rules
- **ONLY** write data into designated staging tables (`[dbo].[SIS_Staging_Shipments]`, `[dbo].[SIS_Staging_ReconciliationTriad]`).
- **ONLY** classify a document as `VERIFIED_CLEAN` when all 7 deterministic compliance checks pass with zero failures.
- **ONLY** run Docker containers under unprivileged, non-root system users (`gateway`, UID 1000) adhering to CIS security standards.
