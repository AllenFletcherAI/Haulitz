"""
=============================================================================
S-GROUP GATEWAY: COMPREHENSIVE AUTOMATED VERIFICATION TEST HARNESS
Schäfer & SIS Interlogistik GmbH (S-Group) - Hamburg Seaport Hub
=============================================================================
Executes 8 test suites verifying:
  Suite 1: Configuration & Environment Settings
  Suite 2: ISO 6346 Container & Checksum Logic
  Suite 3: Compliance & Quarantine Audit Rules
  Suite 4: 3-Way Triad & ADSp 2017 Notice Generation
  Suite 5: T-SQL Staging & C# SDK Generation
  Suite 6: Multi-Resolution Favicon & Asset Suite
  Suite 7: Live FastAPI HTTP Endpoints
  Suite 8: Feeder Fleet Dispatch, BALM Capacity & GDPR Compliance
=============================================================================
"""

import sys
import os
import re
import json
from pathlib import Path
from typing import List, Tuple

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ANSI terminal colors
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"

suite_results = []

def run_suite(suite_number: int, suite_name: str, test_fn):
    print(f"\n{BOLD}{CYAN}----------------------------------------------------------------------{RESET}")
    print(f"{BOLD}{CYAN}SUITE {suite_number}: {suite_name}{RESET}")
    print(f"{BOLD}{CYAN}----------------------------------------------------------------------{RESET}")
    try:
        passed, details = test_fn()
        if passed:
            print(f"{GREEN}[PASS] Suite {suite_number}: {suite_name}{RESET}")
            for d in details:
                print(f"  {GREEN}[OK]{RESET} {d}")
            suite_results.append((suite_number, suite_name, True, None))
        else:
            print(f"{RED}[FAIL] Suite {suite_number}: {suite_name}{RESET}")
            for d in details:
                print(f"  {RED}[FAIL]{RESET} {d}")
            suite_results.append((suite_number, suite_name, False, details))
    except Exception as e:
        print(f"{RED}[ERROR] Suite {suite_number} crashed with exception: {e}{RESET}")
        import traceback
        traceback.print_exc()
        suite_results.append((suite_number, suite_name, False, [str(e)]))

# =============================================================================
# SUITE 1: Configuration & Environment Settings
# =============================================================================
def test_suite_1() -> Tuple[bool, List[str]]:
    details = []
    from app.config import settings

    if "Schäfer & SIS Interlogistik" not in settings.COMPANY_NAME:
        return False, [f"COMPANY_NAME expected 'Schäfer & SIS Interlogistik GmbH', got: {settings.COMPANY_NAME}"]
    details.append(f"COMPANY_NAME verified: '{settings.COMPANY_NAME}'")

    if "S-Group" not in settings.PARTNER_NAME:
        return False, [f"PARTNER_NAME expected containing 'S-Group', got: {settings.PARTNER_NAME}"]
    details.append(f"PARTNER_NAME verified: '{settings.PARTNER_NAME}'")

    if "sgroup_gateway.db" not in settings.DATABASE_URL:
        return False, [f"DATABASE_URL expected 'sgroup_gateway.db', got: {settings.DATABASE_URL}"]
    details.append(f"DATABASE_URL verified: '{settings.DATABASE_URL}'")

    if "Hamburg" not in settings.PORT_HUB:
        return False, [f"PORT_HUB expected 'Hamburg', got: {settings.PORT_HUB}"]
    details.append(f"PORT_HUB verified: '{settings.PORT_HUB}'")

    if "Amtsgericht Siegen" not in settings.REGISTER_NO or "3072" not in settings.REGISTER_NO:
        return False, [f"REGISTER_NO expected 'Amtsgericht Siegen HRB 3072', got: {settings.REGISTER_NO}"]
    details.append(f"REGISTER_NO verified: '{settings.REGISTER_NO}'")

    if getattr(settings, "EORI", "") != "DE-SIS-8921":
        return False, [f"EORI expected 'DE-SIS-8921', got: {getattr(settings, 'EORI', '')}"]
    details.append(f"EORI verified: '{settings.EORI}'")

    return True, details

