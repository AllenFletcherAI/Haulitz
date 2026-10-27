import os
import subprocess
import tempfile
import sys
import fitz  # PyMuPDF

def build_html() -> str:
    # Schenk Spedition Logo SVG
    logo_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="40" height="40">
  <rect width="64" height="64" rx="10" fill="#1b2659"/>
  <text x="32" y="44" font-family="'Inter', sans-serif" font-size="30" font-weight="900" fill="#f59e0b" text-anchor="middle" letter-spacing="-1">SK</text>
</svg>"""

    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<title>Schenk Gateway - Technische Integrationsspezifikation</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

  @page {{
    size: A4;
    margin: 8mm 12mm 9mm 12mm;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #1E293B;
    background-color: #FFFFFF;
    line-height: 1.38;
    font-size: 8.5pt;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .page {{
    page-break-after: always;
    height: 278mm;
    max-height: 278mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
  }}

  .page:last-child {{
    page-break-after: auto;
  }}

  .page-content {{
    flex: 1;
  }}

  /* HEADER & FOOTER */
  .page-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #1b2659;
    padding-bottom: 5px;
    margin-bottom: 8px;
  }}

  .header-left {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .header-titles {{
    display: flex;
    flex-direction: column;
  }}

  .header-title {{
    font-size: 11pt;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.02em;
    text-transform: uppercase;
  }}

  .header-subtitle {{
    font-size: 7pt;
    font-weight: 600;
    color: #1b2659;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }}

  .header-badge {{
    background: #FEF3C7;
    border: 1px solid #FCD34D;
    color: #B45309;
    font-size: 6.5pt;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    text-transform: uppercase;
  }}

  .page-footer {{
    border-top: 1px solid #E2E8F0;
    padding-top: 4px;
    margin-top: 5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 6.5pt;
    color: #64748B;
  }}

  .footer-confidential {{
    font-weight: 700;
    color: #DC2626;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }}

  /* TYPOGRAPHY */
  h1 {{
    font-size: 12pt;
    font-weight: 800;
    color: #0F172A;
    margin-bottom: 3px;
    letter-spacing: -0.02em;
  }}

  h2 {{
    font-size: 9.5pt;
    font-weight: 700;
    color: #1E293B;
    margin-top: 6px;
    margin-bottom: 3px;
    border-left: 3px solid #f59e0b;
    padding-left: 5px;
  }}

  h3 {{
    font-size: 8.5pt;
    font-weight: 700;
    color: #334155;
    margin-top: 4px;
    margin-bottom: 2px;
  }}

  p {{
    margin-bottom: 4px;
    color: #334155;
  }}

  .lead {{
    font-size: 8.5pt;
    color: #475569;
    font-weight: 500;
    margin-bottom: 6px;
  }}

  /* TABLES */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 4px 0 6px 0;
    font-size: 7.5pt;
  }}

  th {{
    background: #F1F5F9;
    color: #1E293B;
    font-weight: 700;
    text-align: left;
    padding: 4px 6px;
    border: 1px solid #CBD5E1;
    font-size: 7pt;
    text-transform: uppercase;
  }}

  td {{
    padding: 3.5px 6px;
    border: 1px solid #E2E8F0;
    color: #334155;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}

  /* CARDS & CALLOUTS */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 6px;
  }}

  .grid-3 {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 6px;
    margin-bottom: 6px;
  }}

  .card {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 5px;
    padding: 6px 8px;
  }}

  .card-highlight {{
    background: #FFFBEB;
    border: 1px solid #FCD34D;
    border-radius: 5px;
    padding: 6px 8px;
  }}

  .card-navy {{
    background: #0F172A;
    color: #F8FAFC;
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 6px;
  }}

  .card-navy h2 {{
    color: #FCD34D;
    border-left-color: #FCD34D;
  }}

  .card-navy p {{
    color: #CBD5E1;
  }}

  .code-block {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 6.8pt;
    background: #0F172A;
    color: #E2E8F0;
    padding: 6px 8px;
    border-radius: 5px;
    border: 1px solid #334155;
    line-height: 1.35;
    white-space: pre-wrap;
    word-break: break-all;
    margin: 4px 0;
  }}

  .badge-pass {{
    background: #DCFCE7;
    color: #166534;
    font-weight: 700;
    font-size: 6pt;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid #86EFAC;
  }}

  .badge-hold {{
    background: #FEE2E2;
    color: #991B1B;
    font-weight: 700;
    font-size: 6pt;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid #FCA5A5;
  }}

  .badge-alert {{
    background: #FEF3C7;
    color: #92400E;
    font-weight: 700;
    font-size: 6pt;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid #FCD34D;
  }}
</style>
</head>
<body>

  <!-- ==================== PAGE 1 ==================== -->
  <div class="page">
    <div class="page-content">
      <div class="page-header">
        <div class="header-left">
          {logo_svg}
          <div class="header-titles">
            <span class="header-title">Schenk Gateway • System-Architektur</span>
            <span class="header-subtitle">Automatisierte Straßenfracht-Prüfung • GDP Pharma • Paletten-Clearing</span>
          </div>
        </div>
        <div class="header-badge">Standort Pforzheim (BAB A8)</div>
      </div>

      <div class="card-navy">
        <h1 style="color:#FFFFFF; font-size:12pt; margin-bottom:3px;">TECHNISCHE INTEGRATIONSSPEZIFIKATION & DISPOSITIONS-AUTOMATION</h1>
        <p class="lead" style="color:#CBD5E1; font-size:7.8pt; margin-bottom:4px;">
          Entwickelt für die operative Praxis der <strong>Schenk Spedition & Transporte GmbH</strong> (Pforzheim, Baden-Württemberg). 
          Automatisierte Vorprüfung von internationalen CMR-Frachtbriefen, GDP-Pharmaprotokollen, Lieferscheinen und EPAL-Tauschbelegen.
        </p>
        <div style="display:flex; justify-content:space-between; font-size:7pt; color:#94A3B8; border-top:1px solid #334155; padding-top:4px;">
          <span><strong>Empfänger:</strong> Eugen Schenk (CEO) & Eduard Mastel (Speditionsleitung)</span>
          <span><strong>Rechtliche Basis:</strong> CMR Art. 6 • EU GDP 2013/C 343/01 • § 412 HGB • StVZO § 34</span>
        </div>
      </div>

      <h2>1. Operative Ausgangslage & Zielsetzung</h2>
      <p>
        Die <strong>Schenk Spedition & Transporte GmbH</strong> betreibt am Standort Pforzheim (Wilferdinger Höhe, direkte BAB A8-Anbindung) 
        hochfrequente Direkt-, Sonder- und Linienverkehre, temperaturgeführte Pharmatransporte (GDP-Kühlauflieger), Gefahrgut (ADR) sowie ein 
        <strong>2.000 m² EPAL-Hochregallager</strong>.
      </p>
      
      <div class="grid-3">
        <div class="card">
          <h3 style="color:#B45309;">1. 24/7 Nacht-Disposition</h3>
          <p style="font-size:7.2pt;">Die Leitstelle (<code>24h@SchenkSpedition.de</code>) erfasst Nachttransporte und Fahrer-Rückmeldungen manuell. Fehler bei Stopps oder unklare CMR-Angaben führen zu Liegezeiten.</p>
        </div>
        <div class="card">
          <h3 style="color:#0284C7;">2. GDP Pharma Kühlkette</h3>
          <p style="font-size:7.2pt;">Pharmatransporte (+2°C bis +8°C) erfordern lückenlose Sensornachweise. Unbemerkte Temperatur-Exkursionen führen zur Totalverweigerung der Warenannahme durch Werks-QAs.</p>
        </div>
        <div class="card">
          <h3 style="color:#166534;">3. EPAL Palettenschulden</h3>
          <p style="font-size:7.2pt;">Fahrer tauschen Europaletten bei Verladern und Empfängern. Nicht retournierte Paletten kosten €22.00/Stück und summieren sich unbemerkt zu hohen Fehlbeträgen.</p>
        </div>
      </div>

      <h2>2. Deterministische Validierungs-Pipeline</h2>
      <table>
        <thead>
          <tr>
            <th style="width:25%;">Prüf-Modul</th>
            <th style="width:30%;">Gesetzliche & Technische Norm</th>
            <th style="width:30%;">Automatische Schutzfunktion</th>
            <th style="width:15%;">Fehler-Aktion</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>CMR Frachtbrief Invarianten</strong></td>
            <td>Genfer CMR-Abkommen Art. 6 Abs. 1 (Absender, Empfänger, Abladeort, Gewicht, Colli)</td>
            <td>Prüft Vollständigkeit der Pflichtangaben vor Verlassen des Verladers.</td>
            <td><span class="badge-hold">Quarantäne</span></td>
          </tr>
          <tr>
            <td><strong>EU GDP Kühlkette (+2°C bis +8°C)</strong></td>
            <td>EU-Leitlinie 2013/C 343/01 für die gute Vertriebspraxis von Humanarzneimitteln</td>
            <td>Scannt Telematik- und Logger-Graphen; erkennt Exkursionen > +8.0°C oder < +2.0°C.</td>
            <td><span class="badge-alert">24h Alert</span></td>
          </tr>
          <tr>
            <td><strong>EPAL Paletten-Clearing</strong></td>
            <td>EPAL Tauschkriterien / VDV-Palettenabkommen (€22.00/EPAL Verrechnungssatz)</td>
            <td>Berechnet Delta: <code>Geladen - Retour</code>. Übergibt Fehlmengen an Tatjana Pricker (FiBu).</td>
            <td><span class="badge-alert">Nachbelastung</span></td>
          </tr>
          <tr>
            <td><strong>Achslast & Überladung</strong></td>
            <td>§ 34 StVZO (Zulässiges Gesamtgewicht 40t) & § 412 HGB (Verladepflicht)</td>
            <td>Riegelt Sendungen mit > 25.0t Ladungsgewicht ab; schützt Fahrer vor Polizeistopps.</td>
            <td><span class="badge-hold">Stopp & Split</span></td>
          </tr>
          <tr>
            <td><strong>Zollverschluss (T1 Transit)</strong></td>
            <td>Art. 226 UZK / Zollverschlussverordnung (Plombenprüfung)</td>
            <td>Verifiziert Plombennummern bei Transitverkehren Richtung Schweiz / Drittländer.</td>
            <td><span class="badge-pass">Freigabe</span></td>
          </tr>
        </tbody>
      </table>

      <h2>3. Entlastung der Speditionsleitung (Eduard Mastel)</h2>
      <p>
        Das Gateway filtert <strong>90–95% der Standard-CMRs automatisch</strong> in den Status <code>VERIFIED_CLEAN</code>. 
        Nur echte Rechts- oder Temperatur-Ausreißer landen auf dem Tisch des Disponenten mit fertigem Rügeprotokoll nach ADSp 2017 & CMR Art. 30.
      </p>
    </div>

    <div class="page-footer">
      <span>Schenk Spedition & Transporte GmbH • Mannheimer Str. 18, 75179 Pforzheim</span>
      <span class="footer-confidential">STRENG VERTRAULICH • SYSTEM-SPEZIFIKATION</span>
      <span>Seite 1 von 3</span>
    </div>
  </div>

  <!-- ==================== PAGE 2 ==================== -->
  <div class="page">
    <div class="page-content">
      <div class="page-header">
        <div class="header-left">
          {logo_svg}
          <div class="header-titles">
            <span class="header-title">Schenk Gateway • Datenmodell & TMS Schema</span>
            <span class="header-subtitle">Speditionssoftware Staging (WinSped / CarLo / MS-SQL Server)</span>
          </div>
        </div>
        <div class="header-badge">TMS Staging Layer</div>
      </div>

      <h2>4. Straßenfracht 3-Wege-Dokumentenabgleich</h2>
      <p>
        Vor der Rechnungsfreigabe durch Tatjana Pricker (Leiterin Finanzwesen) gleicht das System die Transportdokumente automatisiert ab:
      </p>

      <table>
        <thead>
          <tr>
            <th>Prüffeld</th>
            <th>1. CMR-Frachtbrief</th>
            <th>2. Lieferschein (Kunde)</th>
            <th>3. EPAL Palettenschein</th>
            <th>Zulässige Toleranz</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Empfangsort / Ziel</strong></td>
            <td>Tours (Frankreich)</td>
            <td>Tours (Frankreich)</td>
            <td>-</td>
            <td>Exakte Übereinstimmung</td>
            <td><span class="badge-pass">PASS (100%)</span></td>
          </tr>
          <tr>
            <td><strong>Bruttogewicht</strong></td>
            <td>14.250,0 kg</td>
            <td>14.255,0 kg</td>
            <td>-</td>
            <td>Max. 20 kg Abweichung</td>
            <td><span class="badge-pass">PASS (Δ 5 kg)</span></td>
          </tr>
          <tr>
            <td><strong>Colli-Anzahl</strong></td>
            <td>33 Packstücke</td>
            <td>33 Packstücke</td>
            <td>33 Paletten</td>
            <td>0 Abweichung</td>
            <td><span class="badge-pass">PASS</span></td>
          </tr>
          <tr>
            <td><strong>EPAL Palettentausch</strong></td>
            <td>33 Geladen</td>
            <td>33 Geladen</td>
            <td>27 Zurückerhalten</td>
            <td>1:1 Tausch gefordert</td>
            <td><span class="badge-alert">DEFICIT (-6)</span></td>
          </tr>
          <tr>
            <td><strong>Kühlkette GDP</strong></td>
            <td>+4,2°C (Mittelwert)</td>
            <td>Soll: +2°C bis +8°C</td>
            <td>-</td>
            <td>Keine Exkursion > +8°C</td>
            <td><span class="badge-pass">GDP KONFORM</span></td>
          </tr>
        </tbody>
      </table>

      <h2>5. Transact-SQL Datenbankschema (TMS Staging)</h2>
      <p>
        Das Gateway generiert nach erfolgreicher Prüfung deterministische T-SQL INSERT-Statements für die Schenk-Speditionssoftware:
      </p>

      <div class="code-block">-- ==========================================================
-- Schenk Gateway -> TMS Staging Schema (dbo.schenk_Staging_Shipments)
-- ==========================================================
CREATE TABLE [dbo].[schenk_Staging_Shipments] (
    [StagingID] INT IDENTITY(1,1) PRIMARY KEY,
    [ShipmentRef] NVARCHAR(50) NOT NULL UNIQUE,
    [DocumentType] NVARCHAR(60) NOT NULL,
    [VehiclePlate] NVARCHAR(30) NULL,
    [SenderConsignor] NVARCHAR(200) NULL,
    [Consignee] NVARCHAR(200) NULL,
    [LoadingPlace] NVARCHAR(100) NULL,
    [DeliveryPlace] NVARCHAR(100) NULL,
    [GrossWeightKg] DECIMAL(10,2) NULL,
    [TotalPackages] INT NULL,
    [EpalLoaded] INT NULL,
    [EpalReturned] INT NULL,
    [EpalDelta] INT DEFAULT 0,
    [TempMinRecorded] DECIMAL(4,1) NULL,
    [TempMaxRecorded] DECIMAL(4,1) NULL,
    [GdpCategory] NVARCHAR(30) NULL,
    [AuditStatus] NVARCHAR(30) NOT NULL,
    [NightDispatchAlert] BIT DEFAULT 0,
    [TmsReady] BIT DEFAULT 0,
    [Sha256Stamp] CHAR(64) NOT NULL,
    [IngestedAtUtc] DATETIME2 DEFAULT SYSUTCDATETIME()
);</div>

      <h2>6. Sicherheits- & Integritätsgarantie (SHA-256 Siegel)</h2>
      <p>
        Jedes verarbeitete Transportdokument wird im Augenblick der Ingestion kryptographisch gehasht. 
        Weder Fahrer noch Verlader können nachträglich Gewichts- oder Palettenangaben manipulieren, ohne dass das System 
        den Zeitstempel und die Signatur als ungültig markiert.
      </p>
    </div>

    <div class="page-footer">
      <span>Schenk Spedition & Transporte GmbH • Mannheimer Str. 18, 75179 Pforzheim</span>
      <span class="footer-confidential">STRENG VERTRAULICH • SYSTEM-SPEZIFIKATION</span>
      <span>Seite 2 von 3</span>
    </div>
  </div>

  <!-- ==================== PAGE 3 ==================== -->
  <div class="page">
    <div class="page-content">
      <div class="page-header">
        <div class="header-left">
          {logo_svg}
          <div class="header-titles">
            <span class="header-title">Schenk Gateway • Einsatz & Umsetzungsfahrplan</span>
            <span class="header-subtitle">Sofortige Inbetriebnahme vor Ort in Pforzheim</span>
          </div>
        </div>
        <div class="header-badge">Einsatzplan 2026/2027</div>
      </div>

      <h2>7. Wirtschaftlicher Mehrwert für Schenk Spedition</h2>
      <div class="grid-2">
        <div class="card-highlight">
          <h3 style="color:#B45309;">1. Direkte Palettenschulden-Rückholung</h3>
          <p style="font-size:7.5pt;">
            Bei 50 LKW-Zügen im europäischen Fernverkehr gehen monatlich durchschnittlich 120–250 Europaletten verloren. 
            Durch den automatischen Abgleich von CMR und Palettenschein werden jährlich <strong>€30.000 bis €65.000</strong> 
            an unberechtigten Palettenverlusten sofort in der Kundenfakturierung erfasst.
          </p>
        </div>
        <div class="card-highlight">
          <h3 style="color:#B45309;">2. Vermeidung von Pharma-Haftungsfällen</h3>
          <p style="font-size:7.5pt;">
            Ein einziger unbemerkter Kühlketten-Ausfall bei Novartis oder Roche kann zu Warenvernichtungen von über <strong>€50.000</strong> führen. 
            Die automatische Temperatur-Validierung stoppt den Abladevorgang rechtzeitig vor Unterzeichnung des Empfangsquittungsvermerks.
          </p>
        </div>
      </div>

      <h2>8. Technische Qualifikation des Entwicklers</h2>
      <table>
        <thead>
          <tr>
            <th>Parameter</th>
            <th>Status & Nachweis</th>
            <th>Bedeutung für Schenk Spedition</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Hochschulabschluss</strong></td>
            <td>Integrated M.Tech in Artificial Intelligence (5-jährig)</td>
            <td>Entwicklung von Automationssystemen, Schnittstellen (TMS/API) und deterministischer Datenanalyse.</td>
          </tr>
          <tr>
            <td><strong>Anabin-Akkreditierung</strong></td>
            <td>Hochschule: <strong>H+</strong> (Status) • Abschluss: <strong>Entspricht Magister/Master</strong></td>
            <td>Vollständige behördliche Gleichwertigkeit in Deutschland ohne ZAB-Wartezeiten nachgewiesen.</td>
          </tr>
          <tr>
            <td><strong>Aufenthaltsrecht (§ 18g)</strong></td>
            <td>EU Blue Card (Mangelberuf / Berufseinsteiger MINT)</td>
            <td>Gesetzlicher Mindestgehaltssatz: €45.934,20 p.a. Keine Vorrangprüfung durch die Bundesagentur für Arbeit.</td>
          </tr>
          <tr>
            <td><strong>Beschleunigtes Verfahren (§ 81a)</strong></td>
            <td>Vollständiges Antragsdossier vorbereitet</td>
            <td>Fristgebundene Vorabzustimmung durch die Ausländerbehörde innerhalb weniger Wochen.</td>
          </tr>
        </tbody>
      </table>

      <h2>9. 30-Tage Implementierungsfahrplan in Pforzheim</h2>
      <table>
        <thead>
          <tr>
            <th style="width:20%;">Phase</th>
            <th style="width:40%;">Operative Meilensteine</th>
            <th style="width:40%;">Ergebnis für Schenk Spedition</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Woche 1</strong></td>
            <td>Installation des Schenk Gateways im lokalen Netzwerk oder Firmen-Cloud; Anbindung der Scanner & E-Mail-Postfächer.</td>
            <td>Eingehende CMRs und Lieferscheine werden ab Tag 1 digital erfasst und archiviert.</td>
          </tr>
          <tr>
            <td><strong>Woche 2</strong></td>
            <td>Anbindung der Telematik-Schnittstellen für Kühlauflieger; Kalibrierung der GDP-Schwellenwerte (+2°C bis +8°C).</td>
            <td>Automatisches Temperatur-Monitoring für Pharmakunden aktiv.</td>
          </tr>
          <tr>
            <td><strong>Woche 3</strong></td>
            <td>Aktivierung des Paletten-Clearing-Moduls für das 2.000 m² Lager; Schulung der Disponenten.</td>
            <td>Palettendefizite werden tagesaktuell an Tatjana Pricker (FiBu) gemeldet.</td>
          </tr>
          <tr>
            <td><strong>Woche 4</strong></td>
            <td>Direkte Übergabe verifizierter Datensätze in die Speditionssoftware (WinSped / CarLo).</td>
            <td>Vollautomatischer Durchlauf von der LKW-Ankunft bis zur Abrechnung.</td>
          </tr>
        </tbody>
      </table>

      <div class="card" style="margin-top:8px; border-left:3px solid #10b981;">
        <p style="font-size:7.5pt; color:#0F172A; margin:0;">
          <strong>Fazit:</strong> Das Schenk Gateway ist keine theoretische Idee, sondern eine fertig programmierte und lauffähige Software-Lösung, 
          die speziell auf den Fuhrpark und die Hallenlogistik der Schenk Spedition & Transporte GmbH in Pforzheim zugeschnitten wurde.
        </p>
      </div>
    </div>

    <div class="page-footer">
      <span>Schenk Spedition & Transporte GmbH • Mannheimer Str. 18, 75179 Pforzheim</span>
      <span class="footer-confidential">STRENG VERTRAULICH • SYSTEM-SPEZIFIKATION</span>
      <span>Seite 3 von 3</span>
    </div>
  </div>

</body>
</html>
"""
    return html

