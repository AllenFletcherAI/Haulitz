# Project Memory Handover (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 01

## 1. What We Finished (Done)
- Migrated branding completely from generic RedLine to Schäfer & SIS Interlogistik GmbH (S-Group).
- Bound database to `sgroup_gateway.db` with seeded real shipments (`SIS-2026-EXP-*`).
- Updated system prompts and canonical offline fixture fallbacks in `app/services/extractor.py`.
- Formatted ADSp 2017 Ziff. 19 & § 412 HGB discrepancy notices in `app/services/reconciler.py`.
- Generated T-SQL staging schema targeting `[dbo].[SIS_Staging_Shipments]` and `[dbo].[SIS_Staging_ReconciliationTriad]`.
- Implemented C# / .NET 8 client `SGroupGatewayClient` in namespace `SGroup.Gateway.Client`.
- Restored authentic S-Group 5-tab structure:
  - Tab 1: `Document Audit` (`#tab-pipeline`, `#view-pipeline`) with Sky Blue active styling.
  - Tab 2: `3-Way Match` (`#tab-reconcile`, `#view-reconcile`).
  - Tab 3: `Quarantine & Demurrage` (`#tab-quarantine`, `#view-quarantine`).
  - Tab 4: `Dispatch & Telematics` (`#tab-dispatch`, `#view-dispatch`): Seaport feeder fleet planning, BALM capacity validation, A7/A5 corridor sovereign vector map, GDPR Art. 5 driver pseudonymization (`DRV-HAM-491`), and 90-day telematics pruning.
  - Tab 5: `Audit-Ledger & IT` (`#tab-ledger`, `#view-ledger`): Consolidated § 147 AO / GoBD audit ledger with A4 Customs Certificate download, GoBD CSV export, and embedded enterprise IT console (`[dbo].[SIS_Staging_Shipments]`, C# .NET 8 client, live staging buffer).
- Implemented backend endpoints in FastAPI (`app/main.py`) and SQLite (`app/services/database.py`):
  - `GET /api/v1/dispatch/tours`: Live feeder tour statuses, vehicle plates, driver pseudonyms, and pallet/payload capacities.
  - `POST /api/v1/dispatch/assign`: Deterministic BALM § 34 StVZO axle/payload validation (rejects overload attempts).
  - `GET /api/v1/telematics/corridor`: Sovereign GIS waypoints along A7/A5 German national freight corridor.
  - `POST /api/v1/compliance/prune`: DSGVO Art. 5 (1) e / Works Council 90-day telematics pruning.
  - `GET /api/v1/export/ledger.csv`: GoBD § 147 AO CSV export streaming with UTF-8 BOM and SHA-256 seals.
  - `GET /api/v1/certificate/{shipment_ref}`: Standalone printable DIN A4 ATLAS 9.1 Customs Clearance Certificate.
- Eradicated all remaining generic RedLine red (`#DC2626`, `bg-red-600`) in active navigation, active tabs, and documentation buttons, enforcing S-Group Deep Navy (`#003366`) and Sky Blue (`#0284C7` / `#38BDF8`).
- Generated multi-resolution favicon set in S-Group Navy (`#003366`) and Sky Blue (`#38BDF8`).
- Compiled 4-page executive Asset 4 PDF (`Technical Integration Spec.pdf`) and generated page previews.
- Expanded `verify_all.py` test harness to 8 comprehensive test suites passing 100% green (8/8 suites, zero defects).
- Resolved DOM tag nesting defect where `view-dispatch` and `view-ledger` were inadvertently enclosed within `view-quarantine`. All 5 views are now verified siblings with clean 0-depth div balances.
- Added automatic pre-fetching of feeder fleet tours and recent ledger records on `DOMContentLoaded` for instant tab switching with zero flicker.

## 2. What We Are Working On Now
- Final presentation and verification review with user.

## 3. Broken Or Dangerous Items
- None. All 8 test suites pass cleanly with zero defects.
- Never write credentials or API keys into git tracked code.

## 4. What To Do Next
- Explore the interactive interface on `http://localhost:8000`.
- Verify the 5 navigation tabs and sub-views.

## 5. Do Not Touch
- `sgroup_gateway.db`: Live SQLite audit ledger with seeded records, feeder tours, and GoBD SHA-256 seals.
- `app/services/extractor.py` canonical fixture mapping: Required for 100% deterministic offline fallback during AI service quota limits.
- `ISO_6346_LETTER_MAP` in `app/services/audit.py`: International ISO standard Modulo-11 calculation values.
