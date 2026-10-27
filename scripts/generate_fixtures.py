"""Script to generate realistic synthetic Rate Confirmation PDF fixtures for Haulitz."""

from pathlib import Path
import pymupdf

OUTPUT_DIR = Path("samples")
OUTPUT_DIR.mkdir(exist_ok=True)

def create_pdf(filename: str, text_content: list[tuple[str, int, bool]]):
    """Creates a clean, realistic rate confirmation PDF using PyMuPDF.
    text_content is a list of (text_line, font_size, is_bold).
    """
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)  # Standard Letter
    
    y = 40
    for line, size, is_bold in text_content:
        font_name = "helv"
        page.insert_text(pymupdf.Point(40, y), line, fontsize=size, fontname=font_name)
        y += size + 6
        if y > 750:
            page = doc.new_page(width=612, height=792)
            y = 40
            
    pdf_path = OUTPUT_DIR / filename
    doc.save(str(pdf_path))
    doc.close()
    print(f"Generated: {pdf_path}")

# 1. Clean Dry Van
clean_dry_van = [
    ("APEX FREIGHT LOGISTICS INC - RATE CONFIRMATION", 16, True),
    ("--------------------------------------------------------------------------------", 10, False),
    ("LOAD NUMBER: LD-2026-1001                              DATE: 2026-09-29", 11, True),
    ("BROKER: Apex Freight Logistics (MC-654321 / DOT-1234567)", 11, False),
    ("CARRIER: Swift Haulers (MC-123456 / DOT-7654321)", 11, True),
    ("EQUIPMENT: Dry Van                                     WEIGHT: 34,000 lbs", 11, False),
    ("COMMODITY: General Merchandise (Palletized)", 11, False),
    ("", 8, False),
    ("STOP SEQUENCE & SCHEDULE:", 12, True),
    ("Stop 1 (PICKUP): Acme Warehouse, 100 Industrial Pkwy, Dallas, TX 75201", 10, False),
    ("   Appointment Date: 2026-10-01 | Time: 08:00 - 12:00", 10, False),
    ("Stop 2 (DELIVERY): Retail Distribution Center, 500 Commerce Way, Atlanta, GA 30301", 10, False),
    ("   Appointment Date: 2026-10-03 | Time: 13:00 - 17:00", 10, False),
    ("", 8, False),
    ("RATE DETAILS & CHARGES:", 12, True),
    ("   Line Haul Rate: $2,400.00", 11, False),
    ("   Fuel Surcharge: $0.00", 11, False),
    ("   TOTAL AGREED RATE: $2,400.00", 12, True),
    ("PAYMENT TERMS: Net 30 Days upon receipt of clear BOL", 10, False),
    ("", 8, False),
    ("SPECIAL INSTRUCTIONS:", 10, True),
    ("Driver must check in upon arrival. Standard 2 hours free time for loading/unloading.", 9, False)
]

# 2. Complex Reefer
complex_reefer = [
    ("FROSTLINE LOGISTICS LLC - REEFER RATE CONFIRMATION", 16, True),
    ("--------------------------------------------------------------------------------", 10, False),
    ("LOAD NUMBER: LD-2026-99501                              DATE: 2026-09-29", 11, True),
    ("BROKER: FrostLine Logistics (MC-222222 / DOT-4444444)", 11, False),
    ("CARRIER: Arctic Express (MC-555555 / DOT-8888888)", 11, True),
    ("EQUIPMENT: Reefer (Refrigerated)                        WEIGHT: 41,000 lbs", 11, False),
    ("COMMODITY: Frozen Seafood & Dairy", 11, False),
    ("TEMPERATURE REQUIREMENT: Continuous -10°F to 0°F (Strict Monitoring)", 11, True),
    ("", 8, False),
    ("STOPS & SCHEDULE:", 12, True),
    ("Stop 1 (PICKUP): Pacific Cold Storage, 1200 Harbor Dr, Seattle, WA 98101", 10, False),
    ("   Appointment Date: 2026-10-01 | Time: 06:00 - 08:00", 10, False),
    ("Stop 2 (DELIVERY): FreshCo Food Distribution, 400 Alpine Rd, Denver, CO 80201", 10, False),
    ("   Appointment Date: 2026-10-02 | Time: 10:00 - 14:00", 10, False),
    ("Stop 3 (DELIVERY): Mountain Foods DC, 800 Valley View, Salt Lake City, UT 84101", 10, False),
    ("   Appointment Date: 2026-10-03 | Time: 08:00 - 12:00", 10, False),
    ("", 8, False),
    ("RATE DETAILS & ACCESSORIALS:", 12, True),
    ("   Line Haul Rate: $4,200.00", 11, False),
    ("   Fuel Surcharge: $504.00", 11, False),
    ("   Accessorial: Temp Monitoring Fee - $150.00", 10, False),
    ("   Accessorial: Stop-off Charge - $250.00", 10, False),
    ("   TOTAL AGREED RATE: $5,104.00", 12, True),
    ("", 8, False),
    ("DETENTION & PENALTY CLAUSES:", 11, True),
    ("   - Detention: 2 hours free time. $50.00/hr thereafter (Max $300.00).", 9, False),
    ("   - Missed Check-Call Penalty: $250.00 deduction if daily check-call is missed.", 9, False),
    ("   - Temp Deviation Fine: $1,000.00 penalty for product temperature exceeding 5°F.", 9, False)
]

