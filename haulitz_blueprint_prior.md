# HAULITZ: END-TO-END MASTER ARCHITECTURAL BLUEPRINT & IMPLEMENTATION SPECIFICATION

> **Note for the Next Conversation:**  
> This document is the complete, self-contained specification for **Haulitz**. It contains the business strategy, user profile, technical constraints, visual design system, data contracts, mathematical verification algorithms, and file-by-file implementation plan. You have 100% of the context required to build and deploy the platform immediately.

---

## 1. EXECUTIVE CONTEXT & STRATEGIC GOAL

### The Candidate & The 2-Year Plan
* **Candidate:** Allen Fletcher, 23. Holds an accredited 5-year Integrated M.Tech in Artificial Intelligence from VIT Bhopal (Anabin **H+** university, Consecutive Master / *Entspricht Magister* parity).
* **Immediate Goal:** Relocate to Germany by Q1 2027 on an **EU Blue Card (§ 18g AufenthG STEM / New Entrant)** with the **Accelerated Fast-Track (§ 81a)**. Target roles: **Solutions Engineer, Integrations Engineer, Technical Implementation Specialist, and Founder’s Associate (Technical Operations)**.
* **The 2-Year Startup Vision:** After working 21–27 months in Germany and obtaining permanent settlement (*Niederlassungserlaubnis*), incorporate an independent B2B company in Germany: **An Outcome-Guaranteed, Insurance-Backed AI Ingestion Gateway**. 
* **The Business Wedge:** German enterprises are terrified of generative AI hallucinations. In German tax audits (GoBD § 147 AO) and commercial law (§ 412 HGB), errors create direct legal and financial liability. Haulitz proves that AI extraction paired with **deterministic mathematical and legal guardrails** can guarantee zero hallucinations, backed by an underwritten financial indemnity / money-back SLA.
* **Role of This Project:** Haulitz is the live flagship proof-of-work (`haulitz.pages.dev`). It proves the candidate can design, architect, and deliver real enterprise software that interfaces with legacy ERPs (SAP, Microsoft SQL Server).

---

## 2. HARD INFRASTRUCTURE CONSTRAINTS ($0 FOREVER)

1. **Strictly $0 / €0 Out-of-Pocket Cost:** No paid VPS, no paid domains, no recurring cloud bills.
2. **Zero Cold-Starts / Zero Sleeping Instances:** **Never use free-tier backend containers like Render or Railway that go to sleep after 15 minutes.** A German hiring manager clicking a link that takes 60 seconds to wake up or throws a `502 Bad Gateway` kills the application instantly.
3. **Primary Deployment Target:** **Cloudflare Pages (`https://haulitz.pages.dev`)**.
   * 100% free globally distributed edge network.
   * Instant <50 ms response time in Frankfurt, Munich, and Berlin.
   * Fully static / client-side execution + Cloudflare Workers (or WebAssembly/Vanilla JS deterministic engines).
   * 100% uptime, zero server maintenance, zero cold starts.
4. **Zero-Friction Recruiter Interaction:**
   * Busy hiring managers will **never upload files from their local computer**.
   * The application must have **pre-cached canonical test fixtures** with 1-click execution for clean passes, math errors, and legal exceptions.

---

## 3. CORE ARCHITECTURAL PHILOSOPHY: THE "AIRBAG" PATTERN

```
[ Messy Unstructured Document (PDF / Scan / JSON Payload) ]
                           │
                           ▼
          [ Layer 1: Extraction Contract (Pydantic) ]
   (Converts messy text into strict typed schema fields)
                           │
                           ▼
    [ Layer 2: Deterministic Verification Gate (THE HERO) ]
   (Pure mathematical checksums, line-item arithmetic, law checks)
            │                                      │
       [ PASSES ]                             [ FAILS ]
            │                                      │
            ▼                                      ▼
[ Layer 3: Cryptographic Audit ]         [ Layer 4: Quarantine Buffer ]
(Sequential SHA-256 seal chain;          (Human-in-the-loop review queue;
 GoBD § 147 AO compliant ledger)          auto-generates legal memo citing
            │                             German Commercial Code § 412 HGB)
            ▼
[ Layer 5: Downstream ERP Staging ]
(Parameterized T-SQL for SAP / MS-SQL;
 production database protected from corruption)
```