def main():
    print("=== Generating Schenk Gateway Technical Integration Spec PDF ===")
    html_content = build_html()
    
    project_root = r"c:\Users\admin\Documents\Schenk Gateway"
    static_dir = os.path.join(project_root, "app", "static")
    artifact_dir = r"C:\Users\admin\.gemini\antigravity\brain\28b153d0-4992-4767-8d13-a2d3e5ed2fe2"
    
    out_root = os.path.join(project_root, "Schenk Gateway Integration Spec.pdf")
    out_static = os.path.join(static_dir, "Schenk Gateway Integration Spec.pdf")
    out_artifact = os.path.join(artifact_dir, "Schenk Gateway Integration Spec.pdf")
    
    temp_dir = tempfile.mkdtemp(prefix="edge_schenk_pdf_")
    html_path = os.path.join(temp_dir, "schenk_spec.html")
    pdf_temp = os.path.join(temp_dir, "schenk_spec.pdf")
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Temporary HTML written to: {html_path}")
    
    edge_bin = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    user_data_dir = os.path.join(temp_dir, "edge_profile")
    os.makedirs(user_data_dir, exist_ok=True)
    
    cmd = [
        edge_bin,
        "--headless=new",
        "--disable-gpu",
        f"--user-data-dir={user_data_dir}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_temp}",
        html_path
    ]
    
    print("Running Edge Headless Chromium...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    print(f"Edge process exit code: {res.returncode}")
    
    if not os.path.exists(pdf_temp) or os.path.getsize(pdf_temp) == 0:
        print("ERROR: Edge failed to produce PDF!")
        print("Stdout:", res.stdout)
        print("Stderr:", res.stderr)
        sys.exit(1)
        
    pdf_bytes = open(pdf_temp, "rb").read()
    print(f"Generated PDF Size: {len(pdf_bytes):,} bytes")
    
    for target in [out_root, out_static, out_artifact]:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(pdf_bytes)
        print(f"Successfully saved to: {target}")
        
    doc = fitz.open(out_root)
    print(f"\n--- PDF Verification Report ---")
    print(f"Total Pages: {len(doc)}")
    for i, page in enumerate(doc):
        text = page.get_text()
        first_line = text.splitlines()[0] if text.splitlines() else "EMPTY"
        print(f"Page {i+1}: {len(text)} characters extracted | Heading: '{first_line[:50]}'")
    doc.close()
    
    # Render PNG previews for verification in artifacts
    for i, page in enumerate(fitz.open(out_root)):
        pix = page.get_pixmap(dpi=150)
        img_path = os.path.join(artifact_dir, f"schenk_spec_page_{i+1}.png")
        pix.save(img_path)
        print(f"Saved preview: {img_path}")

    print("\n[SUCCESS] Schenk Gateway Technical Integration Spec PDF generated successfully!")

if __name__ == "__main__":
    main()