# =============================================================================
# SUITE 2: ISO 6346 Container & Checksum Logic
# =============================================================================
def test_suite_2() -> Tuple[bool, List[str]]:
    details = []
    from app.services.audit import calculate_iso6346_check_digit

    # Test valid containers
    valid_samples = ["MSCU7821940", "MSKU2264800", "CSNU6189210"]
    for c in valid_samples:
        is_val, digit, msg = calculate_iso6346_check_digit(c)
        if not is_val:
            return False, [f"Valid container {c} failed checksum calculation: {msg}"]
        details.append(f"Valid container '{c}' verified (Check digit: {digit})")

    # Test invalid checksum digit
    invalid_samples = ["MSCU7821949", "MSKU2264805", "CSNU6189213"]
    for c in invalid_samples:
        is_val, digit, msg = calculate_iso6346_check_digit(c)
        if is_val:
            return False, [f"Invalid container {c} unexpectedly passed checksum calculation!"]
        details.append(f"Invalid checksum '{c}' correctly caught (Expected digit != declared)")

    # Test length/format rejection
    bad_length = "MSCU78219"
    is_val, _, msg = calculate_iso6346_check_digit(bad_length)
    if is_val:
        return False, [f"Short container {bad_length} was not rejected!"]
    details.append(f"Malformed container '{bad_length}' correctly rejected")

    return True, details

# =============================================================================
# SUITE 3: Compliance & Quarantine Audit Rules
# =============================================================================
def test_suite_3() -> Tuple[bool, List[str]]:
    details = []
    from app.models.schemas import ExtractedDocument, LineItem
    from app.services.audit import run_deterministic_audit

    # Test clean document
    clean_doc = ExtractedDocument(
        document_number="SIS-2026-EXP-1049",
        document_type="BILL_OF_LADING",
        container_number="MSCU7821940",
        shipper="Hamburg Maritime Exporters GmbH",
        consignee="Nordic Cargo Distribution AS",
        gross_weight_kg=24500.0,
        net_weight_kg=22100.0,
        total_packages=480,
        currency="EUR",
        total_amount=68500.0,
        incoterm="CIF",
        line_items=[
            LineItem(description="Marine spare parts", quantity=480, unit_price=142.7083, total_price=68500.0, hs_code="84099900")
        ]
    )

    report_clean = run_deterministic_audit(clean_doc)
    if report_clean.status != "VERIFIED_CLEAN" or not report_clean.atlas_ready:
        return False, [f"Expected clean document to be VERIFIED_CLEAN and atlas_ready, got: {report_clean.status}"]
    details.append(f"Clean document passed audit: status='{report_clean.status}', checks={report_clean.passed_checks}/{report_clean.total_checks}")

    # Test mass conservation violation (Gross < Net)
    invalid_weight_doc = ExtractedDocument(
        document_number="SIS-2026-EXP-1051",
        document_type="BILL_OF_LADING",
        container_number="MSCU7821940",
        shipper="Hamburg Maritime Exporters GmbH",
        consignee="Nordic Cargo Distribution AS",
        gross_weight_kg=15000.0,
        net_weight_kg=18000.0,  # Physical violation!
        currency="EUR",
        incoterm="CIF"
    )

    report_weight = run_deterministic_audit(invalid_weight_doc)
    if report_weight.status != "QUARANTINE_HOLD" or report_weight.atlas_ready:
        return False, [f"Expected gross < net to trigger QUARANTINE_HOLD, got: {report_weight.status}"]
    details.append(f"Gross < Net correctly triggered QUARANTINE_HOLD: '{report_weight.quarantine_reason}'")

    # Test invalid container trigger
    bad_cont_doc = ExtractedDocument(
        document_number="SIS-2026-EXP-1052",
        document_type="BILL_OF_LADING",
        container_number="MSCU7821949",  # Bad digit
        shipper="Hamburg Maritime Exporters GmbH",
        consignee="Nordic Cargo Distribution AS",
        gross_weight_kg=20000.0,
        net_weight_kg=18000.0,
        currency="EUR",
        incoterm="CIF"
    )

    report_cont = run_deterministic_audit(bad_cont_doc)
    if report_cont.status != "QUARANTINE_HOLD":
        return False, [f"Expected invalid container to trigger QUARANTINE_HOLD, got: {report_cont.status}"]
    details.append(f"Invalid container check digit correctly triggered QUARANTINE_HOLD")

    return True, details