---

## 4. THE 10 TARGET INDUSTRY DOMAIN PROFILES

Haulitz is a **Universal Multi-Tenant Verification Gateway**. A central domain switcher allows the visitor to load specialized rulebooks for 10 distinct industries:

| # | Industry Domain | Target Employers in Germany | Specific Verification Rulebook | What Haulitz Prevents |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **FinTech & Corporate Invoicing** | Pleo, Moss, Personio, Billie, Taxfix, Solaris | Line-item cross-sums ($Qty \times Price = Total$), statutory German VAT (19% vs 7%), IBAN Modulo-97 | Tax audit fines, GoBD compliance violations |
| **02** | **Freight & Maritime Logistics** | DB Schenker, DHL, Kuehne+Nagel, Forto, Sennder | ISO 6346 Modulo-11 container checksums, Bills of Lading vs Packing List reconciliation | Port demurrage (€500/day), customs delays |
| **03** | **Supply Chain & Industrial Manufacturing** | Siemens, Bosch suppliers, Festo, Krones | 3-Way Matching: Purchase Order vs Delivery Note vs Commercial Invoice SKU/quantity verification | Overbilling, phantom deliveries, missing parts |
| **04** | **InsurTech & Claims Processing** | Allianz Commercial, Munich Re, wefox, Clark | Repair receipt cross-sums, policy deductible limits, labor-rate caps | Inflated contractor claims, insurance fraud |
| **05** | **LegalTech & Regulatory Contracts** | BRYTER, Knowalia, corporate compliance | German Supply Chain Due Diligence Act (LkSG) certificates, penalty clause extraction | Supplier compliance fines, breach of contract |
| **06** | **HealthTech & Medical Administration** | CompuGroup Medical, Doctolib, Dedalus | German GOÄ (*Gebührenordnung für Ärzte*) statutory medical billing fee schedule validation | Health insurance claim rejections, cash-flow stalls |
| **07** | **E-Commerce & Retail Operations** | Zalando, Otto Group, Tradebyte, Mirakl | EAN-13 / GTIN barcode checksums, currency rate cross-multiplication, return slip matching | Broken catalog feeds, listing suspensions |
| **08** | **CleanTech & Renewable Energy** | 1Komma5°, Enpal, EnBW, SMA Solar | Inverter/battery serial syntax, electrical kW spec checks, grid operator (*Netzanschluss*) forms | Grid connection approval delays |
| **09** | **PropTech & Facility Management** | Vonovia, Scout24, immowelt, asset managers | Annual utility reconciliation (*Nebenkostenabrechnung*) square-meter cost apportionment math | Tenant legal disputes, rent withholdings |
| **10** | **Enterprise ERP & IT Consulting** | Accenture, Capgemini, msg systems, SAP partners | Parameterized T-SQL staging script generation for SAP / Microsoft SQL Server | Unstructured data corrupting legacy ERP tables |

---

## 5. UI/UX DESIGN SYSTEM & LAYOUT SPECIFICATION

### Visual Aesthetic & Palette
* **Design Tone:** High-contrast Swiss/German executive precision. Clean, calm, authoritative. No neon gamer colors, no frivolous 3D animations.
* **Palette:**
  * **Primary Deep Navy:** `#0F2942` (Header, titles, authoritative accents)
  * **Background Neutral:** `#F8FAFC` (Light slate canvas)
  * **Card Surface:** `#FFFFFF` (Pure white with subtle `#E2E8F0` border)
  * **Success Green:** `#059669` (Verified badges, matching cross-sums)
  * **Exception Red:** `#DC2626` (Math mismatch, quarantine alerts)
  * **Warning Amber:** `#D97706` (Low confidence, missing compliance certificate)
  * **Text Slate Dark:** `#0F172A` (Body typography)

