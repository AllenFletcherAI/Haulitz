# System Architecture Map (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 06

## 1. System Topology Overview

```mermaid
flowchart TD
    subgraph INTAKE["1. Document Ingestion Boundaries"]
        UI["Web Portal (Single Page App)<br/>Drag & Drop / Clipboard (Ctrl+V)"] --> EXT["Extraction Pipeline<br/>(Gemini Vision + Offline Fallback)"]
        API["REST API Clients<br/>(C# .NET 8 / Python / cURL)"] --> EXT
    end

    subgraph ENGINE["2. Deterministic Validation Engine"]
        EXT --> AUDIT{"Rules Evaluator"}
        AUDIT --> R1["ISO 6346 Modulo-11 Checksum"]
        AUDIT --> R2["Physical Mass Law (Gross >= Net)"]
        AUDIT --> R3["Line-Item Arithmetic Consistency"]
        AUDIT --> R4["Commercial Parties (Shipper & Consignee)"]
        AUDIT --> R5["Incoterms 2020 Compliance"]
        AUDIT --> R6["ISO 4217 Currency Validation"]
        AUDIT --> R7["Customs Tariff (HS/ATLAS) Syntax"]
    end

    subgraph PERSISTENCE["3. Persistence & ERP Staging Buffer"]
        R1 & R2 & R3 & R4 & R5 & R6 & R7 --> ROUTER{"Routing Decision"}
        ROUTER -->|"100% Pass"| CLEAN["VERIFIED_CLEAN<br/>ATLAS 9.1 Ready"]
        ROUTER -->|"Any Violation"| HOLD["QUARANTINE_HOLD<br/>Demurrage Shield Active"]
        CLEAN --> SQL_STAGE[("MS-SQL Server Staging<br/>[dbo].[SIS_Staging_Shipments]")]
        HOLD --> MEMO["ADSp 2017 Claim Notice Generator"]
        CLEAN & HOLD --> LEDGER[("Local Immutable Ledger<br/>sgroup_gateway.db (SQLite)")]
    end

    classDef clean fill:#065f46,stroke:#34d399,stroke-width:2px,color:#fff;
    classDef hold fill:#881337,stroke:#f43f5e,stroke-width:2px,color:#fff;
    classDef comp fill:#1e293b,stroke:#64748b,stroke-width:1px,color:#fff;
    class CLEAN clean;
    class HOLD hold;
    class UI,API,EXT,AUDIT,ROUTER,SQL_STAGE,MEMO,LEDGER comp;
```

## 2. Ingress & Egress Boundaries
- **Ingress Layer:** Port 8000 receives multipart file uploads (PDF, PNG, JPG, WebP) and JSON requests. File sizes are capped at 30 MB to prevent memory exhaustion.
- **Processing Layer:** FastAPI runs asynchronously on Python 3.11 with Pydantic v2 data models.
- **Validation Layer:** Evaluates all business rules deterministically in memory without external network calls.
- **Persistence Layer:**
  - Local Ledger: SQLite database (`sgroup_gateway.db`) stores immutable GoBD audit records with SHA-256 digests.
  - Staging Buffer: Emits parameterized Transact-SQL statements targeting Microsoft SQL Server tables (`[dbo].[SIS_Staging_Shipments]` and `[dbo].[SIS_Staging_ReconciliationTriad]`).

## 3. Component Inventory
- `app/main.py`: REST API routing, static file hosting, and health checks.
- `app/config.py`: Environment settings and company metadata.
- `app/models/schemas.py`: Pydantic schemas for extracted entities and audit results.
- `app/services/extractor.py`: Multimodal vision extraction with canonical fixture fallback.
- `app/services/audit.py`: Pure Python deterministic validation engine.
- `app/services/reconciler.py`: Three-way document cross-audit matrix and claim notice generator.
- `app/services/sql_generator.py`: T-SQL scripts and C# client driver generator.
- `app/services/database.py`: SQLite ledger persistence and seeding.
