# S-Group Gateway
### Automated Shipping Document Ingestion & Customs Compliance Verification

[![Production](https://img.shields.io/badge/Production-Live-22c55e?style=flat-square&logo=render&logoColor=white)](https://gateway.sgroup-logistics.de)
[![Uptime](https://img.shields.io/badge/Uptime-24%2F7%20Monitored-0284c7?style=flat-square&logo=uptimerobot&logoColor=white)](https://gateway.sgroup-logistics.de/health)
[![Port Hub](https://img.shields.io/badge/Port%20Hub-Hamburg%20(Schuppen%2037)-003366?style=flat-square)](https://www.sgroup-logistics.de)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-059669?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-0284c7?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![Compliance](https://img.shields.io/badge/Standard-ADSp%202017%20%7C%20ATLAS%209.1%20%7C%20ISO%206346-e11d48?style=flat-square)](https://www.spediteure.de/adsp/)

Developed for **[Schäfer & SIS Interlogistik GmbH](https://www.sgroup-logistics.de)** (brand: **S-Group** / **Schäfer & SIS Interlogistik®**)  
*Seaport Hub: Sachsenbrücke, Schuppen 37, D-20457 Hamburg (Unikai Seaport Terminal)*  
*Headquarters: Lotzenarbachstraße 1, D-57290 Neunkirchen · Commercial Register: Amtsgericht Siegen, HRB 3072*

---

> **Live Service:** [https://gateway.sgroup-logistics.de](https://gateway.sgroup-logistics.de)  
> **API Documentation (OpenAPI/Swagger):** [https://gateway.sgroup-logistics.de/docs](https://gateway.sgroup-logistics.de/docs)  
> **Health Probe:** [https://gateway.sgroup-logistics.de/health](https://gateway.sgroup-logistics.de/health)

---

## 1. Overview & Operational Scope

**S-Group Gateway** is an automated document processing and customs validation engine designed to ingest international seaport and intermodal freight documents (Ocean Bills of Lading, Air Waybills, Commercial Invoices, and Packing Lists), extract shipment entities, and validate them against logistics standards before ERP staging and German ATLAS 9.1 customs submission.

### Operational Objectives
1. **Demurrage & Detention Prevention:** Detects weight discrepancies, invalid container check digits, and missing HS/TARIC tariff classifications before ocean vessels arrive at port terminals (e.g., Hamburg CTA, CTB, CTT, Eurogate CTH, or Rotterdam), mitigating carrier detention charges (€150–€350/day).
2. **Dispatcher Workflow Automation:** Converts unstructured PDFs and document scans into verified structured records, eliminating manual re-keying into operational dispatch systems.
3. **Deterministic Rule Enforcement:** Document parsing is coupled with strict mathematical and legal validation (ISO 6346 Modulo-11, weight consistency under § 412 HGB, line-item arithmetic). Model outputs are never committed directly to operational tables without passing deterministic verification.
4. **ERP Integration:** Emits parameterized Transact-SQL statements and JSON payloads formatted for direct ingestion into S-Group's internal Microsoft SQL Server 2019/2022 database (`[dbo].[SIS_Staging_Shipments]`) and .NET backend.

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph INTAKE["1. Document Ingestion"]
        A["Scanned Ocean B/L<br/>Commercial Invoice<br/>Packing List"] --> B["Multimodal Vision Extraction<br/>Gemini API + Offline Fallback"]
        B --> C["Extracted Document Payload"]
    end

    subgraph VALIDATION["2. Deterministic Verification Pipeline"]
        C --> D{"Validation Rules"}
        D --> D1["ISO 6346 Modulo-11 Checksum"]
        D --> D2["Weight Consistency (Gross >= Net)"]
        D --> D3["Line-Item Cross-Sum Arithmetic"]
        D --> D4["Incoterms 2020 Syntax"]
        D --> D5["HS / TARIC Tariff Code Validation"]
    end

    subgraph DISPATCH["3. Routing & Persistence"]
        D1 --> DECISION{"Audit Evaluation"}
        D2 --> DECISION
        D3 --> DECISION
        D4 --> DECISION
        D5 --> DECISION
        DECISION -->|"All Rules Pass (100%)"| E["VERIFIED_CLEAN<br/>ATLAS 9.1 Pre-Clearance Ready"]
        DECISION -->|"Any Rule Violation"| F["QUARANTINE_HOLD<br/>Demurrage Warning Active<br/>ADSp 2017 Notice Generated"]
        E --> G[("MS-SQL Server 2022<br/>dbo.SIS_Staging_Shipments")]
        F --> H["Quarantine Management Console<br/>Discrepancy Notice to Carrier"]
    end

    classDef clean fill:#065f46,stroke:#34d399,stroke-width:2px,color:#fff;
    classDef hold fill:#881337,stroke:#f43f5e,stroke-width:2px,color:#fff;
    classDef core fill:#1e293b,stroke:#64748b,stroke-width:1px,color:#fff;
    class E clean;
    class F hold;
    class A,B,C,D,D1,D2,D3,D4,D5,DECISION,G,H core;
```

---

## 3. Core Validation Modules

### Three-Way Document Reconciliation
Cross-checks the primary ocean freight document set:
* **Transport Document (B/L)** vs. **Commercial Invoice** vs. **Packing List**
* Verifies container numbers, package quantities (Colli), gross and net weights, currencies, and Incoterms across all three documents.
* Automatically routes files to quarantine if cross-document variance thresholds are exceeded (e.g., > 50 kg weight variance).

### ISO 6346 Modulo-11 Container Validation
Implements the standard ISO 6346 checksum verification for 11-character intermodal shipping containers (4-letter owner/equipment code, 6-digit serial, 1 check digit). Prevents gate-in rejections and terminal fines at container facilities (Hamburg CTA/CTB/CTT/Eurogate, Bremerhaven NTB, Rotterdam ECT).

### Weight Consistency Verification (§ 412 HGB)
Validates that declared gross weights strictly exceed net weights across individual line items and document aggregates, adhering to shipper declaration rules under Section 412 of the German Commercial Code (HGB).

### Carrier Discrepancy Notice Generation (ADSp 2017)
When discrepancies are detected between carrier Bills of Lading and supplier commercial documents, the gateway produces a formal discrepancy memo citing **ADSp 2017 Section 19** and **§ 412 HGB**, allowing dispatchers to notify shipping lines immediately to halt demurrage accrual.

---

## 4. Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **API Framework** | FastAPI (Python 3.11) | Asynchronous REST API with Pydantic v2 validation |
| **Entity Extraction** | Google Gemini Vision API / Canonical Fallback | Structured multimodal OCR and key-value mapping with 100% offline uptime guarantee |
| **Validation Engine** | Pure Python | Deterministic ISO 6346, arithmetic, and trade code rule validation |
| **Persistence** | SQLite (`sgroup_gateway.db`) / MS-SQL Server | Local audit ledger; T-SQL bridge for S-Group ERP staging |
| **Frontend** | Single Page Application | HTML5, Tailwind CSS, vanilla JavaScript adhering to Hick's law |
| **Containerization** | Docker | Multi-stage Debian-slim runtime with non-root security |
| **Monitoring** | UptimeRobot | Periodic HTTP health probes |

---

## 5. Local Setup

### Prerequisites
* Python 3.11+
* Git

### Step 1: Clone Repository
```bash
git clone https://github.com/AllenFletcherAI/S-Group-Gateway.git
cd S-Group-Gateway
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
Create a `.env` file in the project root:
```env
GEMINI_API_KEY="your-google-gemini-api-key"
PORT=8000
HOST=0.0.0.0
ENVIRONMENT=development
COMPANY_NAME="Schäfer & SIS Interlogistik GmbH"
PARTNER_NAME="S-Group"
DATABASE_URL="sqlite:///./sgroup_gateway.db"
```

### Step 4: Run Application
```bash
python run.py
```
* **Web UI**: `http://localhost:8000`
* **Swagger API Docs**: `http://localhost:8000/docs`
* **Health Check**: `http://localhost:8000/health`

### Alternative: Run with Docker
```bash
docker build -t sgroup-gateway .
docker run -p 8000:8000 -e GEMINI_API_KEY="your-key" sgroup-gateway
```

---

## 6. REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET / HEAD` | `/` | Web application dashboard |
| `GET / HEAD` | `/health` | Service health and uptime check |
| `GET` | `/api/v1/metrics` | Processing metrics (total processed, clean count, quarantine count) |
| `POST` | `/api/v1/documents/process` | Upload document for OCR entity extraction and deterministic audit |
| `GET` | `/api/v1/sample/{doc_type}` | Pre-loaded sample transport documents for testing |
| `GET` | `/api/v1/reconcile-samples` | Three-way dossier sample set (B/L, Commercial Invoice, Packing List) |
| `POST` | `/api/v1/reconcile-simulation` | Executes cross-document reconciliation and identifies variances |
| `GET` | `/api/v1/recent` | Recent audit ledger entries |
| `POST` | `/api/v1/quarantine/override` | Records authorized supervisor release on quarantined shipment |
| `GET` | `/api/v1/integration/mssql-ddl` | MS-SQL Server DDL schema for `SIS_Staging_Shipments` and `SIS_Staging_ReconciliationTriad` |
| `GET` | `/api/v1/integration/client-snippets` | C#, Python, and cURL client integration code snippets |

---

## 7. ERP Integration Specification (S-Group ERP)

### Target Database Schema ([dbo].[SIS_Staging_Shipments])
```sql
CREATE TABLE [dbo].[SIS_Staging_Shipments] (
    [StagingID] INT IDENTITY(1,1) PRIMARY KEY,
    [ShipmentRef] NVARCHAR(50) NOT NULL,
    [ContainerNumber] NVARCHAR(11) NULL,
    [SealNumber] NVARCHAR(30) NULL,
    [GrossWeightKg] DECIMAL(10,2) NULL,
    [NetWeightKg] DECIMAL(10,2) NULL,
    [TotalPackages] INT NULL,
    [PackageType] NVARCHAR(50) NULL,
    [InvoiceTotal] DECIMAL(12,2) NULL,
    [CurrencyCode] CHAR(3) DEFAULT 'EUR',
    [Incoterm] CHAR(3) NULL,
    [OriginPort] NVARCHAR(50) NULL,
    [DestinationPort] NVARCHAR(50) NULL,
    [ShipperName] NVARCHAR(150) NULL,
    [ConsigneeName] NVARCHAR(150) NULL,
    [AuditStatus] NVARCHAR(30) NOT NULL,
    [AtlasReady] BIT DEFAULT 0,
    [Sha256Hash] CHAR(64) NOT NULL,
    [IngestedAtUtc] DATETIME2 DEFAULT SYSUTCDATETIME()
);
```

### C# / ASP.NET Ingestion Client
```csharp
using System.Net.Http.Json;

namespace SGroup.Gateway.Client;

public class SGroupGatewayClient : ISGroupGatewayClient
{
    private readonly HttpClient _httpClient;

    public SGroupGatewayClient(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<StagingResponse> IngestFreightDocumentAsync(byte[] documentBytes, string fileName)
    {
        using var content = new MultipartFormDataContent();
        content.Add(new ByteArrayContent(documentBytes), "file", fileName);

        var response = await _httpClient.PostAsync("/api/v1/documents/process", content);
        response.EnsureSuccessStatusCode();

        return await response.Content.ReadFromJsonAsync<StagingResponse>();
    }
}
```

---

## 8. Security & Compliance

* **Data Privacy (GDPR / DSGVO):** Complies with European data protection standards. Document bytes are processed in memory and never retained for third-party machine learning model training.
* **Non-Root Container Security:** The Docker image runs under an unprivileged user account (`gateway`, UID `1000`) following CIS container security guidelines.
* **Audit Trail Integrity:** Ingested documents receive a SHA-256 cryptographic digest binding document content, extraction timestamps, and deterministic validation outputs.

---

## 9. License

Proprietary software developed for **Schäfer & SIS Interlogistik GmbH** (**S-Group**). All rights reserved.
