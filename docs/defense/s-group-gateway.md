# The 1-Page Whiteboard Defense Brief: S-Group Gateway
Standard: ASD-STE100 Simplified Technical English · Habit 16

> *"I can stop you at any time and ask you to explain any system you built for customers. You must be able to explain clearly how it works, why you built it that way, where it breaks, and how you protect it."*

---

## 1. What It Does (Two Sentences)
S-Group Gateway automatically ingests and validates international freight documents (Bills of Lading, Commercial Invoices, Packing Lists) for Schäfer & SIS Interlogistik GmbH. It detects container checksum errors and weight discrepancies before cargo arrives at Hamburg seaport terminals, stopping port demurrage fees (€1,250+/day) and generating verified records for German ATLAS 9.1 customs clearance.

---

## 2. How It Works (Bird's-Eye View)
1. **Intake:** The dispatcher drops a PDF, image, or screenshot (Ctrl+V) into the browser, or an ERP service calls the REST API.
2. **Extraction:** A multimodal vision extractor reads key freight entities (container numbers, weights, packaging, Incoterms, line items) with an offline fallback for 100% uptime.
3. **Audit:** A pure Python rules engine deterministically checks 7 invariants: ISO 6346 Modulo-11 check digit, physical mass law (Gross ≥ Net), line-item math, trading parties, Incoterms 2020, currencies, and customs tariff syntax.
4. **Reconciliation:** A 3-way cross-audit reconciles B/L, Commercial Invoice, and Packing List, flagging variances over 50 kg (§ 412 HGB & ADSp 2017).
5. **Dispatch:** Clean records emit parameterized Transact-SQL statements into `[dbo].[SIS_Staging_Shipments]`. Discrepancies generate instant pre-filled carrier claim notices.

---

## 3. Key Design Choices & Trade-Offs
- **Zero-Disruption Sidecar:** We write to isolated staging tables (`[dbo].[SIS_Staging_*]`) instead of touching live ERP tables, preventing production database corruption.
- **Deterministic Brakes:** Pure AI makes zero clearance decisions. Mathematical checksums and German trade laws make the final call.
- **Hick's Law Frontend:** Competing buttons are hidden during the idle state so dispatchers have exactly one obvious choice at each step.

---

## 4. Data Shapes
- **SQLite Ledger (`shipments`):** Append-only table storing shipment reference (`SIS-2026-EXP-*`), SHA-256 seal, status, and serialized extraction JSON.
- **MS-SQL Staging (`[dbo].[SIS_Staging_Shipments]`):** Strongly typed relation indexed on `ContainerNumber`, `AuditStatus`, and `Sha256Hash`.

---

## 5. Bad Actor Stops (Security Locks)
- **Smuggler / Forged Container:** Blocked by Modulo-11 checksum validation.
- **Demurrage Trapper:** Blocked by automated 3-way reconciler and 2-second ADSp 2017 claim notice generation.
- **Malicious Payload:** Blocked by strict Pydantic schemas, ANSI string escaping, and non-root Docker execution.

---

## 6. Breaking Points & Alarms
- **First Load Limit:** High-resolution multi-page PDF processing in cloud API hits rate limits under concurrent spikes (> 15 req/sec).
- **Alarm / Protection:** Gateway triggers deterministic local canonical fallback and returns cached structured fixtures without dropping dispatch requests.

---

## 7. What We Would Improve With More Time
1. Embed an OnnxRuntime local layout model directly into the Docker image for 100% on-premise vision inference.
2. Add direct EDIFACT / IFTMIN telecommunication message generation for automated terminal booking at CTA / Unikai.
