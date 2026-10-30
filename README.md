# HAULITZ
### Deterministic Verification Gateways for Enterprise Workflows
**Eliminating AI Extraction Errors, Rounding Drift, and Compliance Liability with Deterministic Mathematical Guardrails Across 10 Mission-Critical Industry Domains**

[![Statutory Verification CI](https://github.com/AllenFletcherAI/Haulitz/actions/workflows/verify.yml/badge.svg)](https://github.com/AllenFletcherAI/Haulitz/actions)
[![Deterministic Tests](https://img.shields.io/badge/Tests-30%2F30%20Passing%20(100%25)-10b981?style=flat-square&logo=github)](tests/verify_haulitz.js)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Edge Deployment](https://img.shields.io/badge/Deployment-Cloudflare%20Workers%20Edge-F38020?style=flat-square&logo=cloudflare&logoColor=white)](https://haulitz.allensimeonfletcher.workers.dev/)
[![Compliance](https://img.shields.io/badge/Compliance-GoBD%20%C2%A7%20147%20AO%20%7C%20ISO%206346%20%7C%20UStG-DC2626?style=flat-square)](https://haulitz.allensimeonfletcher.workers.dev/)

---

> **Live Production Gateway:** [https://haulitz.allensimeonfletcher.workers.dev/](https://haulitz.allensimeonfletcher.workers.dev/)  
> **Source Repository:** [https://github.com/AllenFletcherAI/Haulitz](https://github.com/AllenFletcherAI/Haulitz)  
> **Automated Test Runner:** [`tests/verify_haulitz.js`](tests/verify_haulitz.js) (30/30 deterministic scenarios passed)  
> **Technology Stack:** Pure ES6 JavaScript, Web Crypto API (`crypto.subtle`), Cloudflare Workers Edge, Parameterized Transact-SQL (T-SQL), C# .NET 8 SDK (`Microsoft.Data.SqlClient`).

---

## 1. DETERMINISTIC TEST SUITE (30/30 PASSING)

Every single mathematical calculation, statutory tax formula, and check digit algorithm is covered by automated unit and integration tests located in [`tests/verify_haulitz.js`](tests/verify_haulitz.js).

### Run Locally in Terminal:
```bash
# 1. Clone the repository
git clone https://github.com/AllenFletcherAI/Haulitz.git
cd Haulitz

# 2. Execute the deterministic test suite
node tests/verify_haulitz.js
```

### Verified Test Receipt (100% Deterministic Pass):
```
================================================================
HAULITZ DETERMINISTIC VERIFICATION ENGINE: 30-SCENARIO TEST SUITE
================================================================

[DOMAIN 01] FinTech & Corporate Invoicing (§ 12 & § 14 UStG, GoBD § 147 AO, SEPA ISO 7064)
  ✅ PASS [scenario_a] Clean Vendor Invoice (Compliant)
  ✅ PASS [scenario_b] Arithmetic Trap (€120.00 VAT Variance)
  ✅ PASS [scenario_c] Corrupted SEPA IBAN (Modulo-97 Breach)

[DOMAIN 02] Freight & Maritime Logistics (ADSp 2017, ISO 6346, SOLAS VGM, Mass Rules)
  ✅ PASS [scenario_a] Clean Ocean B/L & Packing List
  ✅ PASS [scenario_b] Mass Consistency Deficit Trap (Gross < Net + Tare)
  ✅ PASS [scenario_c] Invalid ISO 6346 Container Checksum

[DOMAIN 03] Supply Chain & Manufacturing (HGB § 377 Rügeobliegenheit, DIN EN ISO 9001)
  ✅ PASS [scenario_a] Clean 3-Way Triad Reconciliation
  ✅ PASS [scenario_b] Short Shipment Overbilling (20 Units Deficit)
  ✅ PASS [scenario_c] Unauthorized Price Hike (+€15.00/unit)

[DOMAIN 04] InsurTech & Claims Processing (Contractual Policy Caps, BGB § 249, BGH VI ZR 53/09)
  ✅ PASS [scenario_a] Clean Workshop Claim & Deductible
  ✅ PASS [scenario_b] Deductible Omission Trap (€500 Variance)
  ✅ PASS [scenario_c] Excessive Hourly Labor Rate (€190/hr vs €140 policy cap)

[DOMAIN 05] LegalTech & Regulatory Contracts (LkSG § 4–§ 7, EU CSDDD, ISO 14001)
  ✅ PASS [scenario_a] Clean Supplier ESG Audit Dossier
  ✅ PASS [scenario_b] Expired Environmental Certificate (45 Days)
  ✅ PASS [scenario_c] Missing Mandatory LkSG Remediation Clause

[DOMAIN 06] HealthTech & Medical Admin (GOÄ § 5 Abs. 2, § 12 Abs. 3, BÄK)
  ✅ PASS [scenario_a] Clean GOÄ Liquidation (Standard Multipliers)
  ✅ PASS [scenario_b] Arithmetic Calculation Trap in Line Math
  ✅ PASS [scenario_c] Unjustified 3.5x Multiplier Ceiling Breach

[DOMAIN 07] E-Commerce & Retail Operations (GS1 General Specs, EAN-13 Modulo-10)
  ✅ PASS [scenario_a] Clean Marketplace Inbound ASN Feed
  ✅ PASS [scenario_b] Multi-Currency FX Arithmetic Trap
  ✅ PASS [scenario_c] Corrupted EAN-13 Check Digit (Barcode Breach)

[DOMAIN 08] CleanTech & Renewable Energy (VDE-AR-N 4105, EEG § 9, TAB)
  ✅ PASS [scenario_a] Clean PV Grid Connection Application
  ✅ PASS [scenario_b] DC String Wattage Math Discrepancy Trap
  ✅ PASS [scenario_c] Inverter Peak Grid Capacity Overage (VDE Breach)

[DOMAIN 09] PropTech & Real Estate (HeizkostenV § 7 & § 12, BGB § 556, BetrKV)
  ✅ PASS [scenario_a] Clean Utility Statement (70/30 Statutory Split)
  ✅ PASS [scenario_b] Square-Meter Apportionment Math Trap
  ✅ PASS [scenario_c] Illegal 30/70 Allocation Split (Below statutory 50% consumption)

[DOMAIN 10] Enterprise ERP & IT Consulting (BSI IT-Grundschutz, OWASP ASVS)
  ✅ PASS [scenario_a] Clean Parameterized Ingestion Payload
  ✅ PASS [scenario_b] Schema Decimal Overflow Trap
  ✅ PASS [scenario_c] SQL Injection Attack in Vendor Reference

================================================================
VERIFICATION SUMMARY: 30 / 30 SCENARIOS TESTED SUCCESSFULLY (100%)
GoBD SHA-256 Seal Chain: Verified 30 sequential cryptographic blocks.
================================================================
✅ Enterprise T-SQL and C# Integration Generators Verified.
✅ Domain Discrepancy and Legal Notices Verified.
```

---

## 2. ARCHITECTURAL OVERVIEW & PURPOSE

In automated document pipelines, LLM-based optical character recognition (OCR) systems frequently hallucinate decimals, confuse line items, or emit malformed identifiers. Feeding unverified AI outputs directly into relational databases or ERP staging creates severe financial and compliance risks.

**HAULITZ** acts as a deterministic barrier between untrusted inputs and enterprise databases:
1. **Zero Floating-Point Drift:** Uses 64-bit integer cents and DIN 1333 round-half-to-even arithmetic.
2. **Statutory & Checksum Guardrails:** Validates ISO 6346 Modulo-11, ISO 7064 Modulo-97, EAN-13 Modulo-10, statutory German VAT rates (§ 12 UStG), and heating apportionment limits (HeizkostenV § 7).
3. **Cryptographic Integrity:** Seals verified transactions with sequential SHA-256 hash chains for tamper-evident audit trails.
4. **Parameterized Staging:** Generates parameterized T-SQL statements and C# .NET 8 ingestion code to prevent SQL injection.

```mermaid
flowchart TD
    subgraph INGEST["1. Document Ingestion"]
        A["Inbound Documents<br/>(Invoices, Bills of Lading,<br/>3-Way Triad, Claims, ESG Audits)"] --> B["Multimodal Vision / OCR Extraction"]
        B --> C["Raw JSON Payload<br/>(Quarantine Buffer)"]
    end

    subgraph AIRBAG["2. Deterministic Verification Engine"]
        C --> D{"Deterministic Rule Gates"}
        D --> D1["ISO 6346 Modulo-11 Container Checksum"]
        D --> D2["Statutory VAT (§ 12 UStG) & Integer Cent Math"]
        D --> D3["3-Way Match (PO vs Goods Receipt vs Invoice)"]
        D --> D4["EAN-13 Modulo-10 Barcode Checksum"]
        D --> D5["Medical Fee Ceiling (GOÄ § 5 / § 12)"]
        D --> D6["Heating Apportionment (HeizkostenV § 7: 50%–70%)"]
        D --> D7["Supply Chain Due Diligence (LkSG § 4–§ 7)"]
        D --> D8["SQL Injection Sanitization & Schema Bounds"]
    end

    subgraph DISPATCH["3. Cryptographic Ledger & ERP Staging"]
        D1 & D2 & D3 & D4 & D5 & D6 & D7 & D8 --> EVAL{"Integrity Audit"}
        EVAL -->|"All Checks Pass (100%)"| CLEAN["VERIFIED_CLEAN<br/>• Stage for SQL Server / SAP S/4HANA<br/>• Parameterized T-SQL Ingestion"]
        EVAL -->|"Any Check Fails"| QUARANTINE["QUARANTINE_HOLD<br/>• Payment / Ingestion Block<br/>• Calculated Variance Record<br/>• Formal Discrepancy Memo"]
        
        CLEAN --> SEAL["Cryptographic Audit Seal<br/>SHA-256 Sequential Hash Chain"]
        QUARANTINE --> SEAL
    end
```

---

## 3. THE 10 TARGET INDUSTRY DOMAIN WORKSPACES

HAULITZ includes 10 dedicated, interactive workspace apps in `workspaces/`:

| # | Industry Domain | Target Workspace | Input Document | Deterministic Verification Check | Test Fixture Violation | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **FinTech & Invoicing** | [`workspaces/fintech.html`](workspaces/fintech.html) | Vendor Tax Invoice (ZUGFeRD 2.2 / XRechnung) | Statutory VAT (§ 12 UStG), Line-item math, SEPA IBAN Modulo-97 | €120.00 VAT variance; Invalid IBAN check digit | Hold in quarantine buffer |
| **02** | **Freight Logistics** | [`workspaces/logistics.html`](workspaces/logistics.html) | Ocean Bill of Lading, Packing List | ISO 6346 Modulo-11 check digit, Mass consistency (Gross $\ge$ Net + Tare) | Container checksum mismatch; 1,200 kg mass deficit | Container quarantine notice |
| **03** | **Supply Chain** | [`workspaces/supply-chain.html`](workspaces/supply-chain.html) | 3-Way Triad: PO, Delivery Note, Invoice | SKU matching, Received Qty $\ge$ Billed Qty, Unit price cap | 20 units overbilled; unauthorized price increase | Flag short-shipment (HGB § 377) |
| **04** | **InsurTech** | [`workspaces/insurtech.html`](workspaces/insurtech.html) | Vehicle Repair Estimate & Workshop Bill | Hourly labor rate vs policy cap, Parts price list, Deductible subtraction | Billed €190/hr vs €140 policy cap; Omitted deductible | Automated claim adjustment memo |
| **05** | **LegalTech** | [`workspaces/legaltech.html`](workspaces/legaltech.html) | Supplier Self-Declaration & ESG Audit | LkSG compliance (§ 4–§ 7), ISO 14001 / SA 8000 validity period | Expired ISO 14001 certificate (45 days); Missing clause | Vendor quarantine notification |
| **06** | **HealthTech** | [`workspaces/healthtech.html`](workspaces/healthtech.html) | Statutory Medical Invoice (GOÄ) | Multiplier ceiling (2.3x standard, 3.5x justified), Line math | 3.5x multiplier applied without required justification | Reject line item; output approved fee |
| **07** | **E-Commerce** | [`workspaces/ecommerce.html`](workspaces/ecommerce.html) | Inbound Shipment & ASN Barcode Feed | EAN-13 / GTIN-13 Modulo-10 checksum, FX cross-rate consistency | Invalid EAN-13 check digit on 500 units; FX mismatch | Warehouse putaway quarantine |
| **08** | **CleanTech** | [`workspaces/cleantech.html`](workspaces/cleantech.html) | Grid Connection Application & Inverter Spec | DC string calculations ($V \times A = W$), Inverter peak output vs grid cap | Inverter peak capacity exceeds grid allowance by 7.0 kW | Grid connection objection memo |
| **09** | **PropTech** | [`workspaces/proptech.html`](workspaces/proptech.html) | Annual Utility Statement (Nebenkosten) | Area apportionment math, HeizkostenV § 7 statutory 50%–70% range | Unlawful 30/70 split (under 50% consumption statutory minimum) | Assert 15% tenant reduction right (§ 12) |
| **10** | **Enterprise ERP** | [`workspaces/erp-staging.html`](workspaces/erp-staging.html) | Multi-Source Payload (JSON / EDIFACT) | Schema typing, SQL injection sanitization, Foreign key integrity | Payload contains SQL injection (`' OR '1'='1; DROP TABLE...`) | Parameterized T-SQL / C# .NET 8 export |

---

## 4. MATHEMATICAL VERIFICATION & INTEGER-CENT PRECISION

### 1. Integer-Cent Arithmetic & Round-Half-to-Even
Standard floating-point numbers in IEEE 754 introduce binary rounding drift:
```javascript
// Floating point accumulation
0.10 + 0.20 === 0.30000000000000004 // true

// HAULITZ 64-bit integer cent representation using BigInt
const netCents = 100000n; // €1,000.00
const vatRatePercent = 19n;
const vatCents = (netCents * vatRatePercent + 50n) / 100n; // Exact 19000n (€190.00)
```

### 2. ISO 6346 Modulo-11 Container Identification Checksum
Validates shipping container codes (4 letters, 6 serial digits, 1 check digit):
$$\text{Sum} = \sum_{i=0}^{9} \text{Value}_i \times 2^i, \quad \text{Remainder} = \text{Sum} \pmod{11}$$
$$\text{Check Digit} = \begin{cases} 0 & \text{if } \text{Remainder} = 10 \\ \text{Remainder} & \text{otherwise} \end{cases}$$

### 3. ISO 7064 Modulo-97 Bank Account Validation
Validates SEPA IBAN check digits to prevent payment returns in automated clearing batches:
$$\text{Rearranged Numeric String} \pmod{97} = 1$$

---

## 5. CANDIDATE PROFILE & RELOCATION READINESS

* **Candidate:** Allen Simeon Fletcher
* **Qualification:** Integrated Master of Technology (M.Tech) in Artificial Intelligence from Vellore Institute of Technology (VIT Bhopal).
* **German Academic Parity:** Degree institution holds **Anabin H+** recognition.
* **Work Authorization:** Seeking employer sponsorship for an **EU Blue Card (§ 18g AufenthG / IT Specialist Visa)**.
* **Languages:** English (Native / C2) · German (None / A0, actively learning).
* **Core Technical Stack:** Python (FastAPI), JavaScript / TypeScript, Node.js, C# .NET 8, PostgreSQL, Docker, REST APIs.
* **Location & Availability:** India (Available to relocate immediately to Germany / EU).
* **Contact:** [allensimeonfletcher@gmail.com](mailto:allensimeonfletcher@gmail.com) · [LinkedIn Profile](https://www.linkedin.com/in/allen-fletcher/) · [GitHub](https://github.com/AllenFletcherAI)

---

## 6. WHITEBOARD DEFENSE QUESTIONS

1. **"Why build deterministic edge gateways instead of relying on an LLM to self-correct?"**
   * *Answer:* Generative models are probabilistic by nature; even at low temperature, they can produce subtle calculation drift or hallucinate non-existent legal clauses. In enterprise accounting and logistics, deterministic algorithms (BigInt integer cents, ISO 6346, ISO 7064) guarantee 100% mathematical certainty.
2. **"What happens when malformed or hostile input arrives at the gateway?"**
   * *Answer:* The gateway validates schemas, sanitizes string inputs against SQL injection patterns, and binds values via parameterized T-SQL statements. Unsound records are quarantined with exact variance calculations before reaching database or ERP layers.
3. **"How does the system ensure auditability?"**
   * *Answer:* Every verified record is sealed in an append-only SHA-256 cryptographic chain linking the prior seal, timestamp, reference ID, and canonical payload, creating a tamper-evident audit trail.
4. **"Where does this break, and how do we monitor it?"**
   * *Answer:* Client-side or edge verifications are CPU-bound and execute in <1 ms per record. At extreme batch scale, bottleneck points shift to database insertion throughput, managed via staged batch inserts and dead-letter queues.