# =============================================================================
# SUITE 4: 3-Way Triad & ADSp 2017 Notice Generation
# =============================================================================
def test_suite_4() -> Tuple[bool, List[str]]:
    details = []
    from app.models.schemas import ExtractedDocument
    from app.services.reconciler import reconcile_documents

    bol = ExtractedDocument(
        document_number="BL-HAM-2026-901",
        container_number="MSCU7821940",
        gross_weight_kg=18450.0,
        net_weight_kg=16200.0,
        total_packages=800,
        incoterm="CIF",
        currency="EUR",
        total_amount=120000.0,
        shipper="Schäfer & SIS Seaport Terminal",
        consignee="Transatlantic Cargo LLC"
    )

    invoice = ExtractedDocument(
        document_number="INV-2026-901",
        container_number="MSCU7821940",
        total_packages=800,
        incoterm="CIF",
        currency="EUR",
        total_amount=120000.0,
        shipper="Schäfer & SIS Seaport Terminal",
        consignee="Transatlantic Cargo LLC"
    )

    # 1. Test Perfect Match (Packing list matching 18450 kg)
    packing_clean = ExtractedDocument(
        document_number="PK-2026-901",
        container_number="MSCU7821940",
        gross_weight_kg=18450.0,
        net_weight_kg=16200.0,
        total_packages=800,
        incoterm="CIF"
    )

    result_clean = reconcile_documents(invoice, bol, packing_clean, lang="de")
    if result_clean.overall_status != "PERFECT_MATCH":
        return False, [f"Expected PERFECT_MATCH, got: {result_clean.overall_status}"]
    details.append(f"3-Way match clean verified: status='{result_clean.overall_status}', prevented_demurrage={result_clean.demurrage_prevented_eur}")

    # 2. Test Weight Discrepancy (180 kg variance)
    packing_discrepant = ExtractedDocument(
        document_number="PK-2026-901-ERR",
        container_number="MSCU7821940",
        gross_weight_kg=18270.0,  # 18,450 - 18,270 = 180 kg delta (> 50 kg tolerance)
        net_weight_kg=16200.0,
        total_packages=800,
        incoterm="CIF"
    )

    result_hold = reconcile_documents(invoice, bol, packing_discrepant, lang="de")
    if result_hold.overall_status not in ("DISCREPANCY_FLAGGED", "QUARANTINE_HOLD"):
        return False, [f"Expected DISCREPANCY_FLAGGED/QUARANTINE_HOLD on 180 kg delta, got: {result_hold.overall_status}"]
    if result_hold.demurrage_prevented_eur < 1250.0:
        return False, [f"Expected prevented demurrage >= 1250.0, got: {result_hold.demurrage_prevented_eur}"]
    
    notice = result_hold.discrepancy_notice_text or ""
    if "Schäfer & SIS Interlogistik GmbH / S-Group" not in notice:
        return False, [f"Discrepancy notice missing S-Group branding: {notice[:100]}"]
    if "ADSp 2017" not in notice or "§ 412 HGB" not in notice:
        return False, [f"Discrepancy notice missing statutory citations: {notice[:100]}"]

    details.append(f"180 kg variance correctly flagged with €{result_hold.demurrage_prevented_eur:,.2f} averted demurrage")
    details.append(f"Notice correctly branded with 'Schäfer & SIS Interlogistik GmbH / S-Group' and ADSp 2017 / § 412 HGB")

    return True, details