---

### Page Structure (`haulitz.pages.dev`)

```
┌────────────────────────────────────────────────────────────────────────┐
│  HAULITZ   Enterprise Verification Gateway        🟢 System Active     │
├────────────────────────────────────────────────────────────────────────┤
│  [Hero Header]                                                         │
│  The Deterministic Ingestion & Compliance Gateway for Enterprise Data  │
│  Eliminating hallucinations, billing variances, and regulatory fines   │
├────────────────────────────────────────────────────────────────────────┤
│  [Domain Command Center Grid - 10 Industry Sectors]                    │
│  [FinTech]  [Logistics]  [Supply Chain]  [InsurTech]  [LegalTech]      │
│  [HealthTech]  [E-Commerce]  [CleanTech]  [PropTech]  [Enterprise ERP] │
├────────────────────────────────────────────────────────────────────────┤
│  [Active Workspace / Sandbox Cockpit]                                  │
│  Sector: FinTech & Invoicing Gateway                                   │
│  Try Sample Scenarios: [Clean Record]  [Tax Mismatch]  [Corrupted IBAN]│
├────────────────────────────────────┬───────────────────────────────────┤
│  LEFT PANE: Source Document        │ RIGHT PANE: Verification Cockpit  │
│  (Clean visual rendering of the    │ 1. Extraction Contract Schema     │
│   messy vendor PDF / trade record) │ 2. Deterministic Math Check (FAIL)│
│                                    │ 3. Quarantine Buffer Notice       │
│                                    │ 4. Auto-Drafted Legal Memo        │
│                                    │ 5. SHA-256 GoBD Audit Seal        │
├────────────────────────────────────┴───────────────────────────────────┤
│  [Enterprise Action Bar]                                               │
│  [Download Audit Ledger (.CSV)]    [View SAP / MS-SQL Staging Script]  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 6. THE DETERMINISTIC VERIFICATION ENGINE SPECIFICATION

### Core Algorithm 1: The ISO 6346 Modulo-11 Container Checksum
Used in Maritime & Freight Logistics to detect mistyped shipping containers.
* **Format:** 4 letters (Owner + Category) + 6 serial digits + 1 check digit (e.g., `MSCU1234567`).
* **Letter Conversion Values:** Letter $A=10, B=12, \dots$ (powers of 11 skipped: multiples of 11 omitted).
* **Mathematical Formula:**
  $$\text{Sum} = \sum_{i=0}^{9} \text{Value}_i \times 2^i$$
  $$\text{Remainder} = \text{Sum} \pmod{11}$$
  $$\text{Check Digit} = \text{Remainder} \pmod{10}$$
* **Result:** If calculated check digit $\neq$ 7th digit, raise hard exception.

### Core Algorithm 2: Statutory VAT & Line-Item Cross-Sums
Used in FinTech, Invoicing, and Supply Chain.
* **Formula:**
  $$\text{Expected Line Total}_k = \text{Round}(\text{Quantity}_k \times \text{Unit Price}_k, 2)$$
  $$\text{Expected Subtotal} = \sum \text{Expected Line Total}_k$$
  $$\text{Expected Tax} = \text{Round}(\text{Expected Subtotal} \times \text{Statutory Rate}, 2)$$
  $$\text{Expected Total} = \text{Expected Subtotal} + \text{Expected Tax}$$
* **Discrepancy Trigger:** If $|\text{Stated Total} - \text{Expected Total}| \ge 0.01$, flag invoice variance and quarantine.

### Core Algorithm 3: 3-Way Purchase Order Reconciliation
Used in Supply Chain & Industrial Manufacturing.
* Compares `LineItem(PO)`, `LineItem(DeliveryNote)`, and `LineItem(Invoice)`.
* Flags:
  * Unit price inflation: $\text{Invoice Price} > \text{PO Price}$
  * Short shipment / Overbilling: $\text{Invoice Quantity} > \text{Delivered Quantity}$

### Core Algorithm 4: GoBD § 147 AO Cryptographic Seal Chain
Every verified payload generates a cryptographic hash that seals the current transaction with the previous transaction's hash:
$$\text{Seal}_n = \text{SHA-256}\Big(\text{Seal}_{n-1} \;\|\; \text{Timestamp} \;\|\; \text{Payload JSON}\Big)$$
This ensures that records cannot be altered, backdated, or deleted without breaking the hash chain.

---

## 7. FILE-BY-FILE CODEBASE ARCHITECTURE

To ensure rapid execution and zero-dependency Cloudflare deployment, the project is structured as a modern Single-Page Application (SPA) with a lightweight, modular vanilla JavaScript/TypeScript architecture or Vite static build:

```
Haulitz/
├── index.html                   # Master Command Center and interactive cockpit
├── css/
│   └── styles.css               # Precision executive styling (Navy #0F2942, crisp cards)
├── js/
│   ├── app.js                   # Application lifecycle, state manager, and UI bindings
│   ├── domains.js               # Registry of the 10 domain specifications & scenarios
│   ├── verifier/
│   │   ├── checksums.js         # ISO 6346 Modulo-11, EAN-13, IBAN Modulo-97
│   │   ├── arithmetic.js        # Line-item cross-sums, German VAT (19%/7%), apportionment
│   │   ├── reconciler.js        # 3-Way matching engine (PO vs Delivery vs Invoice)
│   │   └── gobd_hasher.js       # Sequential SHA-256 cryptographic seal chain
│   ├── generators/
│   │   ├── legal_memos.js       # ADSp 2017, § 412 HGB, LkSG automated notice generator
│   │   └── sql_staging.js       # Parameterized T-SQL scripts for SAP / MS-SQL Server
│   └── fixtures/
│       ├── fintech_fixtures.js  # Clean pass, VAT discrepancy, corrupt invoice payloads
│       ├── logistics_fixtures.js# Clean container, Modulo-11 error, ADSp weight mismatch
│       ├── supply_fixtures.js   # 3-Way match pass, 20-unit short shipment overbilling
│       └── [other_fixtures].js  # Pre-cached scenarios for remaining domains
└── docs/
    ├── ARCHITECTURE.md          # 1-page system map
    └── DECISIONS.md             # ADR on static edge vs backend containers
