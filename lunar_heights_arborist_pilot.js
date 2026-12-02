/**
 * Lunar Heights (City of Donna, TX) — 0.60m Tree Crown, Species Guild &
 * Google Maps (3D / Street View / Solar) + Gemini 4 Hydrogen Visual Arborist Controller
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

    var bounds = PILOT.summary.boundsSwNe; // [[26.16795, -98.07265], [26.17265, -98.06765]]
    var guildFilter = 'ALL';
    var searchTerm = '';
    var selectedCrown = PILOT.crowns.features[0] ? PILOT.crowns.features[0].properties : null;
    var humanOverrides = {};

    var gmpKey = window.sessionStorage.getItem(GMP_SESSION_KEY) || '';
    var geminiKey = window.sessionStorage.getItem(GEMINI_SESSION_KEY) || '';
    var svPanorama = null;
    var svService = null;
    var gmp3dInitialized = false;

    // ------------------------------------------------------------------
    // 1. Initialize 0.60m Leaflet 2D Crown & Lot GIS
    // ------------------------------------------------------------------
    var L = window.L;
    var map = L.map('lhLeafletMap', {
      center: [26.1703, -98.0701],
      zoom: 17,
      minZoom: 15,
      maxZoom: 21,
      preferCanvas: true
    });

    var canvasRenderer = L.canvas({ padding: 0.5 });

    var esriSat = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { maxNativeZoom: 19, maxZoom: 21, attribution: 'Esri, USDA NAIP 0.60m, TxGIO' }
    ).addTo(map);

    var ovTrueColor = L.imageOverlay(
      'subprojects/lunar_heights_visual_arborist/data/overlays/lunar_heights_naip_truecolor_2024.png',
      bounds,
      { opacity: 0.96, interactive: false }
    ).addTo(map);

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
    var crownsGroup = L.layerGroup().addTo(map);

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
      var eEl = document.getElementById('lhInspEco');

      if (tEl) tEl.textContent = 'Tree ' + c.crownId + ' on Lot ' + c.lotId + ' — ' + dispSpecies + (verifiedName ? ' (Arborist Verified)' : '');
      if (sEl) sEl.textContent = c.yardZone + ' (' + c.distToStreetM + 'm from curb) • Curb Heading ' + c.curbCam.heading + '° • ' + c.scientificCandidates;
      if (gEl) gEl.textContent = c.guildShort;
      if (dEl) dEl.textContent = c.heightM + 'm H × ' + c.crownDiamM + 'm W';
      if (pEl) pEl.textContent = Number(c.winterRetention).toFixed(2) + (c.winterRetention >= 0.73 ? ' (Evergreen)' : ' (Deciduous)');
      if (eEl) eEl.textContent = c.kwhSavedYr + ' kWh • ' + c.stormGalYr + ' gal/yr';

      var curbTitle = document.getElementById('lhCurbTargetTitle');
      var curbMeta = document.getElementById('lhCurbTargetMeta');
      if (curbTitle) curbTitle.textContent = 'Selected Crown: ' + c.crownId + ' (' + dispSpecies + ' • Lot ' + c.lotId + ')';
      if (curbMeta) {
        curbMeta.textContent = c.yardZone + ' | Height ' + c.heightFt + ' ft, Spread ' + c.crownDiamFt + ' ft | Curb Vector: (' + c.curbCam.lat + ', ' + c.curbCam.lng + ') @ heading ' + c.curbCam.heading + '°, pitch ' + c.curbCam.pitch + '°';
      }

      var badgeEl = document.getElementById('lhHumanVerifyBadge');
      if (badgeEl) {
        badgeEl.textContent = verifiedName ? ('✓ Human Verified: ' + verifiedName) : '';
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
      var eEl = document.getElementById('lhInspEco');

      if (tEl) tEl.textContent = 'Zero-PII Lot ' + lp.lotId + ' — ' + lp.totalTrees + ' Segmented Trees (' + lp.shadeTrees + ' Shade, ' + lp.palmTrees + ' Palm)';
      if (sEl) sEl.textContent = 'Built ' + lp.yearBuilt + ' • ' + lp.lotSqFt.toLocaleString() + ' sq ft • True Non-Palm Shade: ' + lp.trueNonPalmShadePct + '% (Front-Yard: ' + lp.frontCanopyPct + '%)';
      if (gEl) gEl.textContent = lp.dominantGuildLabel;
      if (dEl) dEl.textContent = 'Max ' + lp.maxHeightM + 'm';
      if (pEl) pEl.textContent = lp.evergreenOakEbonyCount + ' Evg / ' + lp.deciduousMesquiteAshCount + ' Decid';
      if (eEl) eEl.textContent = lp.annualKwhSaved + ' kWh • ' + lp.annualStormGal + ' gal/yr';

      if (gmpKey) {
        queryGoogleSolarForCoord(lp.lat, lp.lng, lp.lotId);
      }
    }

    function render2dLayers() {
      lotsGroup.clearLayers();
      crownsGroup.clearLayers();

      var filteredLots = PILOT.lots.features.filter(function (f) {
        if (!searchTerm) return true;
        var p = f.properties;
        var hay = (p.lotId + ' ' + p.dominantGuildLabel).toLowerCase();
        return hay.indexOf(searchTerm) !== -1;
      });

      L.geoJSON(
        { type: 'FeatureCollection', features: filteredLots },
        {
          renderer: canvasRenderer,
          style: function (feat) {
            var p = feat.properties;
            var isBare = p.totalTrees === 0;
            return {
              color: isBare ? '#F87171' : '#FDE047',
              weight: isBare ? 1.8 : 1.1,
              dashArray: isBare ? '4 3' : null,
              fillColor: isBare ? '#EF4444' : '#FDE047',
              fillOpacity: isBare ? 0.14 : 0.02
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties;
            layer.on('click', function () {
              updateInspectorFromLot(p);
              layer.bindPopup([
                '<div style="font-size:12px; line-height:1.45; min-width:235px;">',
                '  <strong style="color:#0C2340; font-size:13.5px;">🏡 Lunar Heights Lot ' + p.lotId + '</strong><br/>',
                '  <span>Built ' + p.yearBuilt + ' • ' + p.lotSqFt.toLocaleString() + ' sq ft (' + p.landUse + ')</span>',
                '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
                '  <strong>Total Individual Trees:</strong> <strong>' + p.totalTrees + ' stems</strong> (' + p.frontYardTrees + ' Front / ' + p.rearYardTrees + ' Rear)<br/>',
                '  <strong>Evergreen Native (Oak/Ebony/Anacua):</strong> ' + p.evergreenOakEbonyCount + '<br/>',
                '  <strong>Deciduous Shade (Mesquite/Ash/Elm):</strong> ' + p.deciduousMesquiteAshCount + '<br/>',
                '  <strong>Ornamental Palms:</strong> ' + p.palmTrees + ' | <strong>Citrus:</strong> ' + p.citrusTrees + '<br/>',
                '  <strong>True Non-Palm Shade Cover:</strong> <strong style="color:#14532D;">' + p.trueNonPalmShadePct + '%</strong><br/>',
                '  <strong>Est. Annual Benefit:</strong> ' + p.annualKwhSaved + ' kWh A/C • ' + p.annualStormGal.toLocaleString() + ' gal rain',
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
        var hay = (c.crownId + ' ' + c.lotId + ' ' + c.primaryCandidate + ' ' + c.guildShort + ' ' + c.scientificCandidates).toLowerCase();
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
              weight: 1.1,
              fillColor: c.color,
              fillOpacity: 0.72
            };
          },
          onEachFeature: function (feat, layer) {
            var c = feat.properties;
            layer.on('click', function (ev) {
              if (ev && ev.originalEvent) ev.originalEvent.stopPropagation();
              updateInspectorFromCrown(c);
              var ver = humanOverrides[c.crownId];
              layer.bindPopup([
                '<div style="font-size:12px; line-height:1.45; min-width:240px;">',
                '  <strong style="color:#14532D; font-size:13.5px;">🌳 Tree Crown ' + c.crownId + ' (Lot ' + c.lotId + ')</strong><br/>',
                '  <span style="font-weight:700; color:#0C2340;">' + (ver || c.primaryCandidate) + '</span>',
                '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
                '  <strong>RGV Botanical Guild:</strong> ' + c.guildShort + '<br/>',
                '  <strong>3D Crown Size:</strong> ' + c.heightFt + ' ft tall (' + c.heightM + 'm) × ' + c.crownDiamFt + ' ft wide (' + c.crownAreaSqFt + ' sq ft)<br/>',
                '  <strong>Slenderness (H:D):</strong> ' + c.slendernessHD + ' | <strong>Winter Retention:</strong> ' + c.winterRetention + '<br/>',
                '  <strong>2020→2024 Uri ΔNDVI:</strong> ' + (c.uriDeltaNdvi >= 0 ? '+' : '') + c.uriDeltaNdvi + '<br/>',
                '  <strong>Placement:</strong> ' + c.yardZone + ' (' + c.distToStreetM + 'm from curb)<br/>',
                '  <strong>Annual Benefit:</strong> ' + c.kwhSavedYr + ' kWh saved • ' + c.stormGalYr + ' gal stormwater',
                '</div>'
              ].join('')).openPopup();
            });
          }
        }
      ).addTo(crownsGroup);
    }

    // ------------------------------------------------------------------
    // 2. Zero-Key Interactive 3D Isometric Neighbourhood Forest Twin
    // ------------------------------------------------------------------
    var isoState = { yaw: 0.62, zoom: 1.05, dragging: false, lastX: 0 };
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

      var cx = -98.0701;
      var cy = 26.1703;
      var metersPerLon = 100020;
      var metersPerLat = 110790;
      var scale = Math.min(w, h) * 0.00205 * isoState.zoom;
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
          y: h * 0.54 - ry * scale * tilt - (zMeters || 0) * scale * 2.1,
          depth: ry
        };
      }

      // Draw 166 Lot Footprints on Ground Plane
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
        ctx.fillStyle = f.properties.totalTrees === 0 ? 'rgba(127, 29, 29, 0.42)' : 'rgba(30, 41, 59, 0.85)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(148, 163, 184, 0.48)';
        ctx.lineWidth = 0.9;
        ctx.stroke();
      });

      // Depth-sort all 425 trees back-to-front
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
        var radPx = Math.max(3.2, (c.crownDiamM * 0.5) * scale * 1.35);

        // Ground shadow
        ctx.beginPath();
        ctx.ellipse(t.base.x + 4, t.base.y + 2, radPx, radPx * tilt, 0, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(2, 6, 23, 0.45)';
        ctx.fill();

        // Trunk
        ctx.beginPath();
        ctx.moveTo(t.base.x, t.base.y);
        ctx.lineTo(t.top.x, t.top.y + radPx * 0.35);
        ctx.strokeStyle = c.guild === 'G3_ORNAMENTAL_PALM' ? '#A16207' : '#573B26';
        ctx.lineWidth = c.guild === 'G3_ORNAMENTAL_PALM' ? 1.8 : 2.5;
        ctx.stroke();

        if (c.guild === 'G3_ORNAMENTAL_PALM') {
          // Star palm fronds at apex
          for (var fIdx = 0; fIdx < 7; fIdx++) {
            var ang = (fIdx / 7) * Math.PI * 2;
            ctx.beginPath();
            ctx.moveTo(t.top.x, t.top.y);
            ctx.quadraticCurveTo(
              t.top.x + Math.cos(ang) * radPx * 0.9,
              t.top.y - 3,
              t.top.x + Math.cos(ang) * radPx * 1.45,
              t.top.y + Math.sin(ang) * radPx * 0.75 + 3
            );
            ctx.strokeStyle = '#F59E0B';
            ctx.lineWidth = 1.6;
            ctx.stroke();
          }
        } else {
          // Volumetric broadleaf canopy dome
          ctx.beginPath();
          ctx.ellipse(t.top.x, t.top.y + radPx * 0.2, radPx, radPx * 0.72, 0, 0, Math.PI * 2);
          ctx.fillStyle = c.color;
          ctx.globalAlpha = 0.88;
          ctx.fill();
          ctx.globalAlpha = 1.0;
          ctx.strokeStyle = 'rgba(255,255,255,0.28)';
          ctx.lineWidth = 0.8;
          ctx.stroke();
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
        isoState.zoom = Math.max(0.65, Math.min(2.4, isoState.zoom + (e.deltaY < 0 ? 0.1 : -0.1)));
        drawIsometric3dTwin();
      }, { passive: false });
    }

    // ------------------------------------------------------------------
    // 3. Google Maps Platform Live Engines (Street View, 3D Tiles, Solar)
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
              addressControl: false,
              showRoadLabels: true
            });
          } else {
            svPanorama.setPano(panoData.location.pano);
            svPanorama.setPov({ heading: c.curbCam.heading, pitch: c.curbCam.pitch });
          }
        }).catch(function () {
          svBox.innerHTML = '<div style="padding:12px;">No outdoor Street View panorama within 40m of (' + c.curbCam.lat + ', ' + c.curbCam.lng + '). Try an adjacent street-facing crown.</div>';
        });
      }).catch(function (err) {
        svBox.innerHTML = '<div style="padding:12px; color:#FCA5A5;">Google Maps JS loader error: ' + err.message + '</div>';
      });
    }

    function initGooglePhotorealistic3d() {
      if (!gmpKey || gmp3dInitialized) return;
      var host = document.getElementById('lhGoogleMap3dHost');
      if (!host) return;

      loadGoogleMapsBootstrap(gmpKey).then(function () {
        return Promise.all([
          window.google.maps.importLibrary('maps3d'),
          window.google.maps.importLibrary('marker')
        ]);
      }).then(function (libs) {
        var Map3DElement = libs[0].Map3DElement;
        var Marker3DElement = libs[0].Marker3DElement;
        host.innerHTML = '';
        var map3d = new Map3DElement({
          center: { lat: 26.1703, lng: -98.0701, altitude: 18 },
          range: 480,
          tilt: 62,
          heading: 25,
          mode: 'HYBRID'
        });
        map3d.setAttribute('internal-usage-attribution-ids', 'gmp_git_agentskills_v1');
        map3d.style.width = '100%';
        map3d.style.height = '100%';
        host.appendChild(map3d);

        // Pin top 45 largest canopy trees & palms in 3D without clutter
        if (Marker3DElement) {
          PILOT.crowns.features.slice(0, 45).forEach(function (f) {
            var c = f.properties;
            var m3d = new Marker3DElement({
              position: { lat: c.lat, lng: c.lng, altitude: c.heightM },
              label: c.guild === 'G3_ORNAMENTAL_PALM' ? '🌴' : '🌳'
            });
            map3d.appendChild(m3d);
          });
        }
        gmp3dInitialized = true;
      }).catch(function (err) {
        host.innerHTML = '<div style="padding:18px; color:#FCA5A5;">Photorealistic 3D Tiles error (ensure Maps JavaScript API is enabled on your key): ' + err.message + '</div>';
      });
    }

    function queryGoogleSolarForCoord(lat, lng, lotId) {
      var box = document.getElementById('lhSolarResultBox');
      if (!box || !gmpKey) return;
      var url = 'https://solar.googleapis.com/v1/buildingInsights:findClosest?location.latitude=' +
        encodeURIComponent(lat) + '&location.longitude=' + encodeURIComponent(lng) +
        '&requiredQuality=LOW&key=' + encodeURIComponent(gmpKey);

      window.fetch(url).then(function (r) {
        if (!r.ok) throw new Error('Solar SKU HTTP ' + r.status);
        return r.json();
      }).then(function (data) {
        var sp = data && data.solarPotential;
        if (!sp) return;
        var roofM2 = sp.wholeRoofStats ? Math.round(sp.wholeRoofStats.areaMeters2) : '--';
        var maxSun = sp.maxSunshineHoursPerYear ? Math.round(sp.maxSunshineHoursPerYear) : '--';
        box.innerHTML = '☀️ <strong>Live Google Solar API (`buildingInsights` for Lot ' + lotId + '):</strong> Whole-roof area <strong>' +
          roofM2 + ' m²</strong> • Max sunshine <strong>' + maxSun + ' hrs/yr</strong> (lower roof flux = stronger adjacent tree crown shading!).';
      }).catch(function () {
        box.innerHTML = '☀️ <strong>Roof &amp; Yard Solar Shade:</strong> Local i-Tree Eco shade model active (enable <em>Solar API</em> on your GCP key to stream `buildingInsights` roof flux).';
      });
    }

    // ------------------------------------------------------------------
    // 4. Gemini 4 Hydrogen Multimodal Tree Species Classifier
    // ------------------------------------------------------------------
    function runGeminiVisionClassification() {
      var outBox = document.getElementById('lhGeminiOutputBox');
      var fileInput = document.getElementById('lhPhotoUpload');
      if (!outBox) return;

      if (!geminiKey) {
        outBox.innerHTML = '<strong style="color:#B91C1C;">Missing GEMINI_API_KEY:</strong> Paste your Gemini API key in the session box above and click <em>Activate Live Google &amp; Gemini Engines</em>.';
        return;
      }

      var c = selectedCrown || PILOT.crowns.features[0].properties;
      outBox.innerHTML = '⏳ Running <strong>Gemini `gemini-4-hydrogen`</strong> multimodal RGV arborist analysis on Crown <strong>' + c.crownId + '</strong>...';

      function getBase64ImagePromise() {
        if (fileInput && fileInput.files && fileInput.files[0]) {
          var file = fileInput.files[0];
          return file.arrayBuffer().then(function (buf) {
            return { b64: arrayBufferToBase64(buf), mime: file.type || 'image/jpeg', source: 'Uploaded Field Photo' };
          });
        }
        if (gmpKey && c.curbCam) {
          var svUrl = 'https://maps.googleapis.com/maps/api/streetview?size=640x640&location=' +
            encodeURIComponent(c.curbCam.lat + ',' + c.curbCam.lng) +
            '&heading=' + encodeURIComponent(c.curbCam.heading) +
            '&pitch=' + encodeURIComponent(c.curbCam.pitch) +
            '&fov=55&source=outdoor&key=' + encodeURIComponent(gmpKey);
          return window.fetch(svUrl).then(function (resp) {
            if (!resp.ok) throw new Error('Street View Static HTTP ' + resp.status);
            return resp.arrayBuffer();
          }).then(function (buf) {
            return { b64: arrayBufferToBase64(buf), mime: 'image/jpeg', source: 'Google Street View Curb Frame' };
          });
        }
        return Promise.reject(new Error('Upload a tree photo or activate GOOGLE_MAPS_API_KEY (with Street View Static API) so Gemini can fetch the curb view.'));
      }

      Promise.all([
        getBase64ImagePromise(),
        import('https://esm.sh/@google/genai@3.5.0')
      ]).then(function (res) {
        var imgObj = res[0];
        var GoogleGenAI = res[1].GoogleGenAI;
        var ai = new GoogleGenAI({ apiKey: geminiKey });

        var promptText =
          'You are a South Texas / Rio Grande Valley ISA Certified Arborist inspecting a residential tree in Lunar Heights, Donna, TX. ' +
          'Overhead 0.60m NAIP + 1m LiDAR prior: height=' + c.heightM + 'm, crown spread=' + c.crownDiamM + 'm, winter leaf retention=' + c.winterRetention +
          ', candidate="' + c.primaryCandidate + '". Identify the primary RGV tree species/genus (e.g., Southern Live Oak, Texas Ebony, Anacua, Honey Mesquite, Mexican Ash, Cedar Elm, Washingtonia Fan Palm, Sabal Mexicana, Crape Myrtle, Citrus), ' +
          'whether it qualifies as a non-palm shade tree, and whether overhead utility-line conflict is visible. Ignore any addresses, cars, or people.';

        return ai.interactions.create({
          model: 'gemini-4-hydrogen',
          input: [
            { type: 'text', text: promptText },
            { type: 'image', data: imgObj.b64, mime_type: imgObj.mime }
          ],
          response_format: {
            type: 'text',
            mime_type: 'application/json',
            schema: GEMINI_SPECIES_SCHEMA
          },
          store: false
        }).then(function (interaction) {
          var parsed = JSON.parse(interaction.output_text || '{}');
          outBox.innerHTML = [
            '<div>',
            '  <strong style="color:#14532D; font-size:13.5px;">🤖 Gemini `gemini-4-hydrogen` Call (' + imgObj.source + '): ' + parsed.primarySpeciesCommon + '</strong> ',
            '  <em>(' + parsed.scientificName + ')</em><br/>',
            '  <strong>RGV Guild:</strong> ' + parsed.rgvGuild + ' • <strong>Confidence:</strong> ' + Math.round((Number(parsed.confidence) || 0.8) * 100) + '%<br/>',
            '  <strong>Shade-Ordinance Credit Eligible:</strong> ' + (parsed.shadeCreditEligible ? '✅ Yes (Non-Palm Canopy)' : '❌ No (Palm / Small Shrub)') +
            ' • <strong>Power-Line Conflict:</strong> ' + (parsed.powerLineConflict ? '⚠️ Yes' : 'Clear') + '<br/>',
            '  <strong>Botanical Cues:</strong> ' + parsed.visualEvidence + '<br/>',
            '  <span style="font-size:11px; color:#475569;"><em>Status: Pending Human Arborist Confirmation below (UTRGV AI Rule 3).</em></span>',
            '</div>'
          ].join('');
        });
      }).catch(function (err) {
        outBox.innerHTML = '<strong style="color:#B91C1C;">Inspection Note:</strong> ' + err.message;
      });
    }

    // ------------------------------------------------------------------
    // 5. Populate 166-Lot Ledger & Chart
    // ------------------------------------------------------------------
    function populateLotsTable() {
      var tbody = document.getElementById('lhLotsTbody');
      if (!tbody) return;
      tbody.innerHTML = '';

      var sorted = PILOT.lots.features.slice().sort(function (a, b) {
        return b.properties.totalTrees - a.properties.totalTrees;
      });

      sorted.forEach(function (f) {
        var p = f.properties;
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        var statusClr = p.totalTrees === 0 ? '#B91C1C' : (p.shadeTrees >= 1 ? '#14532D' : '#B45309');
        tr.innerHTML = [
          '<td><strong>' + p.lotId + '</strong></td>',
          '<td>' + p.yearBuilt + '<br/><span style="font-size:10.5px; color:#64748B;">' + p.lotSqFt.toLocaleString() + ' sf</span></td>',
          '<td><strong style="color:' + statusClr + ';">' + p.totalTrees + ' trees</strong><br/><span style="font-size:10.5px; color:#64748B;">' + p.trueNonPalmShadePct + '% shade</span></td>',
          '<td>' + p.shadeTrees + ' shade / ' + p.palmTrees + ' palm</td>',
          '<td>' + p.dominantGuildLabel + '</td>'
        ].join('');

        tr.addEventListener('click', function () {
          // Switch to 2D map if needed & zoom to lot
          activateViewport('leaflet2d');
          map.setView([p.lat, p.lng], 19);
          updateInspectorFromLot(p);
        });
        tbody.appendChild(tr);
      });
    }

    function renderStemsChart() {
      var canvas = document.getElementById('lhGuildChart');
      if (!canvas || typeof window.Chart === 'undefined') return;

      var bins = [0, 0, 0, 0, 0, 0]; // 0, 1, 2, 3, 4, 5+
      PILOT.lots.features.forEach(function (f) {
        var n = f.properties.totalTrees;
        bins[Math.min(5, n)]++;
      });

      new window.Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
          labels: ['0 Trees (Bare)', '1 Tree', '2 Trees', '3 Trees', '4 Trees', '5–14 Trees'],
          datasets: [{
            label: 'Lunar Heights Residential Lots (N = 166)',
            data: bins,
            backgroundColor: ['#DC2626', '#F59E0B', '#65A30D', '#16A34A', '#15803D', '#064E3B'],
            borderRadius: 5
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, title: { display: true, text: 'Number of Lots' } }
          }
        }
      });
    }

    // ------------------------------------------------------------------
    // 6. Bind UI Controls
    // ------------------------------------------------------------------
    function activateViewport(mode) {
      var vBtns = document.querySelectorAll('.lh-pill[data-view]');
      for (var i = 0; i < vBtns.length; i++) {
        vBtns[i].classList.toggle('active', vBtns[i].getAttribute('data-view') === mode);
      }
      document.getElementById('lhLeafletMap').classList.toggle('hidden', mode !== 'leaflet2d');
      document.getElementById('lhIso3dWrap').classList.toggle('hidden', mode !== 'iso3d');
      document.getElementById('lhGoogle3dWrap').classList.toggle('hidden', mode !== 'google3d');

      if (mode === 'leaflet2d') {
        map.invalidateSize();
      } else if (mode === 'iso3d') {
        drawIsometric3dTwin();
      } else if (mode === 'google3d') {
        initGooglePhotorealistic3d();
      }
    }

    var viewBtns = document.querySelectorAll('.lh-pill[data-view]');
    for (var v = 0; v < viewBtns.length; v++) {
      viewBtns[v].addEventListener('click', function () {
        activateViewport(this.getAttribute('data-view'));
      });
    }

    var imgBtns = document.querySelectorAll('.lh-pill[data-img]');
    for (var b = 0; b < imgBtns.length; b++) {
      imgBtns[b].addEventListener('click', function () {
        var mode = this.getAttribute('data-img');
        for (var j = 0; j < imgBtns.length; j++) {
          imgBtns[j].classList.remove('active');
        }
        this.classList.add('active');
        map.removeLayer(ovTrueColor);
        map.removeLayer(ovCir);
        map.removeLayer(ovChm);
        if (mode === 'truecolor') ovTrueColor.addTo(map);
        else if (mode === 'cir') ovCir.addTo(map);
        else if (mode === 'chm') ovChm.addTo(map);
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

    // Tabs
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

    // Session Keys Save / Clear
    var gmpInput = document.getElementById('lhInputGmpKey');
    var gemInput = document.getElementById('lhInputGeminiKey');
    var statusBadge = document.getElementById('lhKeyStatusBadge');

    function refreshKeyUi() {
      if (gmpInput && gmpKey) gmpInput.value = gmpKey;
      if (gemInput && geminiKey) gemInput.value = geminiKey;
      if (statusBadge) {
        var parts = [];
        if (gmpKey) parts.push('Google Maps Live');
        if (geminiKey) parts.push('Gemini 4 Hydrogen Live');
        statusBadge.textContent = parts.length ? ('✓ ' + parts.join(' + ')) : 'Mode: Local 0.60m + 3D Twin Active';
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
        if (gmpKey && selectedCrown) {
          aimStreetViewAtCrown(selectedCrown);
          queryGoogleSolarForCoord(selectedCrown.lat, selectedCrown.lng, selectedCrown.lotId);
        }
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
    if (btnRunGem) {
      btnRunGem.addEventListener('click', runGeminiVisionClassification);
    }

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
    render2dLayers();
    populateLotsTable();
    renderStemsChart();
    if (selectedCrown) updateInspectorFromCrown(selectedCrown);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initPilot);
  } else {
    initPilot();
  }
})();