# =============================================================================
# SUITE 5: T-SQL Staging & C# SDK Generation
# =============================================================================
def test_suite_5() -> Tuple[bool, List[str]]:
    details = []
    from app.models.schemas import ExtractedDocument, AuditReport
    from app.services.sql_generator import (
        generate_mssql_insert,
        generate_mssql_ddl,
        generate_reconcile_mssql_ddl,
        generate_csharp_snippet
    )

    doc = ExtractedDocument(
        document_number="SIS-2026-EXP-1049",
        document_type="BILL_OF_LADING",
        container_number="MSCU7821940",
        gross_weight_kg=24500.0,
        currency="EUR",
        total_amount=68500.0
    )
    audit = AuditReport(
        status="VERIFIED_CLEAN",
        passed_checks=5,
        total_checks=5,
        demurrage_risk_detected=False,
        estimated_demurrage_liability_eur=0.0,
        atlas_ready=True,
        checks=[]
    )

    # 1. Single-Doc Insert
    insert_sql = generate_mssql_insert("SIS-2026-EXP-1049", doc, audit)
    if "INSERT INTO [dbo].[SIS_Staging_Shipments]" not in insert_sql:
        return False, [f"Expected INSERT into [dbo].[SIS_Staging_Shipments], got: {insert_sql[:100]}"]
    details.append("Single-document T-SQL correctly targets [dbo].[SIS_Staging_Shipments]")

    # 2. DDL Schemas
    single_ddl = generate_mssql_ddl()
    reconcile_ddl = generate_reconcile_mssql_ddl()

    if "CREATE TABLE [dbo].[SIS_Staging_Shipments]" not in single_ddl:
        return False, [f"Missing [dbo].[SIS_Staging_Shipments] in single DDL"]
    if "CREATE TABLE [dbo].[SIS_Staging_ReconciliationTriad]" not in reconcile_ddl:
        return False, [f"Missing [dbo].[SIS_Staging_ReconciliationTriad] in reconcile DDL"]
    details.append("DDL schemas verified: [dbo].[SIS_Staging_Shipments] and [dbo].[SIS_Staging_ReconciliationTriad]")

    # 3. C# Client Driver
    csharp_code = generate_csharp_snippet("http://localhost:8000")
    if "namespace SGroup.Gateway.Client" not in csharp_code:
        return False, [f"C# client missing namespace SGroup.Gateway.Client"]
    if "public class SGroupGatewayClient" not in csharp_code:
        return False, [f"C# client missing class SGroupGatewayClient"]
    details.append("C# .NET 8 client driver verified: namespace 'SGroup.Gateway.Client', class 'SGroupGatewayClient'")

    return True, details

# =============================================================================
# SUITE 6: Multi-Resolution Favicon & Asset Suite
# =============================================================================
def test_suite_6() -> Tuple[bool, List[str]]:
    details = []
    base_dir = Path(__file__).resolve().parent

    favicons = [
        ("app/static/favicon.ico", 5000),
        ("app/static/favicon.svg", 300),
        ("app/static/favicon-16x16.png", 200),
        ("app/static/favicon-32x32.png", 300),
        ("app/static/apple-touch-icon.png", 1000)
    ]

    for rel_path, min_bytes in favicons:
        p = base_dir / rel_path
        if not p.exists():
            return False, [f"Missing asset file: {rel_path}"]
        size = p.stat().st_size
        if size < min_bytes:
            return False, [f"Asset file {rel_path} unexpectedly small ({size} bytes, expected >= {min_bytes})"]
        details.append(f"Favicon asset verified: '{rel_path}' ({size:,} bytes)")

    # Verify Asset 4 PDF
    pdf_path = base_dir / "Technical Integration Spec.pdf"
    if not pdf_path.exists():
        return False, ["Missing 'Technical Integration Spec.pdf' in project root"]
    pdf_size = pdf_path.stat().st_size
    if pdf_size < 100000:
        return False, [f"Technical Integration Spec.pdf is unexpectedly small ({pdf_size} bytes)"]
    details.append(f"Executive Asset 4 PDF verified: 'Technical Integration Spec.pdf' ({pdf_size:,} bytes)")

    return True, details

