/**
 * Rivas & Caceres Walkshed Twin-Neighborhood Lab Controller (lunar_heights_arborist_pilot.js)
 * Lunar Heights (1989, 28% Canopy) vs. Lunar Estates vs. Cedar Park (1990, 5% Canopy)
 *
 * 557 Segmented 0.60m Tree Crowns • 298 Property Lots • 3:30 PM Dismissal Shadow Ray-Tracing •
 * 1.2m Pedestrian Sky View Factor (SVF) • Plantable Lawn vs. Concrete-Paved Front-Yard Audit •
 * Zero-Key Universal Google Walk/Drive Street View (2008–2025 Time Machine) Deep-Links ($0.00)
 *
 * Strict ES6 IIFE • Zero Hardcoded Keys • Zero Student/Resident PII
 */

(function () {
  'use strict';

  var PILOT = window.LUNAR_HEIGHTS_ARBORIST_PILOT || null;

  var GMP_SESSION_KEY = 'ttfs_lh_gmp_key_session';
  var GEMINI_SESSION_KEY = 'ttfs_lh_gemini_key_session';

  var GEMINI_SPECIES_SCHEMA = {
    type: 'object',
    properties: {
      primarySpeciesCommon: { type: 'string' },
      scientificName: { type: 'string' },
      rgvGuild: { type: 'string' },
      isNativeRgv: { type: 'boolean' },
      shadeCreditEligible: { type: 'boolean' },
      powerLineConflict: { type: 'boolean' },
      crownHealth: { type: 'string' },
      confidence: { type: 'number' },
      visualEvidence: { type: 'string' }
    },
    required: [
      'primarySpeciesCommon',
      'scientificName',
      'rgvGuild',
      'isNativeRgv',
      'shadeCreditEligible',
      'powerLineConflict',
      'crownHealth',
      'confidence',
      'visualEvidence'
    ]
  };

  function loadGoogleMapsBootstrap(apiKey) {
    if (window.google && window.google.maps && typeof window.google.maps.importLibrary === 'function') {
      return Promise.resolve();
    }
    return new Promise(function (resolve, reject) {
      var g = { key: apiKey, v: 'weekly' };
      var h, a, k;
      var p = 'The Google Maps JavaScript API';
      var c = 'google';
      var l = 'importLibrary';
      var q = '__ib__';
      var m = document;
      var b = window;
      b = b[c] || (b[c] = {});
      var d = b.maps || (b.maps = {});
      var r = new Set();
      var e = new URLSearchParams();
      var u = function () {
        return h || (h = new Promise(function (f, n) {
          a = m.createElement('script');
          e.set('libraries', Array.from(r) + '');
          for (k in g) {
            if (Object.prototype.hasOwnProperty.call(g, k)) {
              e.set(k.replace(/[A-Z]/g, function (t) { return '_' + t[0].toLowerCase(); }), g[k]);
            }
          }
          e.set('callback', c + '.maps.' + q);
          a.src = 'https://maps.' + c + 'apis.com/maps/api/js?' + e.toString();
          d[q] = f;
          a.onerror = function () {
            n(new Error(p + ' could not load.'));
          };
          m.head.appendChild(a);
        }));
      };
      if (!d[l]) {
        d[l] = function (f) {
          var rest = Array.prototype.slice.call(arguments, 1);
          r.add(f);
          return u().then(function () {
            return d[l].apply(d, [f].concat(rest));
          });
        };
      }
      window.google.maps.importLibrary('maps').then(function () {
        resolve();
      }).catch(reject);
    });
  }

  function arrayBufferToBase64(buffer) {
    var binary = '';
    var bytes = new Uint8Array(buffer);
    for (var i = 0; i < bytes.byteLength; i++) {
      binary += String.fromCharCode(bytes[i]);
    }
    return window.btoa(binary);
  }

  function initPilot() {
    if (!PILOT || !PILOT.lots || !PILOT.crowns) return;

    var bounds = PILOT.summary.boundsSwNe;
    var guildFilter = 'ALL';
    var searchTerm = '';
    var lotTableFilter = 'ALL';
    var colorPlantability = false;
    var selectedCrown = PILOT.crowns.features[0] ? PILOT.crowns.features[0].properties : null;
    var humanOverrides = {};

    var gmpKey = window.sessionStorage.getItem(GMP_SESSION_KEY) || '';
    var geminiKey = window.sessionStorage.getItem(GEMINI_SESSION_KEY) || '';
    var svPanorama = null;
    var svService = null;
    var gmp3dInitialized = false;

    // ------------------------------------------------------------------
    // 1. Initialize 0.60m Leaflet 2D Twin-Neighborhood GIS
    // ------------------------------------------------------------------
    var L = window.L;
    var map = L.map('lhLeafletMap', {
      center: [26.1694, -98.0681],
      zoom: 16,
      minZoom: 14,
      maxZoom: 21,
      preferCanvas: true
    });

    var canvasRenderer = L.canvas({ padding: 0.5 });

    L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { maxNativeZoom: 19, maxZoom: 21, attribution: 'Esri, USDA NAIP 0.60m, TxGIO' }
    ).addTo(map);

    var ovTrueColor = L.imageOverlay(
      'subprojects/lunar_heights_visual_arborist/data/overlays/lunar_heights_naip_truecolor_2024.png',
      bounds,
      { opacity: 0.96, interactive: false }
    ).addTo(map);

    var ovShadow330 = L.imageOverlay(
      'subprojects/lunar_heights_visual_arborist/data/overlays/lunar_heights_330pm_shadow_svf.png',
      bounds,
      { opacity: 0.88, interactive: false }
    );

    var ovCir = L.imageOverlay(
      'subprojects/lunar_heights_visual_arborist/data/overlays/lunar_heights_naip_cir_2024.png',
      bounds,
      { opacity: 0.96, interactive: false }
    );

    var ovChm = L.imageOverlay(
      'subprojects/lunar_heights_visual_arborist/data/overlays/lunar_heights_chm_1m.png',
      bounds,
      { opacity: 0.88, interactive: false }
    );

    var lotsGroup = L.layerGroup().addTo(map);
    var sidewalksGroup = L.layerGroup().addTo(map);
    var crownsGroup = L.layerGroup().addTo(map);
    var schoolsGroup = L.layerGroup().addTo(map);

    function renderSchoolPins() {
      schoolsGroup.clearLayers();
      (PILOT.schools || []).forEach(function (s) {
        var m = L.circleMarker([s.lat, s.lng], {
          radius: 8.5,
          fillColor: '#F05023',
          color: '#FFFFFF',
          weight: 2.5,
          fillOpacity: 0.96
        });
        var svSchool = 'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=' + s.lat + ',' + s.lng + '&pitch=4&fov=75';
        m.bindPopup([
          '<div style="font-size:12.5px; line-height:1.45; min-width:220px;">',
          '  <strong style="color:#0C2340; font-size:13.5px;">🏫 ' + s.name + '</strong><br/>',
          '  <span style="color:#475569; font-weight:700;">' + s.district + ' Shared Super-Campus</span>',
          '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
          '  <strong>Campus Baseline Canopy:</strong> ' + s.baselineCanopyPct + '%<br/>',
          '  <strong>Adjacent North (`247m`):</strong> Lunar Heights (`28.0%` canopy)<br/>',
          '  <strong>Adjacent East (`550m`):</strong> Cedar Park (`4.95%` canopy)<br/>',
          '  <a href="' + svSchool + '" target="_blank" rel="noopener" style="display:inline-block; margin-top:6px; padding:4px 9px; background:#F05023; color:#FFFFFF; border-radius:6px; font-weight:700; font-size:11.5px; text-decoration:none;">🚐 Walk/Drive Campus Curb View &nearr;</a>',
          '</div>'
        ].join(''));
        m.bindTooltip('🏫 ' + s.name + ' (' + s.baselineCanopyPct + '% canopy)', { direction: 'top' });
        m.addTo(schoolsGroup);
      });
    }

    function setInspectorSvButton(url) {
      var btn = document.getElementById('lhInspSvBtn');
      if (btn && url) btn.href = url;
    }

    function updateInspectorFromCrown(c) {
      if (!c) return;
      selectedCrown = c;
      var verifiedName = humanOverrides[c.crownId] || null;
      var dispSpecies = verifiedName || c.primaryCandidate;

      var tEl = document.getElementById('lhInspTitle');
      var sEl = document.getElementById('lhInspSub');
      var gEl = document.getElementById('lhInspGuild');
      var dEl = document.getElementById('lhInspDim');
      var pEl = document.getElementById('lhInspPhen');

      if (tEl) tEl.textContent = 'Tree ' + c.crownId + ' (' + c.subdivision + ' • Lot ' + c.lotId + ') — ' + dispSpecies + (verifiedName ? ' ✓' : '');
      if (sEl) sEl.textContent = c.yardZone + ' (' + c.distToStreetM + 'm from curb) • Curb Heading ' + c.curbCam.heading + '° • Saves ' + c.kwhSavedYr + ' kWh/yr';
      if (gEl) gEl.textContent = c.guildShort;
      if (dEl) dEl.textContent = c.heightM + 'm H × ' + c.crownDiamM + 'm W';
      if (pEl) pEl.textContent = 'Win ' + Number(c.winterRetention).toFixed(2);

      setInspectorSvButton(c.streetViewUrl);

      var badgeEl = document.getElementById('lhHumanVerifyBadge');
      if (badgeEl) {
        badgeEl.textContent = verifiedName ? ('✓ Verified: ' + verifiedName) : '';
      }

      if (gmpKey) {
        aimStreetViewAtCrown(c);
        queryGoogleSolarForCoord(c.lat, c.lng, c.lotId);
      }
    }

    function updateInspectorFromLot(lp) {
      if (!lp) return;
      var tEl = document.getElementById('lhInspTitle');
      var sEl = document.getElementById('lhInspSub');
      var gEl = document.getElementById('lhInspGuild');
      var dEl = document.getElementById('lhInspDim');
      var pEl = document.getElementById('lhInspPhen');

      if (tEl) tEl.textContent = lp.subdivision + ' Lot ' + lp.lotId + ' — ' + lp.totalTrees + ' Trees (' + lp.shadeTrees + ' Shade, ' + lp.palmTrees + ' Palm)';
      if (sEl) sEl.textContent = lp.plantingStatus + ' • Open Front Lawn: ' + lp.plantableFrontSqFt.toLocaleString() + ' sf | Paved: ' + lp.pavedFrontSqFt.toLocaleString() + ' sf';
      if (gEl) gEl.textContent = lp.plantingCode === 'SHADED' ? lp.dominantGuildLabel : lp.plantingCode.replace('_', ' ');
      if (dEl) dEl.textContent = lp.plantableFrontSqFt.toLocaleString() + ' sf soil';
      if (pEl) pEl.textContent = lp.front330pmShadePct + '% / SVF ' + lp.frontSkyViewFactor;

      setInspectorSvButton(lp.streetViewUrl);

      if (gmpKey) {
        queryGoogleSolarForCoord(lp.lat, lp.lng, lp.lotId);
      }
    }

    function renderSidewalks() {
      sidewalksGroup.clearLayers();
      if (!PILOT.sidewalks || !PILOT.sidewalks.features) return;

      L.geoJSON(PILOT.sidewalks, {
        renderer: canvasRenderer,
        style: function (feat) {
          var p = feat.properties;
          var sh = p.shade330pmPct;
          var col = sh >= 30 ? '#15803D' : (sh >= 14 ? '#F59E0B' : '#EF4444');
          return {
            color: col,
            weight: 3.4,
            opacity: 0.88
          };
        },
        onEachFeature: function (feat, layer) {
          var p = feat.properties;
          layer.on('click', function () {
            setInspectorSvButton(p.streetViewUrl);
            layer.bindPopup([
              '<div style="font-size:12px; line-height:1.45; min-width:235px;">',
              '  <strong style="color:#0C2340; font-size:13px;">🚶 Walk-Home Segment ' + p.segId + ' (' + p.subdivision + ')</strong><br/>',
              '  <span>' + p.thermalClass + ' (' + p.lengthM + 'm)</span>',
              '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
              '  <strong>3:30 PM Dismissal Shade:</strong> <strong>' + p.shade330pmPct + '%</strong><br/>',
              '  <strong>Child Eye-Level Sky View Factor (SVF):</strong> <strong>' + p.skyViewFactor + '</strong> (1.0 = full blazing sky)<br/>',
              '  <strong>Est. 3:30 PM Radiant Temp (Tmrt):</strong> <strong style="color:' + (p.pedestrianTmrtF > 125 ? '#B91C1C' : '#14532D') + ';">' + p.pedestrianTmrtF + ' °F</strong><br/>',
              '  <a href="' + p.streetViewUrl + '" target="_blank" rel="noopener" style="display:inline-block; margin-top:6px; padding:4px 9px; background:#0C2340; color:#FFFFFF; border-radius:6px; font-weight:700; font-size:11.5px; text-decoration:none;">🚐 Walk This Street in Google Street View &nearr;</a>',
              '</div>'
            ].join('')).openPopup();
          });
        }
      }).addTo(sidewalksGroup);
    }

    function render2dLayers() {
      lotsGroup.clearLayers();
      crownsGroup.clearLayers();

      var filteredLots = PILOT.lots.features.filter(function (f) {
        if (!searchTerm) return true;
        var p = f.properties;
        var hay = (p.lotId + ' ' + p.subdivision + ' ' + p.dominantGuildLabel + ' ' + p.plantingStatus).toLowerCase();
        return hay.indexOf(searchTerm) !== -1;
      });

      L.geoJSON(
        { type: 'FeatureCollection', features: filteredLots },
        {
          renderer: canvasRenderer,
          style: function (feat) {
            var p = feat.properties;
            if (colorPlantability) {
              var pCol = '#94A3B8';
              var fOp = 0.08;
              if (p.plantingCode === 'PLANTABLE_READY') { pCol = '#22C55E'; fOp = 0.46; }
              else if (p.plantingCode === 'COMPACT_ONLY') { pCol = '#F59E0B'; fOp = 0.44; }
              else if (p.plantingCode === 'PAVED_LOCKED') { pCol = '#EF4444'; fOp = 0.52; }
              return { color: pCol, weight: 1.5, fillColor: pCol, fillOpacity: fOp };
            }
            var edge = p.subdivision === 'CEDAR PARK' ? '#FB7185' : (p.subdivision === 'LUNAR ESTATES' ? '#38BDF8' : '#FDE047');
            return {
              color: edge,
              weight: p.shadeTrees === 0 ? 1.6 : 1.0,
              dashArray: p.shadeTrees === 0 ? '4 3' : null,
              fillColor: edge,
              fillOpacity: p.shadeTrees === 0 ? 0.10 : 0.02
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties;
            layer.on('click', function () {
              updateInspectorFromLot(p);
              layer.bindPopup([
                '<div style="font-size:12px; line-height:1.45; min-width:248px;">',
                '  <strong style="color:#0C2340; font-size:13.5px;">🏡 ' + p.subdivision + ' • Lot ' + p.lotId + '</strong><br/>',
                '  <span>Built ' + p.yearBuilt + ' • ' + p.lotSqFt.toLocaleString() + ' sq ft (' + p.landUse + ')</span>',
                '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
                '  <strong>Segmented Trees:</strong> <strong>' + p.totalTrees + ' stems</strong> (' + p.shadeTrees + ' Shade, ' + p.palmTrees + ' Palm)<br/>',
                '  <strong>True Non-Palm Shade:</strong> <strong>' + p.trueNonPalmShadePct + '%</strong><br/>',
                '  <strong>3:30 PM Dismissal Yard Shade:</strong> <strong>' + p.front330pmShadePct + '%</strong> (SVF ' + p.frontSkyViewFactor + ')<br/>',
                '  <strong>Open Front Lawn Soil (`0.60m`):</strong> <strong style="color:#14532D;">' + p.plantableFrontSqFt.toLocaleString() + ' sq ft</strong> (Paved: ' + p.pavedFrontSqFt.toLocaleString() + ' sf)<br/>',
                '  <strong>Retrofit Status:</strong> ' + p.plantingStatus + '<br/>',
                '  <a href="' + p.streetViewUrl + '" target="_blank" rel="noopener" style="display:inline-block; margin-top:6px; padding:4px 9px; background:#0C2340; color:#FFFFFF; border-radius:6px; font-weight:700; font-size:11.5px; text-decoration:none;">🚐 Open Walk/Drive Street View (2008–2025) &nearr;</a>',
                '</div>'
              ].join('')).openPopup();
            });
          }
        }
      ).addTo(lotsGroup);

      var filteredCrowns = PILOT.crowns.features.filter(function (f) {
        var c = f.properties;
        if (guildFilter !== 'ALL' && c.guild !== guildFilter) return false;
        if (!searchTerm) return true;
        var hay = (c.crownId + ' ' + c.lotId + ' ' + c.subdivision + ' ' + c.primaryCandidate + ' ' + c.guildShort).toLowerCase();
        return hay.indexOf(searchTerm) !== -1;
      });

      L.geoJSON(
        { type: 'FeatureCollection', features: filteredCrowns },
        {
          renderer: canvasRenderer,
          style: function (feat) {
            var c = feat.properties;
            return {
              color: '#FFFFFF',
              weight: 1.0,
              fillColor: c.color,
              fillOpacity: 0.74
            };
          },
          onEachFeature: function (feat, layer) {
            var c = feat.properties;
            layer.on('click', function (ev) {
              if (ev && ev.originalEvent) ev.originalEvent.stopPropagation();
              updateInspectorFromCrown(c);
              var ver = humanOverrides[c.crownId];
              layer.bindPopup([
                '<div style="font-size:12px; line-height:1.45; min-width:248px;">',
                '  <strong style="color:#14532D; font-size:13.5px;">🌳 Tree ' + c.crownId + ' (' + c.subdivision + ' • Lot ' + c.lotId + ')</strong><br/>',
                '  <span style="font-weight:700; color:#0C2340;">' + (ver || c.primaryCandidate) + '</span>',
                '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
                '  <strong>RGV Botanical Guild:</strong> ' + c.guildShort + '<br/>',
                '  <strong>3D Crown Size:</strong> ' + c.heightFt + ' ft tall (' + c.heightM + 'm) × ' + c.crownDiamFt + ' ft wide (' + c.crownAreaSqFt + ' sq ft)<br/>',
                '  <strong>Slenderness (H:D):</strong> ' + c.slendernessHD + ' | <strong>Winter Retention:</strong> ' + c.winterRetention + '<br/>',
                '  <strong>Placement:</strong> ' + c.yardZone + ' (' + c.distToStreetM + 'm from curb)<br/>',
                '  <strong>Annual Benefit:</strong> ' + c.kwhSavedYr + ' kWh saved • ' + c.stormGalYr + ' gal stormwater<br/>',
                '  <a href="' + c.streetViewUrl + '" target="_blank" rel="noopener" style="display:inline-block; margin-top:6px; padding:4px 9px; background:#F05023; color:#FFFFFF; border-radius:6px; font-weight:700; font-size:11.5px; text-decoration:none;">🚐 Aim Walk/Drive Street View at This Tree &nearr;</a>',
                '</div>'
              ].join('')).openPopup();
            });
          }
        }
      ).addTo(crownsGroup);
    }

    // ------------------------------------------------------------------
    // 2. Zero-Key Interactive 3D Isometric Twin-Corridor Renderer (557 Trees)
    // ------------------------------------------------------------------
    var isoState = { yaw: 0.35, zoom: 0.92, dragging: false, lastX: 0 };
    var isoCanvas = document.getElementById('lhIso3dCanvas');

    function drawIsometric3dTwin() {
      if (!isoCanvas) return;
      var rect = isoCanvas.parentElement.getBoundingClientRect();
      var w = Math.max(320, rect.width || 640);
      var h = Math.max(300, rect.height || 480);
      isoCanvas.width = w * (window.devicePixelRatio || 1);
      isoCanvas.height = h * (window.devicePixelRatio || 1);
      var ctx = isoCanvas.getContext('2d');
      ctx.scale(window.devicePixelRatio || 1, window.devicePixelRatio || 1);

      ctx.fillStyle = '#0F172A';
      ctx.fillRect(0, 0, w, h);

      var cx = -98.0681;
      var cy = 26.1695;
      var metersPerLon = 100020;
      var metersPerLat = 110790;
      var scale = Math.min(w, h) * 0.00125 * isoState.zoom;
      var cosA = Math.cos(isoState.yaw);
      var sinA = Math.sin(isoState.yaw);
      var tilt = 0.54;

      function proj3d(lon, lat, zMeters) {
        var xm = (lon - cx) * metersPerLon;
        var ym = (lat - cy) * metersPerLat;
        var rx = xm * cosA - ym * sinA;
        var ry = xm * sinA + ym * cosA;
        return {
          x: w * 0.5 + rx * scale,
          y: h * 0.54 - ry * scale * tilt - (zMeters || 0) * scale * 2.3,
          depth: ry
        };
      }

      // Draw 298 Lot Footprints
      PILOT.lots.features.forEach(function (f) {
        var coords = f.geometry.coordinates[0];
        if (!coords || !coords.length) return;
        ctx.beginPath();
        for (var i = 0; i < coords.length; i++) {
          var pt = proj3d(coords[i][0], coords[i][1], 0);
          if (i === 0) ctx.moveTo(pt.x, pt.y);
          else ctx.lineTo(pt.x, pt.y);
        }
        ctx.closePath();
        var p = f.properties;
        ctx.fillStyle = p.plantingCode === 'PAVED_LOCKED'
          ? 'rgba(185, 28, 28, 0.48)'
          : (p.shadeTrees === 0 ? 'rgba(30, 58, 138, 0.42)' : 'rgba(30, 41, 59, 0.85)');
        ctx.fill();
        ctx.strokeStyle = p.subdivision === 'CEDAR PARK' ? 'rgba(251, 113, 133, 0.5)' : 'rgba(253, 224, 71, 0.35)';
        ctx.lineWidth = 0.8;
        ctx.stroke();
      });

      // Depth-sort all 557 trees back-to-front
      var sortedTrees = PILOT.crowns.features.map(function (f) {
        var c = f.properties;
        var base = proj3d(c.lng, c.lat, 0);
        var top = proj3d(c.lng, c.lat, c.heightM);
        return { c: c, base: base, top: top, depth: base.depth };
      }).filter(function (item) {
        return guildFilter === 'ALL' || item.c.guild === guildFilter;
      }).sort(function (a, b) {
        return b.depth - a.depth;
      });

      sortedTrees.forEach(function (t) {
        var c = t.c;
        var radPx = Math.max(2.6, (c.crownDiamM * 0.5) * scale * 1.4);

        // 3:30 PM ENE Shadow Pool on ground!
        ctx.beginPath();
        ctx.ellipse(t.base.x + radPx * 1.1, t.base.y - radPx * 0.25, radPx * 1.15, radPx * tilt, -0.2, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(14, 116, 144, 0.42)';
        ctx.fill();

        // Trunk
        ctx.beginPath();
        ctx.moveTo(t.base.x, t.base.y);
        ctx.lineTo(t.top.x, t.top.y + radPx * 0.3);
        ctx.strokeStyle = c.guild === 'G3_ORNAMENTAL_PALM' ? '#A16207' : '#573B26';
        ctx.lineWidth = c.guild === 'G3_ORNAMENTAL_PALM' ? 1.5 : 2.1;
        ctx.stroke();

        if (c.guild === 'G3_ORNAMENTAL_PALM') {
          for (var fIdx = 0; fIdx < 6; fIdx++) {
            var ang = (fIdx / 6) * Math.PI * 2;
            ctx.beginPath();
            ctx.moveTo(t.top.x, t.top.y);
            ctx.lineTo(t.top.x + Math.cos(ang) * radPx * 1.4, t.top.y + Math.sin(ang) * radPx * 0.8 + 2);
            ctx.strokeStyle = '#F59E0B';
            ctx.lineWidth = 1.4;
            ctx.stroke();
          }
        } else {
          ctx.beginPath();
          ctx.ellipse(t.top.x, t.top.y + radPx * 0.2, radPx, radPx * 0.72, 0, 0, Math.PI * 2);
          ctx.fillStyle = c.color;
          ctx.globalAlpha = 0.88;
          ctx.fill();
          ctx.globalAlpha = 1.0;
        }
      });
    }

    if (isoCanvas) {
      isoCanvas.addEventListener('mousedown', function (e) {
        isoState.dragging = true;
        isoState.lastX = e.clientX;
      });
      window.addEventListener('mouseup', function () {
        isoState.dragging = false;
      });
      window.addEventListener('mousemove', function (e) {
        if (!isoState.dragging) return;
        var dx = e.clientX - isoState.lastX;
        isoState.lastX = e.clientX;
        isoState.yaw += dx * 0.008;
        drawIsometric3dTwin();
      });
      isoCanvas.addEventListener('wheel', function (e) {
        e.preventDefault();
        isoState.zoom = Math.max(0.55, Math.min(2.6, isoState.zoom + (e.deltaY < 0 ? 0.1 : -0.1)));
        drawIsometric3dTwin();
      }, { passive: false });
    }

    // ------------------------------------------------------------------
    // 3. Optional Embedded Google Maps & Gemini 4 Hydrogen Hooks
    // ------------------------------------------------------------------
    function aimStreetViewAtCrown(c) {
      if (!gmpKey || !c || !c.curbCam) return;
      var svBox = document.getElementById('lhStreetViewContainer');
      if (!svBox) return;

      loadGoogleMapsBootstrap(gmpKey).then(function () {
        return window.google.maps.importLibrary('streetView');
      }).then(function (svLib) {
        if (!svService) svService = new svLib.StreetViewService();
        svService.getPanorama({
          location: { lat: c.curbCam.lat, lng: c.curbCam.lng },
          radius: 40
        }).then(function (res) {
          var panoData = res && res.data;
          if (!svPanorama) {
            svBox.innerHTML = '';
            svPanorama = new svLib.StreetViewPanorama(svBox, {
              position: panoData.location.latLng,
              pov: { heading: c.curbCam.heading, pitch: c.curbCam.pitch },
              zoom: 1,
              addressControl: false
            });
          } else {
            svPanorama.setPano(panoData.location.pano);
            svPanorama.setPov({ heading: c.curbCam.heading, pitch: c.curbCam.pitch });
          }
        }).catch(function () {
          svBox.innerHTML = '<div style="padding:12px;">No outdoor panorama within 40m — use the free Walk/Drive link button!</div>';
        });
      }).catch(function (err) {
        svBox.innerHTML = '<div style="padding:12px; color:#FCA5A5;">Maps JS error: ' + err.message + '</div>';
      });
    }

    function initGooglePhotorealistic3d() {
      if (!gmpKey || gmp3dInitialized) return;
      var host = document.getElementById('lhGoogleMap3dHost');
      if (!host) return;

      loadGoogleMapsBootstrap(gmpKey).then(function () {
        return window.google.maps.importLibrary('maps3d');
      }).then(function (lib3d) {
        var Map3DElement = lib3d.Map3DElement;
        host.innerHTML = '';
        var map3d = new Map3DElement({
          center: { lat: 26.1695, lng: -98.0681, altitude: 18 },
          range: 720,
          tilt: 60,
          heading: 20,
          mode: 'HYBRID'
        });
        map3d.setAttribute('internal-usage-attribution-ids', 'gmp_git_agentskills_v1');
        map3d.style.width = '100%';
        map3d.style.height = '100%';
        host.appendChild(map3d);
        gmp3dInitialized = true;
      }).catch(function (err) {
        host.innerHTML = '<div style="padding:18px; color:#FCA5A5;">3D Tiles note: ' + err.message + '</div>';
      });
    }

    function queryGoogleSolarForCoord(lat, lng, lotId) {
      var box = document.getElementById('lhSolarResultBox');
      if (!box || !gmpKey) return;
      var url = 'https://solar.googleapis.com/v1/buildingInsights:findClosest?location.latitude=' +
        encodeURIComponent(lat) + '&location.longitude=' + encodeURIComponent(lng) +
        '&requiredQuality=LOW&key=' + encodeURIComponent(gmpKey);

      window.fetch(url).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      }).then(function (data) {
        var sp = data && data.solarPotential;
        if (!sp) return;
        var roofM2 = sp.wholeRoofStats ? Math.round(sp.wholeRoofStats.areaMeters2) : '--';
        var maxSun = sp.maxSunshineHoursPerYear ? Math.round(sp.maxSunshineHoursPerYear) : '--';
        box.innerHTML = '☀️ <strong>Live Google Solar API (Lot ' + lotId + '):</strong> Whole-roof area <strong>' +
          roofM2 + ' m²</strong> • Max sunshine <strong>' + maxSun + ' hrs/yr</strong>.';
      }).catch(function () {});
    }

    function runGeminiVisionClassification() {
      var outBox = document.getElementById('lhGeminiOutputBox');
      var fileInput = document.getElementById('lhPhotoUpload');
      if (!outBox) return;
      if (!geminiKey) {
        outBox.innerHTML = '<strong style="color:#B91C1C;">Optional GEMINI_API_KEY not set:</strong> All `557` trees are already classified at \$0! Add a key only if you want live `gemini-4-hydrogen` photo analysis.';
        return;
      }

      var c = selectedCrown || PILOT.crowns.features[0].properties;
      outBox.innerHTML = '⏳ Running <strong>Gemini `gemini-4-hydrogen`</strong> on Crown <strong>' + c.crownId + '</strong>...';

      function getImg() {
        if (fileInput && fileInput.files && fileInput.files[0]) {
          var f = fileInput.files[0];
          return f.arrayBuffer().then(function (buf) {
            return { b64: arrayBufferToBase64(buf), mime: f.type || 'image/jpeg', source: 'Uploaded Photo' };
          });
        }
        if (gmpKey && c.curbCam) {
          var svUrl = 'https://maps.googleapis.com/maps/api/streetview?size=640x640&location=' +
            encodeURIComponent(c.curbCam.lat + ',' + c.curbCam.lng) +
            '&heading=' + encodeURIComponent(c.curbCam.heading) + '&pitch=' + encodeURIComponent(c.curbCam.pitch) +
            '&fov=58&source=outdoor&key=' + encodeURIComponent(gmpKey);
          return window.fetch(svUrl).then(function (r) { return r.arrayBuffer(); }).then(function (buf) {
            return { b64: arrayBufferToBase64(buf), mime: 'image/jpeg', source: 'Street View Curb Frame' };
          });
        }
        return Promise.reject(new Error('Choose an image file (or screenshot from Walk/Drive View) to analyze!'));
      }

      Promise.all([getImg(), import('https://esm.sh/@google/genai@3.5.0')]).then(function (res) {
        var imgObj = res[0];
        var ai = new res[1].GoogleGenAI({ apiKey: geminiKey });
        return ai.interactions.create({
          model: 'gemini-4-hydrogen',
          input: [
            {
              type: 'text',
              text: 'You are an RGV ISA Arborist in Donna, TX. Classify the primary residential tree species/genus, non-palm shade eligibility, crown health, and overhead utility conflict. Ignore people, cars, and house numbers.'
            },
            { type: 'image', data: imgObj.b64, mime_type: imgObj.mime }
          ],
          response_format: { type: 'text', mime_type: 'application/json', schema: GEMINI_SPECIES_SCHEMA },
          store: false
        }).then(function (inter) {
          var parsed = JSON.parse(inter.output_text || '{}');
          outBox.innerHTML = '<strong>🤖 Gemini `gemini-4-hydrogen`: ' + parsed.primarySpeciesCommon + '</strong> (<em>' +
            parsed.scientificName + '</em>) • ' + parsed.rgvGuild + ' • Shade Credit: ' + (parsed.shadeCreditEligible ? 'Yes' : 'No') +
            '<br/><span style="font-size:11.5px;">' + parsed.visualEvidence + '</span>';
        });
      }).catch(function (err) {
        outBox.innerHTML = '<strong style="color:#B91C1C;">Note:</strong> ' + err.message;
      });
    }

    // ------------------------------------------------------------------
    // 4. Populate 298-Lot Plantability & Street View Ledger + Chart
    // ------------------------------------------------------------------
    function populateLotsTable() {
      var tbody = document.getElementById('lhLotsTbody');
      if (!tbody) return;
      tbody.innerHTML = '';

      var filtered = PILOT.lots.features.filter(function (f) {
        var p = f.properties;
        if (lotTableFilter === 'PLANTABLE_READY') return p.plantingCode === 'PLANTABLE_READY';
        if (lotTableFilter === 'PAVED_LOCKED') return p.plantingCode === 'PAVED_LOCKED';
        if (lotTableFilter === 'CEDAR PARK') return p.subdivision === 'CEDAR PARK';
        return true;
      }).sort(function (a, b) {
        if (lotTableFilter === 'PLANTABLE_READY') return b.properties.plantableFrontSqFt - a.properties.plantableFrontSqFt;
        return a.properties.shadeTrees - b.properties.shadeTrees || b.properties.plantableFrontSqFt - a.properties.plantableFrontSqFt;
      });

      filtered.forEach(function (f) {
        var p = f.properties;
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        var badgeBg = p.plantingCode === 'PLANTABLE_READY' ? '#DCFCE7' : (p.plantingCode === 'PAVED_LOCKED' ? '#FEE2E2' : (p.plantingCode === 'COMPACT_ONLY' ? '#FEF3C7' : '#F1F5F9'));
        var badgeFg = p.plantingCode === 'PLANTABLE_READY' ? '#14532D' : (p.plantingCode === 'PAVED_LOCKED' ? '#991B1B' : (p.plantingCode === 'COMPACT_ONLY' ? '#92400E' : '#334155'));
        var shortStatus = p.plantingCode === 'PLANTABLE_READY' ? '✅ Ready Lawn' : (p.plantingCode === 'PAVED_LOCKED' ? '🧱 Paved Locked' : (p.plantingCode === 'COMPACT_ONLY' ? '⚠️ Compact Only' : '🌳 Shaded'));

        tr.innerHTML = [
          '<td><strong>' + p.lotId + '</strong><br/><span style="font-size:10.5px; color:#64748B;">' + p.subdivision + ' (' + p.yearBuilt + ')</span></td>',
          '<td><strong>' + p.totalTrees + ' trees</strong><br/><span style="font-size:10.5px; color:#64748B;">3:30PM: ' + p.front330pmShadePct + '%</span></td>',
          '<td><strong>' + p.plantableFrontSqFt.toLocaleString() + ' sf</strong><br/><span style="font-size:10.5px; color:#64748B;">Paved: ' + p.pavedFrontSqFt.toLocaleString() + ' sf</span></td>',
          '<td><span class="lh-badge" style="background:' + badgeBg + '; color:' + badgeFg + ';">' + shortStatus + '</span></td>',
          '<td><a href="' + p.streetViewUrl + '" target="_blank" rel="noopener" style="font-weight:800; color:#0C2340; text-decoration:none;" title="Open free Google Street View Time Machine">🚐 Curb &nearr;</a></td>'
        ].join('');

        tr.addEventListener('click', function (ev) {
          if (ev.target && ev.target.tagName === 'A') return;
          activateViewport('leaflet2d');
          map.setView([p.lat, p.lng], 19);
          updateInspectorFromLot(p);
        });
        tbody.appendChild(tr);
      });
    }

    function renderReadinessChart() {
      var canvas = document.getElementById('lhGuildChart');
      if (!canvas || typeof window.Chart === 'undefined') return;

      var s = PILOT.summary.subdivisionComparison;
      var lh = s['LUNAR HEIGHTS'];
      var le = s['LUNAR ESTATES'];
      var cp = s['CEDAR PARK'];

      new window.Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
          labels: ['Lunar Heights (166)', 'Lunar Estates (37)', 'Cedar Park (95)'],
          datasets: [
            {
              label: 'Already Shaded (≥1 Shade Tree)',
              data: [lh.lotCount - lh.unshadedLotsCount, le.lotCount - le.unshadedLotsCount, cp.lotCount - cp.unshadedLotsCount],
              backgroundColor: '#15803D'
            },
            {
              label: 'Bare: Turnkey Front Lawn (≥180 sf Soil)',
              data: [lh.turnkeyPlantableBareLots, le.turnkeyPlantableBareLots, cp.turnkeyPlantableBareLots],
              backgroundColor: '#22C55E'
            },
            {
              label: 'Bare: Compact Pocket (65–179 sf)',
              data: [lh.compactPocketBareLots, le.compactPocketBareLots, cp.compactPocketBareLots],
              backgroundColor: '#F59E0B'
            },
            {
              label: 'Bare: Concrete-Paved Locked (<65 sf)',
              data: [lh.concretePavedLockedBareLots, le.concretePavedLockedBareLots, cp.concretePavedLockedBareLots],
              backgroundColor: '#DC2626'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true, title: { display: true, text: 'Lots' } }
          },
          plugins: {
            legend: { position: 'bottom', labels: { boxWidth: 10, font: { size: 10.5 } } }
          }
        }
      });
    }

    // ------------------------------------------------------------------
    // 5. Bind UI Controls
    // ------------------------------------------------------------------
    function activateViewport(mode) {
      var vBtns = document.querySelectorAll('.lh-pill[data-view]');
      for (var i = 0; i < vBtns.length; i++) {
        vBtns[i].classList.toggle('active', vBtns[i].getAttribute('data-view') === mode);
      }
      document.getElementById('lhLeafletMap').classList.toggle('hidden', mode !== 'leaflet2d');
      document.getElementById('lhIso3dWrap').classList.toggle('hidden', mode !== 'iso3d');
      document.getElementById('lhGoogle3dWrap').classList.toggle('hidden', mode !== 'google3d');

      if (mode === 'leaflet2d') map.invalidateSize();
      else if (mode === 'iso3d') drawIsometric3dTwin();
      else if (mode === 'google3d') initGooglePhotorealistic3d();
    }

    var viewBtns = document.querySelectorAll('.lh-pill[data-view]');
    for (var v = 0; v < viewBtns.length; v++) {
      viewBtns[v].addEventListener('click', function () {
        activateViewport(this.getAttribute('data-view'));
      });
    }

    var camBtns = document.querySelectorAll('.lh-pill[data-cam]');
    for (var cIdx = 0; cIdx < camBtns.length; cIdx++) {
      camBtns[cIdx].addEventListener('click', function () {
        var target = this.getAttribute('data-cam');
        for (var k = 0; k < camBtns.length; k++) camBtns[k].classList.remove('active');
        this.classList.add('active');
        activateViewport('leaflet2d');
        if (target === 'lunar') map.setView([26.1703, -98.0701], 17);
        else if (target === 'cedar') map.setView([26.1687, -98.0651], 18);
        else if (target === 'schools') map.setView([26.1676, -98.0705], 17);
        else map.setView([26.1694, -98.0681], 16);
      });
    }

    var imgBtns = document.querySelectorAll('.lh-pill[data-img]');
    for (var b = 0; b < imgBtns.length; b++) {
      imgBtns[b].addEventListener('click', function () {
        var mode = this.getAttribute('data-img');
        for (var j = 0; j < imgBtns.length; j++) imgBtns[j].classList.remove('active');
        this.classList.add('active');
        map.removeLayer(ovTrueColor);
        map.removeLayer(ovShadow330);
        map.removeLayer(ovCir);
        map.removeLayer(ovChm);
        if (mode === 'truecolor') ovTrueColor.addTo(map);
        else if (mode === 'shadow330') {
          ovTrueColor.addTo(map);
          ovShadow330.addTo(map);
        } else if (mode === 'cir') ovCir.addTo(map);
        else if (mode === 'chm') ovChm.addTo(map);
      });
    }

    var chkPlant = document.getElementById('lhChkPlantability');
    if (chkPlant) {
      chkPlant.addEventListener('change', function () {
        colorPlantability = Boolean(this.checked);
        render2dLayers();
      });
    }

    var chkSw = document.getElementById('lhChkSidewalks');
    if (chkSw) {
      chkSw.addEventListener('change', function () {
        if (this.checked) sidewalksGroup.addTo(map);
        else map.removeLayer(sidewalksGroup);
      });
    }

    var chkCrowns = document.getElementById('lhChkCrowns');
    if (chkCrowns) {
      chkCrowns.addEventListener('change', function () {
        if (this.checked) crownsGroup.addTo(map);
        else map.removeLayer(crownsGroup);
      });
    }

    var chkLots = document.getElementById('lhChkLots');
    if (chkLots) {
      chkLots.addEventListener('change', function () {
        if (this.checked) lotsGroup.addTo(map);
        else map.removeLayer(lotsGroup);
      });
    }

    var guildSel = document.getElementById('lhGuildFilter');
    if (guildSel) {
      guildSel.addEventListener('change', function () {
        guildFilter = this.value || 'ALL';
        render2dLayers();
        drawIsometric3dTwin();
      });
    }

    var searchEl = document.getElementById('lhLotSearch');
    if (searchEl) {
      searchEl.addEventListener('input', function () {
        searchTerm = (this.value || '').trim().toLowerCase();
        render2dLayers();
      });
    }

    var lfBtns = document.querySelectorAll('.lh-pill[data-lotfilter]');
    for (var lf = 0; lf < lfBtns.length; lf++) {
      lfBtns[lf].addEventListener('click', function () {
        lotTableFilter = this.getAttribute('data-lotfilter') || 'ALL';
        for (var q = 0; q < lfBtns.length; q++) lfBtns[q].classList.remove('active');
        this.classList.add('active');
        populateLotsTable();
      });
    }

    var tabBtns = document.querySelectorAll('.lh-tab-btn');
    var panels = document.querySelectorAll('.lh-panel');
    for (var t = 0; t < tabBtns.length; t++) {
      tabBtns[t].addEventListener('click', function () {
        var target = this.getAttribute('data-tab');
        for (var m = 0; m < tabBtns.length; m++) tabBtns[m].classList.remove('active');
        for (var n = 0; n < panels.length; n++) panels[n].classList.toggle('active', panels[n].id === target);
        this.classList.add('active');
      });
    }

    // Optional Session Keys
    var gmpInput = document.getElementById('lhInputGmpKey');
    var gemInput = document.getElementById('lhInputGeminiKey');
    var statusBadge = document.getElementById('lhKeyStatusBadge');

    function refreshKeyUi() {
      if (gmpInput && gmpKey) gmpInput.value = gmpKey;
      if (gemInput && geminiKey) gemInput.value = geminiKey;
      if (statusBadge) {
        var parts = [];
        if (gmpKey) parts.push('Embedded Maps');
        if (geminiKey) parts.push('Gemini 4 Hydrogen');
        statusBadge.textContent = parts.length ? ('✓ ' + parts.join(' + ')) : 'Mode: $0 Zero-Key Deep-Links Active';
      }
    }

    var btnSave = document.getElementById('lhBtnSaveKeys');
    if (btnSave) {
      btnSave.addEventListener('click', function () {
        gmpKey = (gmpInput && gmpInput.value || '').trim();
        geminiKey = (gemInput && gemInput.value || '').trim();
        if (gmpKey) window.sessionStorage.setItem(GMP_SESSION_KEY, gmpKey);
        if (geminiKey) window.sessionStorage.setItem(GEMINI_SESSION_KEY, geminiKey);
        refreshKeyUi();
        if (gmpKey && selectedCrown) aimStreetViewAtCrown(selectedCrown);
      });
    }

    var btnClear = document.getElementById('lhBtnClearKeys');
    if (btnClear) {
      btnClear.addEventListener('click', function () {
        gmpKey = '';
        geminiKey = '';
        window.sessionStorage.removeItem(GMP_SESSION_KEY);
        window.sessionStorage.removeItem(GEMINI_SESSION_KEY);
        if (gmpInput) gmpInput.value = '';
        if (gemInput) gemInput.value = '';
        refreshKeyUi();
      });
    }

    var btnRunGem = document.getElementById('lhBtnRunGeminiCurb');
    if (btnRunGem) btnRunGem.addEventListener('click', runGeminiVisionClassification);

    var btnApprove = document.getElementById('lhBtnHumanApprove');
    var overrideSel = document.getElementById('lhHumanOverrideSelect');
    if (btnApprove) {
      btnApprove.addEventListener('click', function () {
        if (!selectedCrown) return;
        var chosen = (overrideSel && overrideSel.value) ? overrideSel.value : selectedCrown.primaryCandidate;
        humanOverrides[selectedCrown.crownId] = chosen;
        updateInspectorFromCrown(selectedCrown);
        render2dLayers();
      });
    }
    if (overrideSel) {
      overrideSel.addEventListener('change', function () {
        if (!selectedCrown || !this.value) return;
        humanOverrides[selectedCrown.crownId] = this.value;
        updateInspectorFromCrown(selectedCrown);
        render2dLayers();
      });
    }

    var printBtn = document.getElementById('lhPrintBtn');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    // Initial Render
    refreshKeyUi();
    renderSchoolPins();
    renderSidewalks();
    render2dLayers();
    populateLotsTable();
    renderReadinessChart();
    if (selectedCrown) updateInspectorFromCrown(selectedCrown);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initPilot);
  } else {
    initPilot();
  }
})();
