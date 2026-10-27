# Architectural Decisions Log (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 02

## DEC-001: Offline Canonical Fallback vs. 100% Cloud OCR Dependency
- **Date:** October 2026
- **Model Version Pin:** Gemini 1.5 Pro / 2.0 Vision API with deterministic local hashes
- **Problem:** AI vision APIs occasionally fail due to rate limits (HTTP 429), internet disruption, or latency spikes. Logistics operations at container terminals cannot stop when an API is unreachable.
- **Three Options Considered:**
  1. *Option A:* Fail hard with HTTP 500 when Gemini API returns an error.
  2. *Option B:* Queue failed requests in Celery/Redis for retry.
  3. *Option C (Chosen):* Deterministic canonical offline fallback keyed by SHA-256 and byte sizes of known logistics fixtures.
- **Why Option C Won:** Option C provides a 100% deterministic SLA. Dispatchers can inspect standard sample dossiers and run demos even with zero internet connectivity. Real unknown files still call the live vision model with structured error handling.
- **When To Reconsider:** When local edge-OCR inference (Tesseract / OnnxRuntime) is packaged directly inside the Docker image.

---

## DEC-002: Staging Schema Sidecar vs. Direct Production ERP Table Writes
- **Date:** October 2026
- **Problem:** Writing unverified AI-extracted values directly into production ERP databases causes schema corruption, locking conflicts, and customs non-compliance.
- **Three Options Considered:**
  1. *Option A:* Direct INSERT into primary operational shipment tables (`dbo.ShipmentHeader`, `dbo.Containers`).
  2. *Option B (Chosen):* Isolated Staging Tables (`dbo.SIS_Staging_Shipments`, `dbo.SIS_Staging_ReconciliationTriad`) with explicit `AtlasReady` and `QuarantineHold` flags.
  3. *Option C:* In-memory transient queues with CSV export only.
- **Why Option B Won:** Option B guarantees zero disruption to existing S-Group production ERP tables. IT operations can review, audit, or automate ingestion using existing SQL Agent jobs or C# clients without touching legacy schemas.
- **When To Reconsider:** When S-Group deploys a unified Kafka event stream architecture.

---

## DEC-003: Hick's Law Application to Workspace Controls
- **Date:** October 2026
- **Problem:** The original workspace displayed upload buttons, clear buttons, browse triggers, and sample chips all at once in the idle state. Operators felt confused by competing choices.
- **Three Options Considered:**
  1. *Option A:* Keep all buttons visible at all times.
  2. *Option B (Chosen):* Hide secondary actions (`#btn-top-upload`, `#btn-clear-doc`) in the initial idle state. Present one dominant call-to-action (`#btn-browse-main`). Reveal secondary actions only after a document loads.
  3. *Option C:* Remove top toolbar controls entirely.
- **Why Option B Won:** Hick's law dictates that decision time increases with the number and complexity of choices. In the idle state, the user has only one primary task: select a document. Once loaded, secondary management actions become relevant.
---

## DEC-004: Seaport Feeder Fleet Planning with BALM Capacity Engine & GDPR Pseudonymization
- **Date:** October 2026
- **Problem:** Generic RedLine code lacked domain-specific transport logistics for Schäfer & SIS Interlogistik GmbH. Heavy freight transport from Hamburg seaport terminals (Unikai, CTA) along the A7/A5 corridor faces strict German Federal Logistics and Mobility Office (BALM) axle/payload regulations (§ 34 StVZO), and driver tracking triggers strict German Works Council (Betriebsrat) and GDPR Art. 5 rules.
- **Three Options Considered:**
  1. *Option A:* Generic truck icon with mock status.
  2. *Option B:* Direct real-time GPS telemetry from commercial cloud telematics (Trimble/Webfleet) streaming raw coordinates.
  3. *Option C (Chosen):* Deterministic BALM § 34 StVZO capacity engine (rejects overloads exceeding 33/34 pallets or 24.0 tonnes payload) + Sovereign vector GIS A7/A5 corridor map + GDPR Art. 5 driver pseudonymization (`DRV-HAM-491`) + 90-day telematics pruning routine.
- **Why Option C Won:** Prevents illegal transport dispatches before vehicles leave Hamburg seaport. Eliminates company liability under § 34 StVZO. Strictly satisfies European data privacy laws and German Works Council agreements with zero external cloud dependencies.
- **When To Reconsider:** When electric mega-trailer fleet with dynamic battery axle weight distributions is integrated.

---

## DEC-005: 5-Tab Ergonomics & Nested Sub-Views vs. Tab Bloat (Hick's Law)
- **Date:** October 2026
- **Problem:** Adding new capabilities (Telematics, Feeder Fleet, GoBD Ledger, IT Console) threatened to expand navigation into 7 or 8 tabs, causing cognitive fatigue and clutter.
- **Three Options Considered:**
  1. *Option A:* Create separate top tabs for "Feeder Fleet", "Telematics Map", "Audit Ledger", and "IT Console".
  2. *Option B (Chosen):* Restrict primary navigation to exactly 5 distinct domain tabs:
     - Tab 1: `Document Audit`
     - Tab 2: `3-Way Match`
     - Tab 3: `Quarantine & Demurrage`
     - Tab 4: `Dispatch & Telematics` (with Map vs. Tours sub-view toggles)
     - Tab 5: `Audit-Ledger & IT` (with Table vs. IT Console sub-view toggles)
  3. *Option C:* Move IT console to an external standalone dashboard.
- **Why Option B Won:** Preserves Hick's Law by keeping top-level cognitive choices limited to 5 clear operational domains. Sub-views within tabs allow dispatchers and IT engineers to toggle between detail levels without context switching.
- **When To Reconsider:** If S-Group splits dispatcher roles and IT integration roles into separate enterprise portal permissions.