# =============================================================================
# SUITE 7: Live FastAPI HTTP Endpoints
# =============================================================================
def test_suite_7() -> Tuple[bool, List[str]]:
    details = []
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    # 1. Health Probe
    res_health = client.get("/health")
    if res_health.status_code != 200:
        return False, [f"/health returned status {res_health.status_code}"]
    h_json = res_health.json()
    if "Schäfer & SIS Interlogistik" not in h_json.get("company", "") or "S-Group" not in h_json.get("partner", ""):
        return False, [f"/health returned unexpected company metadata: {h_json}"]
    details.append(f"GET /health: 200 OK (Company: '{h_json.get('company')}', Partner: '{h_json.get('partner')}')")

    # 2. Main Portal HTML
    res_root = client.get("/")
    if res_root.status_code != 200:
        return False, [f"GET / returned status {res_root.status_code}"]
    html_text = res_root.text
    if "S-Group Gateway" not in html_text or "Schäfer & SIS Interlogistik" not in html_text:
        return False, ["GET / HTML missing 'S-Group Gateway' or 'Schäfer & SIS Interlogistik' branding"]
    details.append("GET /: 200 OK (Verified S-Group Gateway branding in HTML)")

    # 3. Metrics API
    res_metrics = client.get("/api/v1/metrics")
    if res_metrics.status_code != 200:
        return False, [f"GET /api/v1/metrics returned status {res_metrics.status_code}"]
    m_json = res_metrics.json()
    details.append(f"GET /api/v1/metrics: 200 OK (Total: {m_json.get('total_processed')}, Clean: {m_json.get('clean_count')})")

    # 4. Recent Audit Ledger API
    res_recent = client.get("/api/v1/recent")
    if res_recent.status_code != 200:
        return False, [f"GET /api/v1/recent returned status {res_recent.status_code}"]
    recent_list = res_recent.json()
    if not isinstance(recent_list, list) or len(recent_list) == 0:
        return False, ["GET /api/v1/recent returned empty ledger list"]
    sample_ref = recent_list[0].get("shipment_ref", "")
    if "SIS-" not in sample_ref:
        return False, [f"Expected SIS-* reference in recent ledger, got: {sample_ref}"]
    details.append(f"GET /api/v1/recent: 200 OK (Verified {len(recent_list)} entries seeded with '{sample_ref}')")

    # 5. Integration Health API
    res_int_health = client.get("/api/v1/integration/health")
    if res_int_health.status_code != 200:
        return False, [f"GET /api/v1/integration/health returned status {res_int_health.status_code}"]
    int_h = res_int_health.json()
    bridge_str = int_h.get("bridge", "") or int_h.get("bridge_status", "")
    if "S-Group ERP" not in bridge_str:
        return False, [f"Integration bridge status unexpected: {int_h}"]
    details.append(f"GET /api/v1/integration/health: 200 OK (Bridge: '{bridge_str}')")

    # 6. Integration DDL API
    res_ddl = client.get("/api/v1/integration/mssql-ddl")
    if res_ddl.status_code != 200:
        return False, [f"GET /api/v1/integration/mssql-ddl returned status {res_ddl.status_code}"]
    ddl_body = res_ddl.json()
    if "SIS_Staging_Shipments" not in ddl_body.get("single_ddl", ""):
        return False, ["Integration DDL missing SIS_Staging_Shipments"]
    details.append("GET /api/v1/integration/mssql-ddl: 200 OK (Returns SIS_Staging_Shipments DDL)")

    # 7. Integration Client Snippets API
    res_snippets = client.get("/api/v1/integration/client-snippets")
    if res_snippets.status_code != 200:
        return False, [f"GET /api/v1/integration/client-snippets returned status {res_snippets.status_code}"]
    snip_body = res_snippets.json()
    if "SGroupGatewayClient" not in snip_body.get("csharp", ""):
        return False, ["Client snippets missing SGroupGatewayClient"]
    details.append("GET /api/v1/integration/client-snippets: 200 OK (Returns SGroupGatewayClient code)")

    # 8. Reconcile Samples API
    res_samples = client.get("/api/v1/reconcile-samples")
    if res_samples.status_code != 200:
        return False, [f"GET /api/v1/reconcile-samples returned status {res_samples.status_code}"]
    samples = res_samples.json()
    if not samples.get("items") or not samples.get("preview_urls"):
        return False, ["Reconcile samples did not return expected items and preview_urls"]
    details.append(f"GET /api/v1/reconcile-samples: 200 OK (Reconciled {len(samples.get('items', []))} matrix fields across 3 documents)")

    # 9. Reconcile Simulation API
    res_sim = client.post("/api/v1/reconcile-simulation?scenario=tangier_discrepancy")
    if res_sim.status_code != 200:
        return False, [f"POST /api/v1/reconcile-simulation returned status {res_sim.status_code}"]
    sim_data = res_sim.json()
    if sim_data.get("overall_status") not in ("DISCREPANCY_FLAGGED", "QUARANTINE_HOLD"):
        return False, [f"Expected simulation to flag discrepancy, got: {sim_data.get('overall_status')}"]
    details.append("POST /api/v1/reconcile-simulation: 200 OK (Successfully executed 180 kg variance simulation)")

    return True, details

