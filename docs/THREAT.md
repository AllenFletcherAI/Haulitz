# Threat Modeling & Security Defenses (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 18

## 1. The 5 Attacker Profiles & Defensive Locks

| # | Attacker Profile | Attack Vector (The Door) | Potential Damage | Defensive Lock in S-Group Gateway |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Malicious Importer / Smuggler** | Submitting forged B/L with manipulated gross weights or forged container check digits | Smuggling undeclared cargo; customs seizure; terminal carrier fines | Deterministic ISO 6346 Modulo-11 validator halts forged numbers. Mass conservation rule catches negative tare weights. |
| **2** | **External Web Attacker** | Ingestion of weaponized PDF files, polyglots, or SQL injection strings in freight fields | Remote Code Execution; SQL injection into production ERP database | Strict typed Pydantic models. All SQL parameters use `sql_escape()` single-quote doubling. PDF processing isolates memory in ephemeral containers. |
| **3** | **Dishonest Carrier / Demurrage Trapper** | Charging false detention fees for documentation delays caused by carrier weight discrepancies | S-Group incurs €150–€350/day/container demurrage fees at Hamburg seaport | Automated 3-way reconciler isolates weight deltas > 50 kg before vessel arrival. Generates immediate ADSp 2017 Ziff. 19 formal reservation notice. |
| **4** | **Rogue Insider / Careless Dispatcher** | Deleting negative audit records or clearing quarantined holds without proper authorization | Loss of GoBD compliance; tax fines under § 147 AO; customs audits | SQLite ledger is append-only with immutable SHA-256 cryptographic digests. Overrides require documented justification logged with operator name and UTC timestamp. |
| **5** | **Cloud Denial-of-Service / Quota Exhaustion** | Flooding extraction endpoints to trigger AI rate limits (HTTP 429) | Operational paralysis at seaport hub gate-in | Deterministic canonical fixture fallbacks keyed by SHA-256 and byte sizes ensure 100% operational uptime even during complete cloud API outages. |

## 2. Secrets & Credential Management
- No API keys, database credentials, or private certificates are stored in source code.
- Runtime configuration relies strictly on environment variables loaded via `.env` and `pydantic-settings`.
- Docker containers run under an unprivileged user (`gateway`, UID 1000) with read-only root filesystems where applicable.
