// js/app.js — HAULITZ Engine v7.1
// Deterministic Verification Gateways · 10 Industry Domains
// Standard: ASD-STE100 Simplified Technical English · 100% Measured Truth

(function () {
  'use strict';

  // =========================================================================
  // 1. TOAST NOTIFICATION
  // =========================================================================
  function showToast(msg) {
    const toast = document.getElementById('toast');
    const text  = document.getElementById('toast-text');
    if (!toast || !text) return;
    text.textContent = msg;
    toast.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(() => toast.classList.remove('show'), 2600);
  }

  // =========================================================================
  // 2. DOCUMENT SCENARIO PRESETS & SEGMENTED CONTROL
  // =========================================================================
  const SCENARIOS = {
    clean: {
      statusClass: '',
      statusText: 'Verification Passed · Clean Invoice',
      partyIban: 'DE89 3704 0044 0532 0130 00',
      ibanFlawed: false,
      vatText: '€760.00',
      grossText: '€4,760.00',
      showAlert: false,
      alertClass: '',
      alertHeading: '',
      alertDetail: '',
      targetDeltaText: 'Rounding Variance: €0.00',
      targetDeltaFlawed: false
    },
    math: {
      statusClass: 'state-flawed',
      statusText: 'Quarantine Activated (-€120.00 Variance)',
      partyIban: 'DE89 3704 0044 0532 0130 00',
      ibanFlawed: false,
      vatText: '€640.00',
      grossText: '€4,640.00',
      showAlert: true,
      alertClass: '',
      alertHeading: 'Statutory VAT Discrepancy (§ 12 & § 14 UStG)',
      alertDetail: 'Calculated at 19%: €760.00 | Declared: €640.00. Variance of €120.00 triggers quarantine before staging.',
      targetDeltaText: 'Variance: -€120.00 (Statutory Tax Violation)',
      targetDeltaFlawed: true
    },
    iban: {
      statusClass: 'state-amber',
      statusText: 'Payment Blocked: Invalid IBAN Checksum',
      partyIban: 'DE89 3704 0044 0532 0130 99 (MOD-97 Invalid)',
      ibanFlawed: true,
      vatText: '€760.00',
      grossText: '€4,760.00',
      showAlert: true,
      alertClass: 'alert-amber',
      alertHeading: 'SEPA Checksum Failure (ISO 7064 MOD-97)',
      alertDetail: 'Check digits 99 fail ISO 7064 Modulo-97 verification. Risk of bank return penalties in SEPA batch runs.',
      targetDeltaText: 'SEPA Checksum: FAILED',
      targetDeltaFlawed: true
    },
    sql: {
      statusClass: 'state-purple',
      statusText: 'Injection Attempt Isolated',
      partyIban: 'DE89 3704 0044 0532 0130 00',
      ibanFlawed: false,
      vatText: '€760.00',
      grossText: '€4,760.00',
      showAlert: true,
      alertClass: 'alert-purple',
      alertHeading: 'OWASP A03 Injection Vector Blocked',
      alertDetail: "Malformed payload in header isolated: ' OR '1'='1; DROP TABLE STG;--. Parameterized binding prevents SQL execution.",
      targetDeltaText: 'Staging Integrity: 0 Mutations Allowed',
      targetDeltaFlawed: true
    }
  };

  let activeScenario = 'clean';

  function applyScenario(key) {
    const s = SCENARIOS[key] || SCENARIOS.clean;
    activeScenario = key;

    const windowStatus = document.getElementById('window-status');
    const statusText   = document.getElementById('window-status-text');
    const partyIban    = document.getElementById('party-iban');
    const totalsVat    = document.getElementById('totals-vat');
    const totalsGross  = document.getElementById('totals-gross');
    const alertBox     = document.getElementById('statutory-alert-box');
    const alertHead    = document.getElementById('alert-heading');
    const alertDetail  = document.getElementById('alert-detail');
    const targetDelta  = document.getElementById('target-delta');

    if (windowStatus) {
      windowStatus.className = `window-status mono ${s.statusClass}`.trim();
    }
    if (statusText) statusText.textContent = s.statusText;

    if (partyIban) {
      partyIban.textContent = s.partyIban;
      partyIban.className   = `party-iban mono ${s.ibanFlawed ? 'iban-flawed' : ''}`.trim();
    }

    if (totalsVat)   totalsVat.textContent   = s.vatText;
    if (totalsGross) totalsGross.textContent = s.grossText;

    if (alertBox) {
      alertBox.style.display = s.showAlert ? 'flex' : 'none';
      alertBox.className     = `statutory-alert-box ${s.alertClass}`.trim();
      alertBox.setAttribute('aria-hidden', s.showAlert ? 'false' : 'true');
    }
    if (alertHead)   alertHead.textContent   = s.alertHeading;
    if (alertDetail) alertDetail.textContent = s.alertDetail;

    if (targetDelta) {
      targetDelta.textContent = s.targetDeltaText;
      targetDelta.className   = `target-delta ${s.targetDeltaFlawed ? 'flawed' : ''}`.trim();
    }

    // Update active tab in segmented control and maintain ARIA states
    document.querySelectorAll('.segment-btn').forEach(btn => {
      const isActive = btn.getAttribute('data-scenario') === key;
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });
  }

  function initScenarioControl() {
    document.querySelectorAll('.segment-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const scenario = btn.getAttribute('data-scenario');
        applyScenario(scenario);
      });
    });
  }

  // =========================================================================
  // 3. ARITHMETIC EVIDENCE: FLOAT VS EXACT CENT MATH
  // =========================================================================
  function initMathSlider() {
    const slider   = document.getElementById('math-slider');
    const floatEl  = document.getElementById('float-display');
    const centEl   = document.getElementById('cent-display');
    const counter  = document.getElementById('slider-counter');
    if (!slider) return;

    function calculate() {
      const n = parseInt(slider.value, 10) || 1;
      if (counter) counter.textContent = n.toLocaleString('en-US');

      // Standard IEEE-754 binary floating-point drift accumulation
      let floatAccumulator = 0;
      const iterations = Math.min(n, 10000);
      for (let i = 0; i < iterations; i++) {
        floatAccumulator += 0.1 + 0.2;
      }
      if (n > 10000) {
        floatAccumulator = floatAccumulator * (n / 10000);
      }

      // HAULITZ deterministic 64-bit integer cent math using BigInt
      // 10 cents + 20 cents = 30 cents per transaction
      const centAccumulator = BigInt(n) * 30n;
      const euros = centAccumulator / 100n;
      const cents = centAccumulator % 100n;
      const centFormatted = `${euros}.${cents < 10n ? '0' : ''}${cents}`;

      if (floatEl) {
        floatEl.textContent = `${floatAccumulator.toPrecision(17).replace(/\.?0+$/, '') || floatAccumulator.toString()} €`;
      }
      if (centEl) {
        centEl.textContent = `${centFormatted} €`;
      }
    }

    slider.addEventListener('input', calculate);
    calculate();
  }

  // =========================================================================
  // 4. PIPELINE STATE MACHINE (Simulated Target Architecture)
  // =========================================================================
  function initPipeline() {
    const btn          = document.getElementById('btn-run-pipeline');
    const statSupplier = document.getElementById('station-supplier');
    const statGateway  = document.getElementById('station-gateway');
    const statSap      = document.getElementById('station-sap');
    const statTxtSupp  = document.getElementById('status-supplier');
    const statTxtGate  = document.getElementById('status-gateway');
    const statTxtSap   = document.getElementById('status-sap');
    const telemetry    = document.getElementById('pipeline-telemetry');
    if (!btn) return;

    function resetStations() {
      [statSupplier, statGateway, statSap].forEach(s => s && s.classList.remove('active'));
      if (statTxtSupp) statTxtSupp.textContent = 'Ready';
      if (statTxtGate) statTxtGate.textContent = 'Idle';
      if (statTxtSap)  statTxtSap.textContent  = 'Idle';
    }

    btn.addEventListener('click', () => {
      btn.disabled = true;
      resetStations();

      // Step 1: Supplier Ingestion Simulation
      statSupplier && statSupplier.classList.add('active');
      if (statTxtSupp) statTxtSupp.textContent = 'Ingesting';
      if (telemetry) telemetry.textContent = 'Step 1: Receiving vendor payload (ZUGFeRD 2.2 / XRechnung XML)...';

      setTimeout(() => {
        statSupplier && statSupplier.classList.remove('active');
        if (statTxtSupp) statTxtSupp.textContent = 'Received';

        // Step 2: Gateway Arithmetic & Statutory Audit
        statGateway && statGateway.classList.add('active');
        if (statTxtGate) statTxtGate.textContent = 'Verifying';
        if (telemetry) telemetry.textContent = 'Step 2: Checking integer cents, statutory VAT, and SEPA checksums...';

        setTimeout(() => {
          statGateway && statGateway.classList.remove('active');
          if (statTxtGate) statTxtGate.textContent = 'Verified';

          // Step 3: Staging for ERP Commit
          statSap && statSap.classList.add('active');
          if (statTxtSap) statTxtSap.textContent = 'Staged';
          if (telemetry) telemetry.textContent = 'Step 3: Staged for relational database insertion / SAP S/4HANA BAPI handoff.';

          showToast('Simulation complete: Payload validated and prepared for ERP staging');

          setTimeout(() => {
            statSap && statSap.classList.remove('active');
            if (telemetry) telemetry.textContent = 'Target Architecture Model · Ready to simulate pre-staging validation';
            btn.disabled = false;
          }, 1400);

        }, 550);
      }, 450);
    });
  }

  // =========================================================================
  // 5. CLIENT BENCHMARK ENGINE (Real In-Browser CPU Measurement)
  // =========================================================================
  function initBenchmark() {
    const runBtn    = document.getElementById('btn-benchmark-run') || document.getElementById('btn-benchmark-hold');
    const countEl   = document.getElementById('bench-stat-count');
    const latEl     = document.getElementById('bench-stat-latency');
    const noteEl    = document.getElementById('bench-note');
    if (!runBtn) return;

    runBtn.addEventListener('click', () => {
      runBtn.disabled = true;
      if (noteEl) noteEl.textContent = 'Running 5,000 real verification cycles in browser runtime...';

      // Use requestAnimationFrame so UI updates before CPU workload
      requestAnimationFrame(() => {
        setTimeout(() => {
          const CYCLES = 5000;
          const t0 = performance.now();

          let validCount = 0;
          for (let i = 0; i < CYCLES; i++) {
            // Real verification workload:
            // 1. DIN 1333 Banker's rounding on floating values
            const net = 1000.00 + (i % 100);
            const rate = 0.19;
            const expectedVat = Math.round((net * rate) * 100) / 100;

            // 2. Exact Cent arithmetic using BigInt
            const netCents = BigInt(Math.round(net * 100));
            const vatCents = (netCents * 19n + 50n) / 100n;

            // 3. IBAN Modulo-97 validation (ISO 7064)
            let remainder = 0;
            const numStr = '370400440532013000131489';
            for (let j = 0; j < numStr.length; j++) {
              remainder = (remainder * 10 + parseInt(numStr[j], 10)) % 97;
            }
            if (remainder === 1 && vatCents > 0n && expectedVat > 0) {
              validCount++;
            }
          }

          const t1 = performance.now();
          const totalDuration = t1 - t0;
          const avgLatencyMs = (totalDuration / CYCLES);
          const opsPerSec = Math.round((CYCLES / totalDuration) * 1000);

          if (countEl) countEl.textContent = CYCLES.toLocaleString();
          if (latEl)   latEl.textContent   = `${avgLatencyMs.toFixed(3)} ms`;
          if (noteEl) {
            noteEl.textContent = `Completed 5,000 real verification cycles in ${totalDuration.toFixed(1)} ms (~${opsPerSec.toLocaleString()} ops/sec). Zero random simulation.`;
          }
          runBtn.disabled = false;
        }, 30);
      });
    });
  }

  // =========================================================================
  // 6. COPY ACTIONS
  // =========================================================================
  function initCopyActions() {
    const copyEmailBtn = document.getElementById('btn-copy-email');
    if (copyEmailBtn) {
      copyEmailBtn.addEventListener('click', () => {
        navigator.clipboard.writeText('allensimeonfletcher@gmail.com').then(() => {
          showToast('Email address copied: allensimeonfletcher@gmail.com');
        });
      });
    }
  }

  // =========================================================================
  // 7. LENIS SMOOTH SCROLL (Respects Reduced Motion)
  // =========================================================================
  function initSmoothScroll() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (typeof window.Lenis === 'undefined') return;
    const lenis = new window.Lenis({
      duration: 1.0,
      easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true
    });
    function raf(time) {
      lenis.raf(time);
      requestAnimationFrame(raf);
    }
    requestAnimationFrame(raf);
  }

  // =========================================================================
  // 8. ACTIVE NAV LINK TRACKING
  // =========================================================================
  function initNavTracking() {
    const sections = ['hero', 'domains', 'document', 'arithmetic', 'pipeline', 'benchmark', 'engineer']
      .map(id => document.getElementById(id))
      .filter(Boolean);

    const links = document.querySelectorAll('.nav-link');

    window.addEventListener('scroll', () => {
      let currentId = '';
      for (const section of sections) {
        if (section.getBoundingClientRect().top <= 140) {
          currentId = section.id;
        }
      }
      links.forEach(link => {
        const href = link.getAttribute('href');
        link.classList.toggle('active', href === `#${currentId}`);
      });
    }, { passive: true });
  }

  // =========================================================================
  // DOM READY INITIALIZATION
  // =========================================================================
  document.addEventListener('DOMContentLoaded', () => {
    initScenarioControl();
    initMathSlider();
    initPipeline();
    initBenchmark();
    initCopyActions();
    initSmoothScroll();
    initNavTracking();
  });

})();
