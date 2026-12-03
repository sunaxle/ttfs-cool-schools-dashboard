/**
 * Dual-Screen ArcGIS Pro & ArcGIS Online Bootcamp Controller
 * (arcgis_bootcamp_donna_mercedes.js)
 *
 * Persists step-by-step lesson checkboxes locally (100% Zero-PII localStorage),
 * switches UI instructions between ArcGIS Pro Desktop and ArcGIS Online Web,
 * and handles 1-click Arcade / SQL / ArcPy snippet copying.
 */

(function () {
  'use strict';

  var STORAGE_KEY = 'ttfs_arcgis_bootcamp_progress_v1';

  function loadProgress() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function saveProgress(obj) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
    } catch (e) {}
  }

  function initBootcamp() {
    var saved = loadProgress();
    var checkboxes = document.querySelectorAll('input[type="checkbox"][data-step]');
    var doneEl = document.getElementById('agDoneCount');
    var totalEl = document.getElementById('agTotalCount');
    var fillEl = document.getElementById('agProgressFill');
    var pctEl = document.getElementById('agProgressPct');

    function refreshProgressUi() {
      var visibleBoxes = [];
      for (var i = 0; i < checkboxes.length; i++) {
        var cb = checkboxes[i];
        var key = cb.getAttribute('data-step');
        cb.checked = Boolean(saved[key]);
        var row = cb.closest('.ag-step-row');
        if (row) {
          row.classList.toggle('done', cb.checked);
          if (row.offsetParent !== null) {
            visibleBoxes.push(cb);
          }
        }
      }
      var tot = visibleBoxes.length || checkboxes.length;
      var dn = visibleBoxes.filter(function (c) { return c.checked; }).length;
      var pct = Math.round((dn / Math.max(tot, 1)) * 100);
      if (doneEl) doneEl.textContent = String(dn);
      if (totalEl) totalEl.textContent = String(tot);
      if (fillEl) fillEl.style.width = pct + '%';
      if (pctEl) pctEl.textContent = pct + '% Complete';
    }

    for (var j = 0; j < checkboxes.length; j++) {
      checkboxes[j].addEventListener('change', function () {
        var key = this.getAttribute('data-step');
        saved[key] = Boolean(this.checked);
        saveProgress(saved);
        refreshProgressUi();
      });
    }

    var resetBtn = document.getElementById('agResetProgressBtn');
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        saved = {};
        saveProgress(saved);
        refreshProgressUi();
      });
    }

    // Mode switcher: ArcGIS Pro Desktop vs ArcGIS Online Web
    var modeBtns = document.querySelectorAll('.ag-pill[data-agmode]');
    for (var m = 0; m < modeBtns.length; m++) {
      modeBtns[m].addEventListener('click', function () {
        var mode = this.getAttribute('data-agmode') || 'pro';
        for (var k = 0; k < modeBtns.length; k++) modeBtns[k].classList.remove('active');
        this.classList.add('active');
        document.body.classList.toggle('mode-pro', mode === 'pro');
        document.body.classList.toggle('mode-online', mode === 'online');
        refreshProgressUi();
      });
    }

    // Copy snippet buttons
    var copyBtns = document.querySelectorAll('.ag-copy-btn[data-copy]');
    for (var c = 0; c < copyBtns.length; c++) {
      copyBtns[c].addEventListener('click', function () {
        var btn = this;
        var targetId = btn.getAttribute('data-copy');
        var codeEl = document.getElementById(targetId);
        if (!codeEl || !navigator.clipboard) return;
        navigator.clipboard.writeText(codeEl.textContent || '').then(function () {
          var prev = btn.textContent;
          btn.textContent = '✓ Copied!';
          window.setTimeout(function () { btn.textContent = prev; }, 1600);
        });
      });
    }

    var printBtn = document.getElementById('agPrintBtn');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    refreshProgressUi();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initBootcamp);
  } else {
    initBootcamp();
  }
})();
