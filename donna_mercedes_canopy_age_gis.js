/**
 * Donna & Mercedes Neighborhood Age × Tree Canopy & Ordinance GIS Controller
 * Standalone Research & Civic GIS Application (donna_mercedes_canopy_age_gis.js)
 *
 * Strict ES6 IIFE • Zero Student/Resident PII • Offline/Online Ready
 */

(function () {
  'use strict';

  var DATA = window.DONNA_MERCEDES_CANOPY_AGE || null;

  var TYPOLOGY_COLORS = {
    T1: '#15803D', // Mature Canopy Haven (30+ yr, >=14% canopy)
    T2: '#F59E0B', // Expected Young Sapling Lag (<12 yr, <8% canopy)
    T3: '#DC2626', // Chronic Canopy Gap / Ordinance-Missed (>=20 yr, <8% canopy)
    T4: '#0284C7', // Early Greening Outlier (<20 yr, >=12% canopy)
    T5: '#64748B'  // Moderate Transitional
  };

  function getAgeColor(ageYrs) {
    var a = Number(ageYrs) || 0;
    if (a >= 35) return '#581C87'; // Legacy Core (Pre-1991, 35+ yrs)
    if (a >= 25) return '#1D4ED8'; // Mature 25-35 yr (1991-2001)
    if (a >= 12) return '#0D9488'; // Mid-Age 12-25 yr (2001-2014)
    return '#F97316';              // New Subdivision (<12 yr, 2014-2026)
  }

  function getCanopyColor(pct) {
    var c = Number(pct) || 0;
    if (c >= 20) return '#14532D';
    if (c >= 14) return '#16A34A';
    if (c >= 9) return '#65A30D';
    if (c >= 5) return '#FBBF24';
    return '#DC2626';
  }

  function getImpGrowthColor(props) {
    var delta = (Number(props.imperviousPct) || 0) - (Number(props.imp2001Pct !== undefined ? props.imp2001Pct : props.impervious2001Pct) || 0);
    if (delta >= 20) return '#B91C1C';
    if (delta >= 10) return '#EA580C';
    if (delta >= 4) return '#F59E0B';
    return '#475569';
  }

  function describeOrdinanceRegime(props) {
    var jur = String(props.jurisdiction || '');
    var city = String(props.cityStudyArea || '');
    if (!props.inCityLimits || jur.indexOf('Unincorporated') !== -1) {
      return 'Unincorporated Hidalgo Co. / ETJ (0 Lot Trees; Ch. 232 MSR Only)';
    }
    if (city === 'Mercedes') {
      return 'Mercedes City Limits — Ord. No. 99-24 (District A Single-Family Exempt)';
    }
    return 'Donna City Limits — R-1 Zoning (0 Single-Family Lot Trees Mandated)';
  }

  function initApp() {
    if (!DATA) return;

    var activeLayerMode = 'typology'; // typology | age | canopy | imp_growth
    var activeScale = 'grid';         // grid (300m, n=621) | bg (Block Groups, n=64)
    var activeBasemap = 'hybrid';
    var searchTerm = '';

    var mapEl = document.getElementById('dmLeafletMap');
    if (!mapEl || typeof window.L === 'undefined') return;

    var L = window.L;
    var map = L.map('dmLeafletMap', {
      center: [26.168, -97.992],
      zoom: 12,
      zoomControl: true
    });

    var esriImagery = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 19, attribution: 'Esri, USDA NAIP, USGS' }
    );
    var esriLabels = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 19 }
    );
    var esriLight = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 18, attribution: 'Esri, HERE, Census' }
    );

    esriImagery.addTo(map);
    esriLabels.addTo(map);

    var thematicLayerGroup = L.layerGroup().addTo(map);
    var cityBoundsGroup = L.layerGroup().addTo(map);
    var coloniaBoundsGroup = L.layerGroup().addTo(map);
    var schoolsGroup = L.layerGroup().addTo(map);

    function renderReferenceOverlays() {
      cityBoundsGroup.clearLayers();
      coloniaBoundsGroup.clearLayers();
      schoolsGroup.clearLayers();

      if (DATA.cityBoundaries) {
        L.geoJSON(DATA.cityBoundaries, {
          style: function (feat) {
            var nm = (feat.properties && feat.properties.NAME) || '';
            var isFocal = nm === 'Donna' || nm === 'Mercedes';
            return {
              color: nm === 'Mercedes' ? '#38BDF8' : nm === 'Donna' ? '#FBBF24' : '#94A3B8',
              weight: isFocal ? 2.6 : 1.3,
              dashArray: isFocal ? null : '4 4',
              fillOpacity: 0
            };
          },
          interactive: false
        }).addTo(cityBoundsGroup);
      }

      if (DATA.coloniaBoundaries) {
        L.geoJSON(DATA.coloniaBoundaries, {
          style: function () {
            return {
              color: '#F43F5E',
              weight: 1.8,
              dashArray: '5 4',
              fillColor: '#F43F5E',
              fillOpacity: 0.04
            };
          },
          onEachFeature: function (feat, layer) {
            var nm = (feat.properties && (feat.properties.BASENAME || feat.properties.NAME)) || 'Colonia CDP';
            layer.bindTooltip('Colonia CDP: ' + nm, { sticky: true });
          }
        }).addTo(coloniaBoundsGroup);
      }

      var campuses = DATA.campuses || (DATA.summary && DATA.summary.coolSchoolsCampuses) || [];
      campuses.forEach(function (c) {
        var marker = L.circleMarker([c.lat, c.lon], {
          radius: 7,
          fillColor: c.district === 'Mercedes ISD' ? '#0EA5E9' : '#F97316',
          color: '#FFFFFF',
          weight: 2.2,
          fillOpacity: 0.95
        });
        var popupHtml = [
          '<div style="font-size:12.5px; line-height:1.45; min-width:210px;">',
          '  <strong style="color:#0C2340; font-size:13.5px;">🏫 ' + c.campus + '</strong><br/>',
          '  <span style="color:#475569; font-weight:700;">' + c.district + ' (' + c.code + ')</span><hr style="margin:6px 0; border:none; border-top:1px solid #E2E8F0;"/>',
          '  <strong>Campus Baseline Canopy:</strong> ' + c.baselineCanopyPct + '%<br/>',
          '  <strong>Surrounding 300m Grid (' + c.surroundingCellId + '):</strong> ' + c.surroundingCanopyPct + '% canopy<br/>',
          '  <strong>Surrounding Neighborhood Built:</strong> ~' + Math.round(c.surroundingYearBuilt) + ' (' + c.surroundingAgeYears + ' yrs old)<br/>',
          '  <strong>Grid Typology:</strong> ' + c.surroundingTypology,
          '</div>'
        ].join('');
        marker.bindPopup(popupHtml);
        marker.bindTooltip('🏫 ' + c.campus + ' (' + c.baselineCanopyPct + '% campus canopy)', { direction: 'top' });
        marker.addTo(schoolsGroup);
      });
    }

    function updateInspector(props, isBg) {
      var titleEl = document.getElementById('dmInspTitle');
      var subEl = document.getElementById('dmInspSub');
      var ageEl = document.getElementById('dmInspAge');
      var canEl = document.getElementById('dmInspCanopy');
      var impEl = document.getElementById('dmInspImp');
      var typEl = document.getElementById('dmInspTypology');

      if (!props) return;
      var idLabel = isBg ? ('Block Group ' + props.GEOID) : ('Grid ' + props.cellId);
      var nhood = props.neighborhoodLabel || props.cityStudyArea;
      if (titleEl) {
        titleEl.textContent = idLabel + ' — ' + nhood + ' (' + props.cityStudyArea + ')';
      }
      if (subEl) {
        subEl.textContent = describeOrdinanceRegime(props);
      }
      if (ageEl) {
        ageEl.textContent = '~' + Math.round(props.effectiveYearBuilt) + ' (' + Number(props.buildingAgeYears).toFixed(1) + 'y)';
      }
      if (canEl) {
        canEl.textContent = Number(props.canopyPct).toFixed(1) + '%';
      }
      if (impEl) {
        impEl.textContent = Number(props.imperviousPct).toFixed(1) + '%';
      }
      if (typEl) {
        typEl.textContent = props.typologyCode + ' • ' + String(props.bivariateTypology || '').replace(/^Type \d:\s*/, '');
      }
    }

    function renderLegend() {
      var legBox = document.getElementById('dmMapLegend');
      if (!legBox) return;

      var html = '';
      if (activeLayerMode === 'typology') {
        html = [
          '<h4>🔍 Bivariate Age × Canopy Typology</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#15803D;"></span>T1: Mature Haven (≥30y &amp; ≥14% canopy)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#DC2626;"></span>T3: Chronic Gap (≥20y &amp; &lt;8% canopy)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F59E0B;"></span>T2: Young Sapling Lag (&lt;12y &amp; &lt;8%)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#0284C7;"></span>T4: Early Greening (&lt;20y &amp; ≥12%)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#64748B;"></span>T5: Moderate Transitional</div>'
        ].join('');
      } else if (activeLayerMode === 'age') {
        html = [
          '<h4>🏗️ Neighborhood Development Era</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#581C87;"></span>Legacy Core (Pre-1991 • 35+ yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#1D4ED8;"></span>Mature Cohort (1991–2001 • 25–35 yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#0D9488;"></span>In-Between Era (2001–2014 • 12–25 yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F97316;"></span>New Subdivisions (2014–2026 • &lt;12 yrs)</div>'
        ].join('');
      } else if (activeLayerMode === 'canopy') {
        html = [
          '<h4>🌳 Woody Tree Canopy Cover (NAIP NIR)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#14532D;"></span>20%+ Lush Mature Canopy</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#16A34A;"></span>14% – 20% Healthy Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#65A30D;"></span>9% – 14% Moderate Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#FBBF24;"></span>5% – 9% Sparse Canopy</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#DC2626;"></span>&lt;5% Severe Shade Deficit</div>'
        ].join('');
      } else {
        html = [
          '<h4>🧱 20-Yr Impervious Surge (2001→2021)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#B91C1C;"></span>+20%+ Rapid New Pavement/Roofs</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#EA580C;"></span>+10% to +20% Subdivision Buildout</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F59E0B;"></span>+4% to +10% Infill Growth</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#475569;"></span>&lt;4% Pre-2001 Established Fabric</div>'
        ].join('');
      }

      legBox.innerHTML = html;
    }

    function pickFillColor(props) {
      if (activeLayerMode === 'typology') {
        return TYPOLOGY_COLORS[props.typologyCode] || '#64748B';
      }
      if (activeLayerMode === 'age') {
        return getAgeColor(props.buildingAgeYears);
      }
      if (activeLayerMode === 'canopy') {
        return getCanopyColor(props.canopyPct);
      }
      return getImpGrowthColor(props);
    }

    function renderThematicLayer() {
      thematicLayerGroup.clearLayers();
      var isBg = activeScale === 'bg';
      var geo = isBg ? DATA.blockGroups : DATA.gridCells;
      if (!geo || !geo.features) return;

      var filteredFeatures = geo.features.filter(function (f) {
        if (!searchTerm) return true;
        var p = f.properties || {};
        var hay = (
          (p.cellId || '') + ' ' +
          (p.GEOID || '') + ' ' +
          (p.neighborhoodLabel || '') + ' ' +
          (p.cityStudyArea || '') + ' ' +
          (p.coloniaCdp || '') + ' ' +
          (p.bivariateTypology || '')
        ).toLowerCase();
        return hay.indexOf(searchTerm) !== -1;
      });

      L.geoJSON(
        { type: 'FeatureCollection', features: filteredFeatures },
        {
          style: function (feat) {
            var p = feat.properties || {};
            var fill = pickFillColor(p);
            return {
              fillColor: fill,
              fillOpacity: activeBasemap === 'hybrid' ? 0.62 : 0.72,
              color: isBg ? '#0F172A' : 'rgba(15, 23, 42, 0.35)',
              weight: isBg ? 1.4 : 0.6
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties || {};
            layer.on('mouseover', function () {
              layer.setStyle({ weight: 2.2, color: '#FFFFFF', fillOpacity: 0.85 });
              updateInspector(p, isBg);
            });
            layer.on('mouseout', function () {
              layer.setStyle({
                weight: isBg ? 1.4 : 0.6,
                color: isBg ? '#0F172A' : 'rgba(15, 23, 42, 0.35)',
                fillOpacity: activeBasemap === 'hybrid' ? 0.62 : 0.72
              });
            });
            layer.on('click', function () {
              updateInspector(p, isBg);
            });

            var idStr = isBg ? ('Block Group ' + p.GEOID) : ('300m Grid ' + p.cellId);
            var ordStr = describeOrdinanceRegime(p);
            var pop = [
              '<div style="font-size:12.5px; line-height:1.45; min-width:235px;">',
              '  <strong style="color:#0C2340; font-size:13.5px;">' + idStr + '</strong><br/>',
              '  <span style="font-weight:700; color:#1B4D3E;">' + (p.neighborhoodLabel || p.cityStudyArea) + '</span>',
              '  <hr style="margin:6px 0; border:none; border-top:1px solid #CBD5E1;"/>',
              '  <strong>Estimated Built Year:</strong> ~' + Math.round(p.effectiveYearBuilt) + ' (' + Number(p.buildingAgeYears).toFixed(1) + ' yrs old)<br/>',
              '  <strong>Age Cohort:</strong> ' + p.ageCohort + '<br/>',
              '  <strong>Woody Tree Canopy (NAIP NIR):</strong> <strong>' + Number(p.canopyPct).toFixed(2) + '%</strong><br/>',
              '  <strong>30m Federal NLCD TCC:</strong> ' + Number(p.nlcdTcc2021Pct || 0).toFixed(1) + '%<br/>',
              '  <strong>Impervious Surface (2021):</strong> ' + Number(p.imperviousPct).toFixed(1) + '%<br/>',
              '  <strong>Typology:</strong> ' + p.bivariateTypology + '<br/>',
              '  <strong>Ordinance Regime:</strong> <span style="color:#9A3412;">' + ordStr + '</span>',
              '</div>'
            ].join('');
            layer.bindPopup(pop);
          }
        }
      ).addTo(thematicLayerGroup);

      renderLegend();
    }

    function populateHotspotsTable() {
      var tbody = document.getElementById('dmHotspotsTbody');
      if (!tbody || !DATA.summary || !DATA.summary.neighborhoodHotspotsLowestToHighestCanopy) return;

      var rows = DATA.summary.neighborhoodHotspotsLowestToHighestCanopy;
      tbody.innerHTML = '';

      rows.forEach(function (r) {
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        tr.title = 'Click to filter/highlight ' + r.neighborhood + ' on the GIS map';

        var badgeCls = 'dm-badge';
        if (r.dominantTypology.indexOf('Type 1') === 0) badgeCls += ' haven';
        else if (r.dominantTypology.indexOf('Type 3') === 0) badgeCls += ' gap';
        else if (r.dominantTypology.indexOf('Type 2') === 0) badgeCls += ' lag';
        else badgeCls += ' early';

        var shortTyp = r.dominantTypology
          .replace('Type 1: ', '')
          .replace('Type 2: ', '')
          .replace('Type 3: ', '')
          .replace('Type 5: ', '')
          .replace(' / Ordinance-Missed Neighborhood', '');

        tr.innerHTML = [
          '<td><strong>' + r.neighborhood + '</strong><br/><span style="font-size:11px; color:#64748B;">' + r.city + (r.inCityLimits ? ' (In-City)' : ' (ETJ / Colonia)') + ' • ' + r.cells + ' cells</span></td>',
          '<td>~' + Math.round(r.meanYearBuilt) + '<br/><span style="font-size:11px; color:#64748B;">' + r.meanAgeYears + ' yrs</span></td>',
          '<td><strong style="color:' + (r.meanCanopyPct < 9 ? '#B91C1C' : '#14532D') + ';">' + r.meanCanopyPct.toFixed(2) + '%</strong></td>',
          '<td>' + r.chronicGapCells + ' / ' + r.cells + '</td>',
          '<td><span class="' + badgeCls + '">' + shortTyp + '</span></td>'
        ].join('');

        tr.addEventListener('click', function () {
          var searchInput = document.getElementById('dmGridSearchInput');
          if (searchInput) {
            searchInput.value = r.neighborhood;
            searchTerm = r.neighborhood.toLowerCase();
            renderThematicLayer();
          }
          if (r.city === 'Mercedes') {
            map.setView([26.150, -97.913], 13);
          } else {
            map.setView([26.175, -98.055], 13);
          }
        });

        tbody.appendChild(tr);
      });
    }

    function renderTrajectoryChart() {
      var canvas = document.getElementById('dmTrajectoryChart');
      if (!canvas || typeof window.Chart === 'undefined' || !DATA.gridCells) return;

      var buckets = { T1: [], T2: [], T3: [], T4: [], T5: [] };
      DATA.gridCells.features.forEach(function (f) {
        var p = f.properties || {};
        var code = p.typologyCode || 'T5';
        if (!buckets[code]) buckets[code] = [];
        buckets[code].push({
          x: Number(p.buildingAgeYears) || 0,
          y: Number(p.canopyPct) || 0,
          label: p.cellId + ' (' + p.neighborhoodLabel + ')'
        });
      });

      new window.Chart(canvas.getContext('2d'), {
        type: 'scatter',
        data: {
          datasets: [
            {
              label: 'T1: Mature Haven (≥30y, ≥14%)',
              data: buckets.T1,
              backgroundColor: 'rgba(21, 128, 61, 0.72)',
              pointRadius: 3.5
            },
            {
              label: 'T3: Chronic Gap (≥20y, <8%)',
              data: buckets.T3,
              backgroundColor: 'rgba(220, 38, 38, 0.78)',
              pointRadius: 3.8
            },
            {
              label: 'T2: Young Sapling Lag (<12y, <8%)',
              data: buckets.T2,
              backgroundColor: 'rgba(245, 158, 11, 0.85)',
              pointRadius: 4
            },
            {
              label: 'T4: Early Greening (<20y, ≥12%)',
              data: buckets.T4,
              backgroundColor: 'rgba(2, 132, 199, 0.78)',
              pointRadius: 3.8
            },
            {
              label: 'T5: Moderate Transitional',
              data: buckets.T5,
              backgroundColor: 'rgba(100, 116, 139, 0.45)',
              pointRadius: 3
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom',
              labels: { boxWidth: 10, font: { size: 11 } }
            },
            tooltip: {
              callbacks: {
                label: function (ctx) {
                  var raw = ctx.raw || {};
                  return (raw.label || '') + ': Age ' + raw.x.toFixed(1) + ' yrs, Canopy ' + raw.y.toFixed(1) + '%';
                }
              }
            }
          },
          scales: {
            x: {
              title: { display: true, text: 'Neighborhood Building Age (Years in 2026)', font: { weight: 'bold', size: 11.5 } },
              min: 0,
              max: 75
            },
            y: {
              title: { display: true, text: 'Woody Tree Canopy Cover (%)', font: { weight: 'bold', size: 11.5 } },
              min: 0
            }
          }
        }
      });
    }

    // Bind Map Layer Buttons
    var layerBtns = document.querySelectorAll('.dm-layer-btn[data-layer]');
    for (var i = 0; i < layerBtns.length; i++) {
      layerBtns[i].addEventListener('click', function () {
        activeLayerMode = this.getAttribute('data-layer') || 'typology';
        for (var j = 0; j < layerBtns.length; j++) {
          layerBtns[j].classList.remove('active');
        }
        this.classList.add('active');
        renderThematicLayer();
      });
    }

    // Bind Scale Buttons (300m Grid vs Census Block Groups)
    var scaleBtns = document.querySelectorAll('.dm-city-btn[data-scale]');
    for (var s = 0; s < scaleBtns.length; s++) {
      scaleBtns[s].addEventListener('click', function () {
        activeScale = this.getAttribute('data-scale') || 'grid';
        for (var k = 0; k < scaleBtns.length; k++) {
          scaleBtns[k].classList.remove('active');
        }
        this.classList.add('active');
        renderThematicLayer();
      });
    }

    // Bind Camera Preset Buttons
    var camBtns = document.querySelectorAll('.dm-city-btn[data-cam]');
    for (var c = 0; c < camBtns.length; c++) {
      camBtns[c].addEventListener('click', function () {
        var target = this.getAttribute('data-cam');
        for (var m = 0; m < camBtns.length; m++) {
          camBtns[m].classList.remove('active');
        }
        this.classList.add('active');
        if (target === 'donna') {
          map.setView([26.175, -98.055], 13);
        } else if (target === 'mercedes') {
          map.setView([26.150, -97.913], 13);
        } else {
          map.setView([26.168, -97.992], 12);
        }
      });
    }

    // Basemap Toggle
    var basemapBtn = document.getElementById('dmBasemapToggleBtn');
    if (basemapBtn) {
      basemapBtn.addEventListener('click', function () {
        if (activeBasemap === 'hybrid') {
          activeBasemap = 'light';
          map.removeLayer(esriImagery);
          map.removeLayer(esriLabels);
          esriLight.addTo(map);
          this.textContent = '🛰️ Switch to Satellite';
        } else {
          activeBasemap = 'hybrid';
          map.removeLayer(esriLight);
          esriImagery.addTo(map);
          esriLabels.addTo(map);
          this.textContent = '🗺️ Switch to Light GIS';
        }
        renderThematicLayer();
      });
    }

    // Overlay Checkboxes
    var chkSchools = document.getElementById('dmChkSchools');
    if (chkSchools) {
      chkSchools.addEventListener('change', function () {
        if (this.checked) schoolsGroup.addTo(map);
        else map.removeLayer(schoolsGroup);
      });
    }

    var chkCities = document.getElementById('dmChkCities');
    if (chkCities) {
      chkCities.addEventListener('change', function () {
        if (this.checked) {
          cityBoundsGroup.addTo(map);
          coloniaBoundsGroup.addTo(map);
        } else {
          map.removeLayer(cityBoundsGroup);
          map.removeLayer(coloniaBoundsGroup);
        }
      });
    }

    // Search Filter
    var searchInput = document.getElementById('dmGridSearchInput');
    var resetSearchBtn = document.getElementById('dmResetSearchBtn');
    if (searchInput) {
      searchInput.addEventListener('input', function () {
        searchTerm = (this.value || '').trim().toLowerCase();
        renderThematicLayer();
      });
    }
    if (resetSearchBtn) {
      resetSearchBtn.addEventListener('click', function () {
        if (searchInput) searchInput.value = '';
        searchTerm = '';
        renderThematicLayer();
      });
    }

    // Right Pane Dossier Tabs
    var tabBtns = document.querySelectorAll('.dm-tab-btn');
    var tabPanels = document.querySelectorAll('.dm-tab-panel');
    for (var t = 0; t < tabBtns.length; t++) {
      tabBtns[t].addEventListener('click', function () {
        var targetId = this.getAttribute('data-panel');
        for (var u = 0; u < tabBtns.length; u++) {
          tabBtns[u].classList.remove('active');
        }
        for (var v = 0; v < tabPanels.length; v++) {
          tabPanels[v].classList.toggle('active', tabPanels[v].id === targetId);
        }
        this.classList.add('active');
      });
    }

    // Print Button
    var printBtn = document.getElementById('dmPrintBriefBtn');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    // Initialize Initial Views
    renderReferenceOverlays();
    renderThematicLayer();
    populateHotspotsTable();
    renderTrajectoryChart();

    if (DATA.gridCells && DATA.gridCells.features && DATA.gridCells.features.length > 0) {
      updateInspector(DATA.gridCells.features[0].properties, false);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initApp);
  } else {
    initApp();
  }
})();
