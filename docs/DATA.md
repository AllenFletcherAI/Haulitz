# Data Architecture & Storage Schema (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 20

## 1. Storage Overview

S-Group Gateway uses a dual-layer data architecture:
1. **Local Forensic Ledger (`sgroup_gateway.db`):** An embedded SQLite database storing immutable audit logs, GoBD SHA-256 seals, supervisor overrides, and extraction snapshots.
2. **Enterprise Staging Buffer (`[dbo].[SIS_Staging_*]`):** Parameterized Transact-SQL tables on Microsoft SQL Server for downstream ERP consumption.

---

## 2. Relational Schema Definitions

### Table 1: `shipments` (SQLite Audit Ledger)
Stores historical document ingestions with cryptographic seals conforming to GoBD § 147 AO:
```sql
CREATE TABLE IF NOT EXISTS shipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shipment_ref TEXT UNIQUE NOT NULL,
    document_type TEXT NOT NULL,
    container_number TEXT,
    shipper TEXT,
    consignee TEXT,
    gross_weight_kg REAL,
    net_weight_kg REAL,
    total_amount REAL,
    currency TEXT DEFAULT 'EUR',
    incoterm TEXT,
    audit_status TEXT NOT NULL,         -- 'VERIFIED_CLEAN', 'QUARANTINE_HOLD', 'OVERRIDE_RELEASE'
    atlas_ready INTEGER DEFAULT 0,      -- 1 = Ready for German customs submission
    sha256 TEXT NOT NULL,               -- GoBD SHA-256 seal
    override_reason TEXT,               -- Documented supervisor justification
    override_operator TEXT,             -- Supervisor identity
    override_at TEXT,                   -- ISO-8601 UTC timestamp
    quarantine_reason TEXT,             -- Audit failure explanation
    file_size_bytes INTEGER,
    mime_type TEXT,
    document_preview_url TEXT,
    mssql_insert_statement TEXT,
    extracted_json TEXT,                -- Full extracted entity snapshot
    audit_json TEXT,                    -- Full 7-rule audit report snapshot
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table 2: `[dbo].[SIS_Staging_Shipments]` (MS-SQL Staging Table)
```sql
CREATE TABLE [dbo].[SIS_Staging_Shipments] (
    [StagingID]             INT IDENTITY(1,1) PRIMARY KEY,
    [ShipmentRef]           NVARCHAR(50)   NOT NULL,
    [ContainerNumber]       NVARCHAR(11)   NULL,
    [SealNumber]            NVARCHAR(30)   NULL,
    [GrossWeightKg]         DECIMAL(10,2)  NULL,
    [NetWeightKg]           DECIMAL(10,2)  NULL,
    [TotalPackages]         INT            NULL,
    [PackageType]           NVARCHAR(50)   NULL,
    [InvoiceTotal]          DECIMAL(12,2)  NULL,
    [CurrencyCode]          CHAR(3)        DEFAULT 'EUR',
    [Incoterm]              CHAR(3)        NULL,
    [OriginPort]            NVARCHAR(50)   NULL,
    [DestinationPort]       NVARCHAR(50)   NULL,
    [ShipperName]           NVARCHAR(200)  NULL,
    [ConsigneeName]         NVARCHAR(200)  NULL,
    [AuditStatus]           NVARCHAR(30)   NOT NULL,
    [AtlasReady]            BIT            DEFAULT 0,
    [Sha256Hash]            CHAR(64)       NOT NULL,
    [IngestedAtUtc]         DATETIME2      DEFAULT SYSUTCDATETIME()
);
```

### Table 3: `[dbo].[SIS_Staging_ReconciliationTriad]` (3-Way Cross-Audit Ledger)
```sql
CREATE TABLE [dbo].[SIS_Staging_ReconciliationTriad] (
    [AuditID]               INT IDENTITY(1,1) PRIMARY KEY,
    [ShipmentRef]           NVARCHAR(50)   NOT NULL UNIQUE,
    [ContainerNumber]       NVARCHAR(11)   NULL,
    [OverallStatus]         NVARCHAR(30)   NOT NULL,
    [AtlasReady]            BIT            DEFAULT 0,
    [DemurragePreventedEUR] DECIMAL(12,2)  DEFAULT 0.00,
    [WeightVarianceKg]      DECIMAL(10,2)  NULL,
    [CarrierClaimNotice]    NVARCHAR(MAX)  NULL,
    [ReconciledAtUtc]       DATETIME2      DEFAULT SYSUTCDATETIME()
);
```

---

## 3. Data Volume & Capacity Projections
- **Record Size:** ~2.5 KB per shipment row (including serialized JSON snapshots).
- **Annual Volume:** At 50,000 shipments per year, `sgroup_gateway.db` grows by approximately 125 MB annually.
- **Read / Write Ratio:** 80% Read (dispatcher queries, audits, reports) / 20% Write (initial document ingestions, supervisor overrides).
- **Access Control:** Append-only ledger. Records can never be updated or deleted through the user API. Only supervisor overrides append audit metadata.