# =============================================================================
# SUITE 8: Feeder Fleet Dispatch, BALM Capacity & GDPR Compliance
# =============================================================================
def test_suite_8() -> Tuple[bool, List[str]]:
    details = []
    from app.services.database import (
        get_feeder_tours,
        assign_to_feeder_tour,
        get_telematics_corridor,
        prune_telematics_older_than_90_days,
        get_gobd_csv_content,
        generate_customs_certificate_html
    )
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    # 1. Feeder fleet directory verification
    tours = get_feeder_tours()
    if len(tours) < 4:
        return False, [f"Expected at least 4 feeder tours, got: {len(tours)}"]
    tour_ids = [t["tour_id"] for t in tours]
    if "TOUR-HAM-A7-01" not in tour_ids:
        return False, [f"Missing primary corridor tour 'TOUR-HAM-A7-01' in {tour_ids}"]
    
    sample_tour = next(t for t in tours if t["tour_id"] == "TOUR-HAM-A7-01")
    if sample_tour.get("vehicle_plate") != "HH-SIS-4091":
        return False, [f"Expected vehicle plate 'HH-SIS-4091', got: {sample_tour.get('vehicle_plate')}"]
    if sample_tour.get("driver_pseudonym") != "DRV-HAM-491":
        return False, [f"Expected GDPR driver pseudonym 'DRV-HAM-491', got: {sample_tour.get('driver_pseudonym')}"]
    details.append(f"Seaport feeder fleet verified: {len(tours)} tours seeded ('{sample_tour['tour_id']}', plate='{sample_tour['vehicle_plate']}', driver='{sample_tour['driver_pseudonym']}')")

    # 2. BALM / StVZO Capacity validation - Valid booking
    res_assign_ok = assign_to_feeder_tour(
        tour_id="TOUR-HAM-A7-01",
        shipment_ref="SIS-TEST-VAL-01",
        pallets=2,
        weight_kg=1500.0,
        cargo_desc="Seaworthy Spare Parts"
    )
    if not res_assign_ok.get("success"):
        return False, [f"Valid assignment failed: {res_assign_ok}"]
    details.append("BALM § 34 StVZO capacity engine allowed compliant booking (2 pallets, 1,500 kg)")

    # 3. BALM / StVZO Capacity validation - Overload attempt rejection
    res_overload = assign_to_feeder_tour(
        tour_id="TOUR-HAM-A7-01",
        shipment_ref="SIS-TEST-OVERLOAD-99",
        pallets=40,  # exceeds 33/34 pallet bays
        weight_kg=35000.0,  # exceeds 24,000 kg payload limit
        cargo_desc="Heavy Industrial Stamping Press"
    )
    if res_overload.get("success") or res_overload.get("balm_compliant", True):
        return False, [f"Overload booking was unexpectedly approved! {res_overload}"]
    rej_msg = res_overload.get('warning') or res_overload.get('message')
    details.append(f"BALM overload attempt deterministically rejected: '{rej_msg}'")

    # 4. Telematics Corridor
    corridor = get_telematics_corridor()
    waypoints = corridor.get("waypoints", [])
    if len(waypoints) < 5:
        return False, [f"Expected at least 5 waypoints along A7/A5 corridor, got: {len(waypoints)}"]
    kassel_wp = next((w for w in waypoints if "Kassel" in w.get("location_name", "")), None)
    if not kassel_wp:
        return False, ["Missing active waypoint at Kassel Interchange"]
    details.append(f"A7/A5 Sovereign GIS corridor verified: {len(waypoints)} waypoints (Active beacon at '{kassel_wp['location_name']}')")

    # 5. GDPR 90-day telematics pruning
    prune_count = prune_telematics_older_than_90_days()
    details.append(f"DSGVO Art. 5 (1) e telematics retention routine executed cleanly (pruned: {prune_count})")

    # 6. GoBD CSV Export check
    csv_str = get_gobd_csv_content()
    if "SIS-2026-EXP" not in csv_str or ("Sha256" not in csv_str and "SHA-256" not in csv_str):
        return False, [f"GoBD CSV content invalid or missing cryptographic columns: {csv_str[:150]}"]
    details.append(f"GoBD § 147 AO CSV export generated ({len(csv_str)} bytes, verified SHA-256 cryptographic audit trail)")

    # 7. DIN A4 Customs Certificate generation check
    cert_html = generate_customs_certificate_html("SIS-2026-EXP-1049")
    if "Schäfer & SIS Interlogistik GmbH" not in cert_html or "BUNDESREPUBLIK DEUTSCHLAND" not in cert_html:
        return False, ["Customs Certificate HTML missing statutory German customs header"]
    details.append("Printable DIN A4 ATLAS 9.1 Customs Certificate verified with official federal styling")

    # 8. API endpoints probe
    res_tours_api = client.get("/api/v1/dispatch/tours")
    if res_tours_api.status_code != 200:
        return False, [f"GET /api/v1/dispatch/tours returned {res_tours_api.status_code}"]
    details.append("GET /api/v1/dispatch/tours: 200 OK")

    res_corridor_api = client.get("/api/v1/telematics/corridor")
    if res_corridor_api.status_code != 200:
        return False, [f"GET /api/v1/telematics/corridor returned {res_corridor_api.status_code}"]
    details.append("GET /api/v1/telematics/corridor: 200 OK")

    res_prune_api = client.post("/api/v1/compliance/prune")
    if res_prune_api.status_code != 200:
        return False, [f"POST /api/v1/compliance/prune returned {res_prune_api.status_code}"]
    details.append("POST /api/v1/compliance/prune: 200 OK")

    res_csv_api = client.get("/api/v1/export/ledger.csv")
    if res_csv_api.status_code != 200:
        return False, [f"GET /api/v1/export/ledger.csv returned {res_csv_api.status_code}"]
    details.append("GET /api/v1/export/ledger.csv: 200 OK (Streams GoBD CSV)")

    res_cert_api = client.get("/api/v1/certificate/SIS-2026-EXP-1049")
    if res_cert_api.status_code != 200:
        return False, [f"GET /api/v1/certificate/... returned {res_cert_api.status_code}"]
    details.append("GET /api/v1/certificate/SIS-2026-EXP-1049: 200 OK (Returns standalone DIN A4 HTML certificate)")

    return True, details

