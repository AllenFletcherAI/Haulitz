# Data Flow Path (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 04

## 1. Single-Document Ingestion Flow

```mermaid
sequenceDiagram
    autonumber
    actor Dispatcher as Logistics Operator
    participant UI as Web Frontend (app.js)
    participant API as FastAPI Ingestion Router
    participant Extractor as Extractor Engine
    participant Engine as Deterministic Auditor
    participant DB as SQLite Audit Ledger
    participant Stage as MS-SQL Staging Script

    Dispatcher->>UI: Drop freight document (PDF/Scan) or Ctrl+V
    UI->>API: POST /api/v1/documents/process (Multipart/form-data)
    API->>API: Compute SHA-256 hash & validate MIME type
    API->>Extractor: Extract entities (Gemini API or Canonical Fallback)
    Extractor-->>API: ExtractedDocument (Container, Weights, Items)
    API->>Engine: run_deterministic_audit(ExtractedDocument)
    Engine->>Engine: Run 7 Invariant Checks (ISO 6346, Mass, Math)
    Engine-->>API: AuditReport (Status, Checks, DemurrageRisk)
    API->>DB: Save immutable record (Ref, Hash, Status, Timestamp)
    API->>Stage: Generate T-SQL INSERT ([dbo].[SIS_Staging_Shipments])
    API-->>UI: ProcessedShipmentResponse JSON
    UI-->>Dispatcher: Display Stage 4 Status & Stage 5 T-SQL Output
```

## 2. Three-Way Reconciliation Cross-Audit Flow

```mermaid
sequenceDiagram
    autonumber
    actor Dispatcher as Logistics Operator
    participant UI as 3-Way Match Bay
    participant API as Reconcile Endpoint
    participant Reconciler as Cross-Audit Engine
    participant Claim as ADSp Notice Formatter

    Dispatcher->>UI: Upload Waybill (B/L) + Invoice + Packing List
    UI->>API: POST /api/v1/reconcile-live (or /reconcile-simulation)
    API->>Reconciler: Cross-audit container IDs, weights, and items
    alt Weight Delta <= 50 kg & Containers Match
        Reconciler-->>API: Status = PERFECT_MATCH, Averted Demurrage = €0.00
    else Weight Delta > 50 kg or Container Mismatch
        Reconciler->>Claim: Format ADSp 2017 & § 412 HGB Notice
        Claim-->>Reconciler: Formal claim draft with demurrage liability disclaimer
        Reconciler-->>API: Status = QUARANTINE_HOLD / DISCREPANCY_FLAGGED, Averted Demurrage = €1,250+
    end
    API-->>UI: ThreeWayReconciliationResult
    UI-->>Dispatcher: Render 4-Column Matrix & 1-Click Email Claim Memo
```

## 3. Operations Supervisor Override Flow
1. Operator navigates to Quarantine Console tab (`#tab-quarantine`).
2. Operator clicks **Override** on a held shipment.
3. Operator selects justification reason (e.g., "Letter of Indemnity on file") and enters operational justification notes.
4. UI calls `POST /api/v1/quarantine/override`.
5. Gateway writes audit log to `sgroup_gateway.db` with supervisor name, reason, and UTC timestamp.
6. Shipment status updates to `OVERRIDE_RELEASE` in ledger and frees shipment for ERP dispatch.
