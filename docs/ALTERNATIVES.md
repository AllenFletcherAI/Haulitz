# Options We Rejected & Trade-Off Analysis (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 17

This document logs architectural alternatives that we evaluated and deliberately turned down. It proves that our design is the result of disciplined engineering choice, not accidental AI suggestion.

---

## 1. Rejected Alternative 1: Pure LLM OCR Entity Extraction Without Local Checksums
- **Description:** Trusting the vision LLM model output to directly produce valid container numbers, weight sums, and Incoterm checks without a local Python validation engine.
- **Estimated Cost / Downsides:**
  - LLMs hallucinate check digits when reading blurred scans or low-contrast stamps on physical container plates.
  - An unnoticed checksum hallucination costs €150–€350 per day in port demurrage and container gate-in rejections.
  - Zero legal defense under German commercial law (§ 412 HGB).
- **Why We Turned It Down:** LLMs are probabilistic text predictors, not legal compliance engines. Deterministic Python algorithms (ISO 6346 Modulo-11, mass conservation checks, line-item arithmetic) provide mathematical proof and zero hallucination risk.

---

## 2. Rejected Alternative 2: Heavy Client-Side SPA Framework (React / Next.js / Angular)
- **Description:** Re-writing the frontend user interface in Next.js or React with complex node packaging, hydration bundles, and heavy JavaScript runtime dependencies.
- **Estimated Cost / Downsides:**
  - Build times increase from 0 seconds to 45+ seconds.
  - Vulnerability surface area explodes with hundreds of `npm` dependencies.
  - Dispatchers on terminal office monitors with older browsers experience hydration delays and sluggish response times.
- **Why We Turned It Down:** Vanilla JavaScript with modern ES6 modules and Tailwind CSS CDN loads instantaneously (< 50 ms), requires zero build step, and runs cleanly across all dispatch workstations.

---

## 3. Rejected Alternative 3: Direct Synchronization Into S-Group Core Production Database
- **Description:** Configuring direct database write permissions for the gateway to INSERT shipments straight into S-Group's live operational production tables (`dbo.ShipmentHeader`, `dbo.BillingDetails`).
- **Estimated Cost / Downsides:**
  - High risk of table locks, deadlocks, and schema mismatches during high-volume document ingestion.
  - Unverified imports could pollute live invoicing runs before dispatcher review.
  - Requires extensive regression testing of all existing S-Group ERP triggers and foreign key constraints.
- **Why We Turned It Down:** A dedicated, isolated staging relation (`[dbo].[SIS_Staging_Shipments]`) acts as a zero-disruption sidecar. S-Group IT retains complete control over when and how staged records are merged into production.