```

---

## 8. STEP-BY-STEP BUILD & DEPLOYMENT ROADMAP

* **Phase 1: Foundation & Design System:** Build `index.html` and `styles.css`. Establish the Prussian Navy executive aesthetic, header status badges, and the 10-domain command grid.
* **Phase 2: Verification Engine Modules:** Implement the pure deterministic algorithmic modules (`checksums.js`, `arithmetic.js`, `reconciler.js`, `gobd_hasher.js`).
* **Phase 3: Domain Registry & Fixture Injection:** Build the 10 domain configurations with pre-cached canonical fixtures (clean records, math traps, compliance failures).
* **Phase 4: Side-by-Side Interactive Cockpit:** Wire the UI to render the source document on the left and the live verification/quarantine breakdown on the right upon clicking any test scenario.
* **Phase 5: Enterprise Export Modals:** Implement the T-SQL SAP staging generator and the GoBD UTF-8 BOM CSV audit trail exporter.
* **Phase 6: Cloudflare Pages Deployment:** Commit to GitHub repo `AllenFletcherAI/Haulitz`, connect to Cloudflare Pages, and verify zero-error global deployment at `https://haulitz.pages.dev`.

---

## 9. INSTRUCTIONS FOR THE AGENT RECEIVING THIS SPEC

When starting the build conversation:
1. Initialize the workspace directly in `c:\Users\admin\Documents\Haulitz`.
2. Follow the 6-phase roadmap sequentially without skipping safety guardrails.
3. Keep the platform completely self-contained with pre-cached fixtures so it works out-of-the-box on Cloudflare Pages with zero external API dependencies or cold starts.
4. Verify that every mathematical algorithm (Modulo-11, VAT cross-sums, SHA-256 chaining) runs deterministically and displays real proof on screen.