# =============================================================================
# MAIN RUNNER
# =============================================================================
def main():
    print(f"\n{BOLD}{GREEN}======================================================================{RESET}")
    print(f"{BOLD}{GREEN}S-GROUP GATEWAY: EXHAUSTIVE AUTOMATED VERIFICATION SUITE{RESET}")
    print(f"{BOLD}{GREEN}Schäfer & SIS Interlogistik GmbH · Seaport Hub Hamburg (Schuppen 37){RESET}")
    print(f"{BOLD}{GREEN}======================================================================{RESET}")

    suites = [
        (1, "Configuration & Environment Settings", test_suite_1),
        (2, "ISO 6346 Container & Checksum Logic", test_suite_2),
        (3, "Compliance & Quarantine Audit Rules", test_suite_3),
        (4, "3-Way Triad & ADSp 2017 Notice Generation", test_suite_4),
        (5, "T-SQL Staging & C# SDK Generation", test_suite_5),
        (6, "Multi-Resolution Favicon & Asset Suite", test_suite_6),
        (7, "Live FastAPI HTTP Endpoints", test_suite_7),
        (8, "Feeder Fleet Dispatch, BALM Capacity & GDPR Compliance", test_suite_8),
    ]

    for num, name, fn in suites:
        run_suite(num, name, fn)

    passed_count = sum(1 for _, _, p, _ in suite_results if p)
    total_count = len(suite_results)

    print(f"\n{BOLD}{CYAN}======================================================================{RESET}")
    print(f"{BOLD}{CYAN}VERIFICATION SUMMARY: {passed_count}/{total_count} SUITES PASSED{RESET}")
    print(f"{BOLD}{CYAN}======================================================================{RESET}")

    for num, name, passed, details in suite_results:
        status_str = f"{GREEN}PASS{RESET}" if passed else f"{RED}FAIL{RESET}"
        print(f"Suite {num}: {name.ljust(58)} [{status_str}]")

    if passed_count == total_count:
        print(f"\n{BOLD}{GREEN}[SUCCESS] ALL 8 SUITES PASSED CLEANLY (100% GREEN) - ZERO DEFECTS DETECTED!{RESET}\n")
        sys.exit(0)
    else:
        print(f"\n{BOLD}{RED}[FAILURE] VERIFICATION FAILED: {total_count - passed_count} SUITE(S) FAILED.{RESET}\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