# 3. Overweight Flag
overweight_flag = [
    ("TITAN FREIGHT BROKERAGE - RATE CONFIRMATION", 16, True),
    ("--------------------------------------------------------------------------------", 10, False),
    ("LOAD NUMBER: LD-2026-OVER                               DATE: 2026-09-29", 11, True),
    ("BROKER: Titan Freight Brokerage (MC-999111 / DOT-3332221)", 11, False),
    ("CARRIER: Swift Haulers (MC-123456 / DOT-7654321)", 11, True),
    ("EQUIPMENT: Dry Van                                     WEIGHT: 48,500 lbs", 12, True),
    ("COMMODITY: Concentrated Steel Coils / Heavy Freight", 11, False),
    ("", 8, False),
    ("STOP SEQUENCE & SCHEDULE:", 12, True),
    ("Stop 1 (PICKUP): Heavy Metal Mill, 88 Industrial Way, Gary, IN 46401", 10, False),
    ("   Appointment Date: 2026-10-02 | Time: 07:00 - 11:00", 10, False),
    ("Stop 2 (DELIVERY): Stamping Plant #3, 200 Auto Blvd, Detroit, MI 48201", 10, False),
    ("   Appointment Date: 2026-10-03 | Time: 12:00 - 16:00", 10, False),
    ("", 8, False),
    ("RATE DETAILS & CHARGES:", 12, True),
    ("   Line Haul Rate: $1,850.00", 11, False),
    ("   Fuel Surcharge: $250.00", 11, False),
    ("   TOTAL AGREED RATE: $2,100.00", 12, True),
    ("", 8, False),
    ("ATTENTION: Heavy Load! Carrier responsible for checking bridge laws and axle weights.", 10, True)
]

# 4. Revoked Carrier
revoked_carrier = [
    ("NATIONAL LOGISTICS GROUP - RATE CONFIRMATION", 16, True),
    ("--------------------------------------------------------------------------------", 10, False),
    ("LOAD NUMBER: LD-2026-REVOKED                            DATE: 2026-09-29", 11, True),
    ("BROKER: National Logistics Group (MC-554433 / DOT-1122334)", 11, False),
    ("CARRIER: Revoked Carrier LLC (MC-789012 / DOT-9999999)", 12, True),
    ("EQUIPMENT: Dry Van                                     WEIGHT: 36,000 lbs", 11, False),
    ("COMMODITY: Paper Products / Cardboard Boxes", 11, False),
    ("", 8, False),
    ("STOP SEQUENCE & SCHEDULE:", 12, True),
    ("Stop 1 (PICKUP): Paper Mill Plant, 12 Paper Mill Rd, Memphis, TN 38101", 10, False),
    ("   Appointment Date: 2026-10-01 | Time: 09:00 - 13:00", 10, False),
    ("Stop 2 (DELIVERY): Packaging Solutions DC, 450 Logistics Hub, Nashville, TN 37201", 10, False),
    ("   Appointment Date: 2026-10-02 | Time: 10:00 - 14:00", 10, False),
    ("", 8, False),
    ("RATE DETAILS & CHARGES:", 12, True),
    ("   Line Haul Rate: $1,500.00", 11, False),
    ("   Fuel Surcharge: $150.00", 11, False),
    ("   TOTAL AGREED RATE: $1,650.00", 12, True),
    ("", 8, False),
    ("CARRIER CERTIFICATION: Carrier certifies active operating authority and valid insurance.", 10, False)
]

create_pdf("clean_dry_van.pdf", clean_dry_van)
create_pdf("complex_reefer.pdf", complex_reefer)
create_pdf("overweight_flag.pdf", overweight_flag)
create_pdf("revoked_carrier.pdf", revoked_carrier)

print("\nAll 4 synthetic PDF fixtures generated in samples/ directory successfully!")
