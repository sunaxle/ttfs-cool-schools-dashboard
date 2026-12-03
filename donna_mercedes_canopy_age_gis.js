/**
 * Donna & Mercedes Parcel-Level (1m) Canopy, Neighborhood Age & Geodesign GIS Controller
 * Standalone Research & Civic Geodesign Application (donna_mercedes_canopy_age_gis.js)
 *
 * Renders 22,467 Zero-PII Hidalgo County Parcels, 621 300m Grids, 64 Block Groups,
 * 1m Canopy Height & Winter Storm Uri Freeze PNG Overlays, USDA SSURGO Soils,
 * HCID #1/#9 Canals & Resacas, Power Corridors, 500m School Walksheds, and the
 * Steinitz 6-Stage Geodesign Cool Lot Simulator.
 *
 * Strict ES6 IIFE • Zero Student/Resident PII • Offline/Online Ready
 */

(function () {
  'use strict';

  var DATA = window.DONNA_MERCEDES_CANOPY_AGE || null;
  var CTX = window.DONNA_MERCEDES_CONTEXT_LAYERS || null;
  var DONNA_PARCELS = window.DONNA_PARCELS_1M || null;
  var MERCEDES_PARCELS = window.MERCEDES_PARCELS_1M || null;

  var REF_YEAR = 2026;

  var TYPOLOGY_COLORS = {
    T1: '#15803D', // Mature Canopy Haven
    T2: '#F59E0B', // New-Build Bare Lot / Young Sapling Lag
    T3: '#DC2626', // Chronic Canopy Gap / Ordinance-Missed
    T4: '#0284C7', // Young Greened Lot / Early Greening Outlier
    T5: '#64748B'  // Moderate Transitional
  };

  var TYPOLOGY_NAMES_LOT = {
    T1: 'Mature Shaded Lot (30+ yr, ≥15% canopy)',
    T2: 'New-Build Bare Lot (<12 yr, <6% canopy)',
    T3: 'Chronic Unshaded Lot (20+ yr, <6% canopy)',
    T4: 'Young Greened Lot (<20 yr, ≥12% canopy)',
    T5: 'Moderate Canopy Lot'
  };

  var LU_LABELS = {
    A1: 'Single-Family Residential (A1)',
    A2: 'Manufactured / Mobile Home (A2)',
    B: 'Multifamily Residential (B)',
    C1: 'Platted Vacant Residential Lot (C1)',
    E1: 'Rural Homestead Residence (E1)',
    E2: 'Rural Residential Tract (E2)',
    F1: 'Commercial / Retail Parcel (F1)',
    X: 'Civic / School / Exempt Parcel (X)'
  };

  // Curated Subdivision Rollup (from parcel_1m_summary_stats.json, >=30 lots)
  var FEATURED_SUBDIVISIONS = [
    { city: 'Donna', name: 'BAR UT', lots: 72, yr: 1981, can: 32.76, fCan: 47.91, hMax: 8.23, dUri: -4.23, group: 'Haven' },
    { city: 'Mercedes', name: 'EASTLAND PARK ORCHARD', lots: 30, yr: 1986, can: 29.94, fCan: 36.58, hMax: 10.17, dUri: -6.63, group: 'Haven' },
    { city: 'Donna', name: 'DONNA HEIGHTS', lots: 79, yr: 1993, can: 29.55, fCan: 33.72, hMax: 9.65, dUri: 3.66, group: 'Haven' },
    { city: 'Donna', name: 'LUNAR HEIGHTS', lots: 166, yr: 1989, can: 27.98, fCan: 36.98, hMax: 9.10, dUri: 3.99, group: 'Haven' },
    { city: 'Donna', name: 'VILLA DONNA UT', lots: 81, yr: 1995, can: 26.78, fCan: 28.97, hMax: 7.32, dUri: 4.18, group: 'Haven' },
    { city: 'Donna', name: 'BOYCE', lots: 62, yr: 1982, can: 26.32, fCan: 31.05, hMax: 7.78, dUri: 5.17, group: 'Haven' },
    { city: 'Mercedes', name: 'ORIGINAL TOWNSITE MERCEDES', lots: 842, yr: 1978, can: 15.84, fCan: 25.40, hMax: 7.45, dUri: -3.82, group: 'Haven' },
    { city: 'Donna', name: 'EL ENCANTADO', lots: 562, yr: 2025, can: 0.06, fCan: 0.05, hMax: 0.10, dUri: -0.08, group: 'Bare' },
    { city: 'Donna', name: 'SANTA ISABELLA', lots: 135, yr: 2023, can: 0.04, fCan: 0.02, hMax: 0.02, dUri: -3.71, group: 'Bare' },
    { city: 'Donna', name: 'SALAMANCA', lots: 119, yr: 2024, can: 0.08, fCan: 0.08, hMax: 0.12, dUri: 0.03, group: 'Bare' },
    { city: 'Donna', name: 'CANTERA HERMOSA', lots: 97, yr: 2025, can: 0.01, fCan: 0.05, hMax: 0.16, dUri: -0.01, group: 'Bare' },
    { city: 'Donna', name: 'WHALEN SPRINGS', lots: 90, yr: 2021, can: 0.07, fCan: 0.05, hMax: 0.49, dUri: -0.02, group: 'Bare' },
    { city: 'Donna', name: 'VITTORIA', lots: 79, yr: 2025, can: 0.00, fCan: 0.00, hMax: 0.10, dUri: 0.00, group: 'Bare' },
    { city: 'Mercedes', name: 'VALLEY RANCH ESTATES', lots: 186, yr: 2019, can: 0.94, fCan: 1.18, hMax: 1.45, dUri: -0.42, group: 'Bare' }
  ];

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

  function getHeightColor(hMeters) {
    var h = Number(hMeters) || 0;
    if (h >= 10) return '#064E3B';
    if (h >= 7) return '#15803D';
    if (h >= 4) return '#65A30D';
    if (h >= 2) return '#FACC15';
    return '#EF4444';
  }

  function getFreezeColor(deltaPp) {
    var d = Number(deltaPp) || 0;
    if (d <= -8) return '#991B1B';
    if (d <= -3) return '#EF4444';
    if (d < 3) return '#94A3B8';
    if (d < 8) return '#22C55E';
    return '#15803D';
  }

  function getImpGrowthColor(props) {
    var delta = (Number(props.imperviousPct) || 0) - (Number(props.imp2001Pct !== undefined ? props.imp2001Pct : props.impervious2001Pct) || 0);
    if (delta >= 20) return '#B91C1C';
    if (delta >= 10) return '#EA580C';
    if (delta >= 4) return '#F59E0B';
    return '#475569';
  }

  function describeOrdinanceRegime(props, isParcel) {
    if (isParcel) {
      var city = props._city || 'Donna';
      if (!props.inCity) {
        return 'Unincorporated Hidalgo Co. / ETJ (0 Lot Trees; Ch. 232 MSR Only)';
      }
      if (city === 'Mercedes') {
        return 'Mercedes Corporate Limits — Ord. No. 99-24 (District A Single-Family Exempt)';
      }
      return 'Donna Corporate Limits — R-1 Zoning (0 Single-Family Lot Trees Mandated)';
    }
    var jur = String(props.jurisdiction || '');
    var cArea = String(props.cityStudyArea || '');
    if (!props.inCityLimits || jur.indexOf('Unincorporated') !== -1) {
      return 'Unincorporated Hidalgo Co. / ETJ (0 Lot Trees; Ch. 232 MSR Only)';
    }
    if (cArea === 'Mercedes') {
      return 'Mercedes City Limits — Ord. No. 99-24 (District A Single-Family Exempt)';
    }
    return 'Donna City Limits — R-1 Zoning (0 Single-Family Lot Trees Mandated)';
  }

  // Merge Donna & Mercedes parcels once with pre-resolved subdivision string & city tag
  function buildCombinedParcels() {
    var combined = [];
    if (DONNA_PARCELS && Array.isArray(DONNA_PARCELS.features)) {
      var dSubs = DONNA_PARCELS.subdivisions || [];
      for (var i = 0; i < DONNA_PARCELS.features.length; i++) {
        var f = DONNA_PARCELS.features[i];
        if (f && f.properties) {
          f.properties._city = 'Donna';
          f.properties._subName = dSubs[f.properties.sub] || 'UNPLATTED / MINOR PLAT';
          combined.push(f);
        }
      }
    }
    if (MERCEDES_PARCELS && Array.isArray(MERCEDES_PARCELS.features)) {
      var mSubs = MERCEDES_PARCELS.subdivisions || [];
      for (var j = 0; j < MERCEDES_PARCELS.features.length; j++) {
        var fm = MERCEDES_PARCELS.features[j];
        if (fm && fm.properties) {
          fm.properties._city = 'Mercedes';
          fm.properties._subName = mSubs[fm.properties.sub] || 'UNPLATTED / MINOR PLAT';
          combined.push(fm);
        }
      }
    }
    return combined;
  }

  function initApp() {
    if (!DATA) return;

    var allParcels = buildCombinedParcels();
    var hasParcels = allParcels.length > 0;

    var activeLayerMode = 'typology'; // typology | age | canopy | height | freeze | imp_growth
    var activeScale = hasParcels ? 'parcels' : 'grid'; // parcels (22,467) | grid (621) | bg (64)
    var activeBasemap = 'hybrid';
    var searchTerm = '';

    // Geodesign Simulator State
    var simState = {
      newTreesPerLot: 1,
      retrofitPct: 50,
      horizonYrs: 15,
      soilMode: 3, // 1 = 0.52x compacted, 2 = 0.76x standard, 3 = 0.93x ripped Cool Lot
      previewOnMap: false
    };

    var mapEl = document.getElementById('dmLeafletMap');
    if (!mapEl || typeof window.L === 'undefined') return;

    var L = window.L;
    var map = L.map('dmLeafletMap', {
      center: [26.168, -97.988],
      zoom: 12,
      preferCanvas: true,
      zoomControl: true
    });

    var sharedCanvasRenderer = L.canvas({ padding: 0.5 });

    var esriImagery = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 19, attribution: 'Esri, USDA NAIP, USGS, TxGIO' }
    );
    var esriLabels = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 19 }
    );
    var esriLight = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
      { maxZoom: 19, attribution: 'Esri, HERE, Census' }
    );

    esriImagery.addTo(map);
    esriLabels.addTo(map);

    // Layer Groups (ordered bottom to top)
    var soilsGroup = L.layerGroup();
    var rasterLstGroup = L.layerGroup();
    var rasterCanopyGroup = L.layerGroup();
    var rasterFreezeGroup = L.layerGroup();
    var thematicLayerGroup = L.layerGroup().addTo(map);
    var waterwaysGroup = L.layerGroup().addTo(map);
    var powerGroup = L.layerGroup();
    var walkshedsGroup = L.layerGroup().addTo(map);
    var cityBoundsGroup = L.layerGroup().addTo(map);
    var coloniaBoundsGroup = L.layerGroup().addTo(map);
    var schoolsGroup = L.layerGroup().addTo(map);

    // Compute per-tree crown sq ft at horizon & soil multiplier (calibrated to i-Tree Eco v6.0 RGV native mix)
    function singleTreeCrownSqFt() {
      var soilMult = simState.soilMode === 3 ? 0.93 : (simState.soilMode === 2 ? 0.76 : 0.52);
      // Ideal mature crown diameter ~26 ft at yr 30 (~530 sq ft), logistic curve across 5..30 yrs
      var h = simState.horizonYrs;
      var ageFactor = h <= 5 ? 0.18 : h <= 10 ? 0.42 : h <= 15 ? 0.68 : h <= 20 ? 0.84 : h <= 25 ? 0.94 : 1.0;
      return 540 * ageFactor * soilMult;
    }

    function simulatedLotCanopy(p) {
      var baseCan = Number(p.can) || 0;
      if (!simState.previewOnMap) return baseCan;
      var sqft = Math.max(3500, Number(p.sqft) || 7500);
      var crownSqFt = singleTreeCrownSqFt();
      var addedTrees = 0;
      if (p.typ === 'T2' && simState.newTreesPerLot > 0) {
        addedTrees = simState.newTreesPerLot;
      } else if (p.typ === 'T3' && simState.retrofitPct > 0) {
        // Deterministic hash on anonymized lot ID so exact subset of T3 lots lights up consistently
        var idNum = parseInt(String(p.id || '0').replace(/\D+/g, ''), 10) || 0;
        if ((idNum % 100) < simState.retrofitPct) {
          addedTrees = Math.max(1, simState.newTreesPerLot || 1);
        }
      }
      if (addedTrees <= 0) return baseCan;
      var addedPct = (addedTrees * crownSqFt / sqft) * 100;
      return Math.min(48, baseCan + addedPct);
    }

    function initImageOverlays() {
      var donnaBounds = [[26.135, -98.095], [26.228, -98.018]];
      var mercedesBounds = [[26.122, -97.948], [26.190, -97.876]];
      var regionalBounds = [[26.075, -98.125], [26.265, -97.855]];

      L.imageOverlay(
        'subprojects/donna_mercedes_canopy_age_gis/data/overlays/donna_mercedes_landsat_summer_lst.png',
        regionalBounds,
        { opacity: 0.72, interactive: false }
      ).addTo(rasterLstGroup);

      L.imageOverlay(
        'subprojects/donna_mercedes_canopy_age_gis/data/overlays/donna_1m_canopy_height.png',
        donnaBounds,
        { opacity: 0.82, interactive: false }
      ).addTo(rasterCanopyGroup);

      L.imageOverlay(
        'subprojects/donna_mercedes_canopy_age_gis/data/overlays/mercedes_1m_canopy_height.png',
        mercedesBounds,
        { opacity: 0.82, interactive: false }
      ).addTo(rasterCanopyGroup);

      L.imageOverlay(
        'subprojects/donna_mercedes_canopy_age_gis/data/overlays/donna_uri_freeze_delta.png',
        donnaBounds,
        { opacity: 0.84, interactive: false }
      ).addTo(rasterFreezeGroup);

      L.imageOverlay(
        'subprojects/donna_mercedes_canopy_age_gis/data/overlays/mercedes_uri_freeze_delta.png',
        mercedesBounds,
        { opacity: 0.84, interactive: false }
      ).addTo(rasterFreezeGroup);
    }

    function renderContextLayers() {
      soilsGroup.clearLayers();
      waterwaysGroup.clearLayers();
      powerGroup.clearLayers();
      walkshedsGroup.clearLayers();

      if (!CTX) return;

      // 1. USDA NRCS SSURGO Soils
      if (CTX.soils && CTX.soils.features) {
        L.geoJSON(CTX.soils, {
          renderer: sharedCanvasRenderer,
          style: function (feat) {
            var p = feat.properties || {};
            var col = '#D97706';
            if (p.salineZoneFlag) col = '#BE123C';
            else if ((Number(p.clayPct) || 0) >= 42) col = '#7C3AED';
            else if ((Number(p.calicheDepthCm) || 999) <= 80) col = '#CA8A04';
            else col = '#0D9488';
            return {
              color: col,
              weight: 1.1,
              fillColor: col,
              fillOpacity: 0.24
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties || {};
            var calStr = p.calicheDepthCm ? (p.calicheDepthCm + ' cm (' + p.calicheHorizonType + ')') : 'None within 150 cm';
            layer.bindPopup([
              '<div style="font-size:12px; line-height:1.45; min-width:240px;">',
              '  <strong style="color:#0C2340; font-size:13px;">🪨 USDA SSURGO Soil: ' + (p.muname || p.soilSeries) + '</strong><br/>',
              '  <span style="font-weight:700; color:#1B4D3E;">Series: ' + p.soilSeries + ' (Map Unit ' + p.musym + ')</span>',
              '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
              '  <strong>Soil pH:</strong> ' + (p.soilPh !== null ? p.soilPh : 'N/A') + ' — ' + (p.chlorosisRisk || '') + '<br/>',
              '  <strong>Salinity (ECe):</strong> ' + (p.salinityEc !== null ? p.salinityEc + ' dS/m' : 'N/A') + '<br/>',
              '  <strong>Clay Content:</strong> ' + (p.clayPct !== null ? p.clayPct + '%' : 'N/A') + '<br/>',
              '  <strong>Caliche / Calcic Depth:</strong> ' + calStr + '<br/>',
              '  <strong>Best Native Trees:</strong> <span style="color:#14532D; font-weight:700;">' + (p.recommendedSpecies || '') + '</span><br/>',
              '  <span style="font-size:11px; color:#475569;"><strong>Planting Spec:</strong> ' + (p.calicheSubsoilingNote || '') + '</span>',
              '</div>'
            ].join(''));
          }
        }).addTo(soilsGroup);
      }

      // 2. HCID #1 / #9 Irrigation Canals, Resacas & HCDD1 Drainage
      if (CTX.waterways && CTX.waterways.features) {
        L.geoJSON(CTX.waterways, {
          renderer: sharedCanvasRenderer,
          style: function (feat) {
            var p = feat.properties || {};
            var hc = String(p.hydrologyClass || '');
            var isResaca = hc.indexOf('Resaca') !== -1 || hc.indexOf('Arroyo') !== -1 || hc.indexOf('Lake') !== -1;
            var isCanal = hc.indexOf('Canal') !== -1 || hc.indexOf('Irrigation') !== -1;
            return {
              color: isResaca ? '#0284C7' : isCanal ? '#06B6D4' : '#38BDF8',
              weight: isResaca ? 3.0 : isCanal ? 2.1 : 1.4,
              dashArray: isResaca || isCanal ? null : '4 3',
              fillColor: '#0284C7',
              fillOpacity: 0.25
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties || {};
            layer.bindPopup([
              '<div style="font-size:12px; line-height:1.45; min-width:225px;">',
              '  <strong style="color:#0369A1; font-size:13px;">🌊 ' + (p.name || p.hydrologyClass || 'Mid-Valley Waterway') + '</strong><br/>',
              '  <strong>Class:</strong> ' + (p.hydrologyClass || 'Canal / Resaca') + '<br/>',
              '  <strong>District / Steward:</strong> ' + (p.managingEntity || 'HCID / HCDD1') + '<br/>',
              '  <strong>Reach Length:</strong> ' + Number(p.lengthMiles || 0).toFixed(2) + ' mi<br/>',
              '  <span style="font-size:11.5px; color:#1E293B;">' + (p.seepageVigorNote || 'Subsurface freshwater seepage boosts adjacent tree crown vigor.') + '</span>',
              '</div>'
            ].join(''));
          }
        }).addTo(waterwaysGroup);
      }

      // 3. Overhead Power Corridors (AEP Texas / Magic Valley Electric Co-op)
      if (CTX.powerLines && CTX.powerLines.features) {
        L.geoJSON(CTX.powerLines, {
          renderer: sharedCanvasRenderer,
          style: function () {
            return {
              color: '#FACC15',
              weight: 2.8,
              dashArray: '6 4',
              opacity: 0.95
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties || {};
            layer.bindPopup([
              '<div style="font-size:12px; line-height:1.45; min-width:225px;">',
              '  <strong style="color:#854D0E; font-size:13px;">⚡ Overhead Utility Corridor</strong><br/>',
              '  <strong>Operator:</strong> ' + (p.operator || 'AEP Texas / Magic Valley Electric Co-op') + '<br/>',
              '  <strong>Corridor Class:</strong> ' + (p.corridorClass || 'Transmission / Distribution') + '<br/>',
              '  <strong>Max Tree Height Rule:</strong> ≤' + (p.maxMatureTreeHeightFt || 25) + ' ft mature height within 15 ft lateral zone<br/>',
              '  <strong>Approved Utility-Safe Natives:</strong> <span style="color:#14532D; font-weight:700;">' + (p.utilityCompatibleSpecies || 'Texas Ebony, Anacua, Mexican Olive') + '</span>',
              '</div>'
            ].join(''));
          }
        }).addTo(powerGroup);
      }

      // 4. 500m Pediatric Safe-Routes-to-School Walksheds (14 Cool Schools)
      if (CTX.schoolWalksheds500m && CTX.schoolWalksheds500m.features) {
        L.geoJSON(CTX.schoolWalksheds500m, {
          renderer: sharedCanvasRenderer,
          style: function (feat) {
            var p = feat.properties || {};
            var isMisd = p.district === 'Mercedes ISD';
            return {
              color: isMisd ? '#38BDF8' : '#FB923C',
              weight: 2.0,
              dashArray: '5 4',
              fillColor: isMisd ? '#38BDF8' : '#FB923C',
              fillOpacity: 0.08
            };
          },
          onEachFeature: function (feat, layer) {
            var p = feat.properties || {};
            layer.bindPopup([
              '<div style="font-size:12px; line-height:1.45; min-width:240px;">',
              '  <strong style="color:#0C2340; font-size:13px;">🚶 500m Walkshed: ' + p.campus + '</strong><br/>',
              '  <span style="font-weight:700; color:#475569;">' + p.district + ' (~6-min pediatric walk zone)</span>',
              '  <hr style="margin:5px 0; border:none; border-top:1px solid #CBD5E1;"/>',
              '  <strong>Schoolyard Baseline Canopy:</strong> ' + p.campusBaselineCanopyPct + '%<br/>',
              '  <strong>500m Neighborhood Walkshed Canopy:</strong> <strong>' + p.surroundingResidentialCanopyPct + '%</strong><br/>',
              '  <strong>Chronic Gap Share in Walkshed:</strong> ' + p.chronicGapAreaSharePct + '% (' + p.safeRoutesPriorityTier + ')<br/>',
              '  <strong>Dominant Soil:</strong> ' + (p.dominantSoilSeries || 'Hidalgo/Raymondville') + ' (pH ' + (p.walkshedSoilPh || 8.2) + ')<br/>',
              '  <strong>Recommended Walk-Home Trees:</strong> <span style="color:#14532D; font-weight:700;">' + (p.recommendedWalkshedSpecies || '') + '</span>',
              '</div>'
            ].join(''));
          }
        }).addTo(walkshedsGroup);
      }
    }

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
              weight: isFocal ? 2.5 : 1.2,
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
              weight: 1.7,
              dashArray: '5 4',
              fillColor: '#F43F5E',
              fillOpacity: 0.03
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
          '<div style="font-size:12.5px; line-height:1.45; min-width:215px;">',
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

    function updateInspectorParcel(p) {
      var titleEl = document.getElementById('dmInspTitle');
      var subEl = document.getElementById('dmInspSub');
      var ageEl = document.getElementById('dmInspAge');
      var canEl = document.getElementById('dmInspCanopy');
      var thirdLbl = document.getElementById('dmInspThirdLbl');
      var impEl = document.getElementById('dmInspImp');
      var typEl = document.getElementById('dmInspTypology');

      if (!p) return;
      var ageYrs = Math.max(0, REF_YEAR - (Number(p.yr) || 2000));
      var effCan = simulatedLotCanopy(p);
      var dStr = (Number(p.dUri) >= 0 ? '+' : '') + Number(p.dUri || 0).toFixed(1) + ' pp';

      if (titleEl) {
        titleEl.textContent = 'Lot ' + p.id + ' — ' + p._subName + ' (' + p._city + ')';
      }
      if (subEl) {
        subEl.textContent = (LU_LABELS[p.lu] || p.lu) + ' • ' + Number(p.sqft || 0).toLocaleString() + ' sq ft • ' + describeOrdinanceRegime(p, true);
      }
      if (ageEl) {
        ageEl.textContent = p.yr + ' (' + ageYrs + 'y' + (p.yrSrc === 'imputed' ? '*' : '') + ')';
      }
      if (canEl) {
        canEl.textContent = effCan.toFixed(1) + '%' + (simState.previewOnMap && effCan > p.can ? ' (Sim)' : '');
      }
      if (thirdLbl) {
        thirdLbl.textContent = 'Front / Max H';
      }
      if (impEl) {
        impEl.textContent = Number(p.fCan || 0).toFixed(1) + '% / ' + Number(p.hMax || 0).toFixed(1) + 'm';
      }
      if (typEl) {
        typEl.textContent = p.typ + ' • Uri ' + dStr;
      }
    }

    function updateInspectorGrid(props, isBg) {
      var titleEl = document.getElementById('dmInspTitle');
      var subEl = document.getElementById('dmInspSub');
      var ageEl = document.getElementById('dmInspAge');
      var canEl = document.getElementById('dmInspCanopy');
      var thirdLbl = document.getElementById('dmInspThirdLbl');
      var impEl = document.getElementById('dmInspImp');
      var typEl = document.getElementById('dmInspTypology');

      if (!props) return;
      var idLabel = isBg ? ('Block Group ' + props.GEOID) : ('Grid ' + props.cellId);
      var nhood = props.neighborhoodLabel || props.cityStudyArea;
      if (titleEl) {
        titleEl.textContent = idLabel + ' — ' + nhood + ' (' + props.cityStudyArea + ')';
      }
      if (subEl) {
        subEl.textContent = describeOrdinanceRegime(props, false);
      }
      if (ageEl) {
        ageEl.textContent = '~' + Math.round(props.effectiveYearBuilt) + ' (' + Number(props.buildingAgeYears).toFixed(1) + 'y)';
      }
      if (canEl) {
        canEl.textContent = Number(props.canopyPct).toFixed(1) + '%';
      }
      if (thirdLbl) {
        thirdLbl.textContent = 'Impervious';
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

      var isParcel = activeScale === 'parcels';
      var html = '';
      if (activeLayerMode === 'typology') {
        html = [
          '<h4>🔍 ' + (isParcel ? 'Lot Age × 1m Canopy Typology' : 'Grid Age × Canopy Typology') + '</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#15803D;"></span>T1: Mature Haven (≥30y, ≥15% shade)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#DC2626;"></span>T3: Chronic Gap (≥20y, &lt;6% shade)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F59E0B;"></span>T2: New-Build Bare Lot (&lt;12y, &lt;6%)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#0284C7;"></span>T4: Young Greened (&lt;20y, ≥12%)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#64748B;"></span>T5: Moderate Canopy</div>'
        ].join('');
      } else if (activeLayerMode === 'age') {
        html = [
          '<h4>🏗️ Construction &amp; Ordinance Era</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#581C87;"></span>Pre-1991 Legacy Core (35+ yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#1D4ED8;"></span>1991–2001 Boom Cohort (25–35 yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#0D9488;"></span>2001–2014 Post-Ord 99-24 (12–25 yrs)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F97316;"></span>2014–2026 New Subdivisions (&lt;12 yrs)</div>'
        ].join('');
      } else if (activeLayerMode === 'canopy') {
        html = [
          '<h4>🌳 1m Woody Tree Canopy Cover (%)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#14532D;"></span>20%+ Lush Mature Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#16A34A;"></span>14% – 20% Healthy Lot Canopy</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#65A30D;"></span>9% – 14% Moderate Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#FBBF24;"></span>5% – 9% Sparse Canopy</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#DC2626;"></span>&lt;5% Bare / Unshaded Lot</div>'
        ].join('');
      } else if (activeLayerMode === 'height') {
        html = [
          '<h4>🌲 1m Max 3D Tree Height (Meta/LiDAR)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#064E3B;"></span>10m+ Heritage Towering Crown (33+ ft)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#15803D;"></span>7m – 10m Mature Shade Tree (23–33 ft)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#65A30D;"></span>4m – 7m Medium Canopy (13–23 ft)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#FACC15;"></span>2m – 4m Young Sapling / Shrub</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#EF4444;"></span>&lt;2m Treeless Turf / Pad</div>'
        ].join('');
      } else if (activeLayerMode === 'freeze') {
        html = [
          '<h4>❄️ Winter Storm Uri Δ (2020→2024 NAIP)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#991B1B;"></span>≤ -8 pp Severe Freeze Dieback</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#EF4444;"></span>-8 to -3 pp Notable Crown Loss</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#94A3B8;"></span>-3 to +3 pp Stable Canopy</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#22C55E;"></span>+3 to +8 pp Crown Growth</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#15803D;"></span>+8 pp+ Vigorous Native Expansion</div>'
        ].join('');
      } else if (activeLayerMode === 'lst_f') {
        html = [
          '<h4>🌡️ Peak Summer Surface Temp (Landsat 8/9)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#991B1B;"></span>118 °F+ Extreme Heat Island</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#EA580C;"></span>115 – 118 °F High Solar Heat</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F59E0B;"></span>112 – 115 °F Warm Residential</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#38BDF8;"></span>&lt;112 °F Tree/Canal Cooled Zone</div>'
        ].join('');
      } else if (activeLayerMode === 'equity') {
        html = [
          '<h4>👨‍👩‍👧 Census Heat-Equity Priority (64 BGs)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#991B1B;"></span>65+ Tier 1 Priority (High Kids/Pov/Heat)</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#EA580C;"></span>52 – 65 High Priority Block Group</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#F59E0B;"></span>40 – 52 Moderate Need</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#15803D;"></span>&lt;40 Lower Vulnerability / Shaded</div>'
        ].join('');
      } else if (isParcel) {
        html = [
          '<h4>🏡 Front-Yard Street-Zone Canopy (%)</h4>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#14532D;"></span>20%+ Shaded Sidewalk / Front Yard</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#16A34A;"></span>14% – 20% Good Street Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#65A30D;"></span>9% – 14% Partial Front Shade</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#FBBF24;"></span>5% – 9% Minimal Front Tree</div>',
          '<div class="dm-legend-item"><span class="dm-swatch" style="background:#DC2626;"></span>&lt;5% Treeless Front Yard</div>'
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

    function pickParcelFillColor(p) {
      var effCan = simulatedLotCanopy(p);
      var ageYrs = Math.max(0, REF_YEAR - (Number(p.yr) || 2000));
      if (activeLayerMode === 'typology') {
        if (simState.previewOnMap && effCan >= 12 && (p.typ === 'T2' || p.typ === 'T3')) {
          return ageYrs >= 25 ? '#15803D' : '#0284C7';
        }
        return TYPOLOGY_COLORS[p.typ] || '#64748B';
      }
      if (activeLayerMode === 'age') {
        return getAgeColor(ageYrs);
      }
      if (activeLayerMode === 'canopy') {
        return getCanopyColor(effCan);
      }
      if (activeLayerMode === 'height') {
        return getHeightColor(p.hMax);
      }
      if (activeLayerMode === 'freeze') {
        return getFreezeColor(p.dUri);
      }
      return getCanopyColor(p.fCan);
    }

    function pickGridFillColor(props) {
      if (activeLayerMode === 'typology') {
        return TYPOLOGY_COLORS[props.typologyCode] || '#64748B';
      }
      if (activeLayerMode === 'age') {
        return getAgeColor(props.buildingAgeYears);
      }
      if (activeLayerMode === 'canopy') {
        return getCanopyColor(props.canopyPct);
      }
      if (activeLayerMode === 'height') {
        // Estimate mean crown height proxy at grid scale from canopy %
        var estH = (Number(props.canopyPct) || 0) * 0.45;
        return getHeightColor(estH);
      }
      if (activeLayerMode === 'freeze') {
        var estD = props.cityStudyArea === 'Mercedes' ? -2.9 : 0.7;
        return getFreezeColor(estD);
      }
      if (activeLayerMode === 'lst_f') {
        var tf = Number(props.summerLandSurfaceTempF) || 114;
        return tf >= 118 ? '#991B1B' : (tf >= 115 ? '#EA580C' : (tf >= 112 ? '#F59E0B' : '#38BDF8'));
      }
      if (activeLayerMode === 'equity') {
        var eq = Number(props.heatEquityPriorityScore) || 48;
        return eq >= 65 ? '#991B1B' : (eq >= 52 ? '#EA580C' : (eq >= 40 ? '#F59E0B' : '#15803D'));
      }
      return getImpGrowthColor(props);
    }

    function renderThematicLayer() {
      thematicLayerGroup.clearLayers();

      if (activeScale === 'parcels' && hasParcels) {
        var z = map.getZoom();
        var strokeW = z >= 16 ? 0.9 : z >= 14 ? 0.45 : 0.18;
        var strokeCol = z >= 15 ? 'rgba(15, 23, 42, 0.65)' : 'rgba(15, 23, 42, 0.25)';

        var filteredLots = allParcels;
        if (searchTerm) {
          filteredLots = allParcels.filter(function (f) {
            var p = f.properties || {};
            var hay = (p.id + ' ' + p._subName + ' ' + p._city + ' ' + p.lu + ' ' + p.typ).toLowerCase();
            return hay.indexOf(searchTerm) !== -1;
          });
        }

        L.geoJSON(
          { type: 'FeatureCollection', features: filteredLots },
          {
            renderer: sharedCanvasRenderer,
            style: function (feat) {
              var p = feat.properties || {};
              return {
                fillColor: pickParcelFillColor(p),
                fillOpacity: activeBasemap === 'hybrid' ? 0.68 : 0.78,
                color: strokeCol,
                weight: strokeW
              };
            },
            onEachFeature: function (feat, layer) {
              var p = feat.properties || {};
              layer.on('click', function (ev) {
                updateInspectorParcel(p);
                var ageYrs = Math.max(0, REF_YEAR - (Number(p.yr) || 2000));
                var effCan = simulatedLotCanopy(p);
                var dStr = (Number(p.dUri) >= 0 ? '+' : '') + Number(p.dUri || 0).toFixed(1) + ' pp';
                var pt = (ev && ev.latlng) ? ev.latlng : (layer.getBounds ? layer.getBounds().getCenter() : { lat: 26.170, lng: -98.052 });
                var svUrl = 'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=' + pt.lat.toFixed(6) + ',' + pt.lng.toFixed(6) + '&pitch=5&fov=70';
                var popHtml = [
                  '<div style="font-size:12.5px; line-height:1.45; min-width:250px;">',
                  '  <strong style="color:#0C2340; font-size:13.5px;">🏠 Zero-PII Parcel ' + p.id + ' (' + p._city + ')</strong><br/>',
                  '  <span style="font-weight:700; color:#1B4D3E;">Subdivision: ' + p._subName + '</span>',
                  '  <hr style="margin:6px 0; border:none; border-top:1px solid #CBD5E1;"/>',
                  '  <strong>Land Use &amp; Area:</strong> ' + (LU_LABELS[p.lu] || p.lu) + ' (' + Number(p.sqft || 0).toLocaleString() + ' sq ft)<br/>',
                  '  <strong>Build Year:</strong> ' + p.yr + ' (' + ageYrs + ' yrs old; ' + (p.yrSrc === 'cad' ? 'Exact CAD' : 'Subdivision Imputed') + ')<br/>',
                  '  <strong>1m Lot Tree Canopy (2024):</strong> <strong>' + Number(p.can || 0).toFixed(1) + '%</strong>' + (simState.previewOnMap && effCan > p.can ? ' &rarr; <strong style="color:#15803D;">' + effCan.toFixed(1) + '% (Sim)</strong>' : '') + '<br/>',
                  '  <strong>Front-Yard Street Shade:</strong> <strong>' + Number(p.fCan || 0).toFixed(1) + '%</strong><br/>',
                  '  <strong>Max 3D Tree Height (1m CHM):</strong> ' + Number(p.hMax || 0).toFixed(1) + ' m (' + Math.round((Number(p.hMax) || 0) * 3.28084) + ' ft)<br/>',
                  '  <strong>Winter Storm Uri Δ (2020→24):</strong> <span style="font-weight:700; color:' + (p.dUri <= -3 ? '#B91C1C' : p.dUri >= 3 ? '#15803D' : '#475569') + ';">' + dStr + '</span><br/>',
                  '  <strong>Lot Typology:</strong> ' + (TYPOLOGY_NAMES_LOT[p.typ] || p.typ) + '<br/>',
                  '  <strong>Ordinance Regime:</strong> <span style="color:#9A3412;">' + describeOrdinanceRegime(p, true) + '</span><br/>',
                  '  <a href="' + svUrl + '" target="_blank" rel="noopener" style="display:inline-block; margin-top:7px; padding:4px 9px; background:#0C2340; color:#FFFFFF; border-radius:6px; font-weight:700; font-size:11.5px; text-decoration:none;">🚐 Open Walk/Drive Street View (2008–2025) &nearr;</a>',
                  '</div>'
                ].join('');
                layer.bindPopup(popHtml).openPopup();
              });
            }
          }
        ).addTo(thematicLayerGroup);

        renderLegend();
        return;
      }

      // 300m Grid (621) or Census Block Groups (64)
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
          renderer: sharedCanvasRenderer,
          style: function (feat) {
            var p = feat.properties || {};
            var fill = pickGridFillColor(p);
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
              updateInspectorGrid(p, isBg);
            });
            layer.on('mouseout', function () {
              layer.setStyle({
                weight: isBg ? 1.4 : 0.6,
                color: isBg ? '#0F172A' : 'rgba(15, 23, 42, 0.35)',
                fillOpacity: activeBasemap === 'hybrid' ? 0.62 : 0.72
              });
            });
            layer.on('click', function () {
              updateInspectorGrid(p, isBg);
            });

            var idStr = isBg ? ('Block Group ' + p.GEOID) : ('300m Grid ' + p.cellId);
            var ordStr = describeOrdinanceRegime(p, false);
            var censusExtra = '';
            if (isBg && p.totalPop !== undefined) {
              censusExtra = [
                '  <hr style="margin:5px 0; border:none; border-top:1px dashed #CBD5E1;"/>',
                '  <strong>Census Pop &amp; Kids (0–14):</strong> ' + Number(p.totalPop).toLocaleString() + ' pop • <strong>' + Number(p.children0to14).toLocaleString() + ' kids (' + p.children0to14Pct + '%)</strong><br/>',
                '  <strong>Seniors 65+ / Spanish HH:</strong> ' + p.seniors65PlusPct + '% / ' + p.spanishSpeakingHhPct + '%<br/>',
                '  <strong>Income / Poverty (&lt;100% FPL):</strong> $' + Number(p.medianHouseholdIncome || 0).toLocaleString() + ' • <strong>' + p.povertyBelow100FplPct + '% pov</strong><br/>',
                '  <strong>Renters / Zero-Car HH:</strong> ' + p.renterOccupiedPct + '% / ' + p.zeroVehicleHhPct + '%<br/>',
                '  <strong>CDC Asthma / Diabetes:</strong> ' + p.asthmaPrevalencePct + '% / ' + p.diabetesPrevalencePct + '%<br/>',
                '  <strong>Electricity Burden / Equity Score:</strong> <strong>' + p.estElectricityBurdenPct + '% income</strong> • Score <strong>' + p.heatEquityPriorityScore + '</strong><br/>'
              ].join('');
            }
            var lstLine = p.summerLandSurfaceTempF ? ('  <strong>Landsat Peak Summer Surface Temp:</strong> <strong style="color:#B91C1C;">' + p.summerLandSurfaceTempF + ' °F</strong><br/>') : '';
            var pop = [
              '<div style="font-size:12px; line-height:1.45; min-width:255px;">',
              '  <strong style="color:#0C2340; font-size:13.5px;">' + idStr + '</strong><br/>',
              '  <span style="font-weight:700; color:#1B4D3E;">' + (p.neighborhoodLabel || p.cityStudyArea) + '</span>',
              '  <hr style="margin:6px 0; border:none; border-top:1px solid #CBD5E1;"/>',
              '  <strong>Estimated Built Year:</strong> ~' + Math.round(p.effectiveYearBuilt) + ' (' + Number(p.buildingAgeYears).toFixed(1) + ' yrs old)<br/>',
              '  <strong>Woody Tree Canopy (NAIP NIR):</strong> <strong>' + Number(p.canopyPct).toFixed(2) + '%</strong><br/>',
              lstLine,
              '  <strong>Impervious Surface (2021):</strong> ' + Number(p.imperviousPct).toFixed(1) + '%<br/>',
              censusExtra,
              '  <strong>Ordinance Regime:</strong> <span style="color:#9A3412;">' + ordStr + '</span>',
              '</div>'
            ].join('');
            layer.bindPopup(pop);
          }
        }
      ).addTo(thematicLayerGroup);

      renderLegend();
    }

    function zoomToSubdivision(subName, fallbackCity) {
      var sumLat = 0;
      var sumLon = 0;
      var count = 0;
      var targetUpper = subName.toUpperCase();
      for (var i = 0; i < allParcels.length; i++) {
        var f = allParcels[i];
        var p = f.properties || {};
        if (String(p._subName || '').toUpperCase().indexOf(targetUpper) !== -1) {
          var coords = f.geometry && f.geometry.coordinates;
          if (coords && coords[0] && coords[0][0]) {
            var pt = Array.isArray(coords[0][0][0]) ? coords[0][0] : coords[0][0];
            if (typeof pt[0] === 'number' && typeof pt[1] === 'number') {
              sumLon += pt[0];
              sumLat += pt[1];
              count++;
            }
          }
        }
      }
      if (count > 0) {
        map.setView([sumLat / count, sumLon / count], 16);
      } else if (fallbackCity === 'Mercedes') {
        map.setView([26.150, -97.913], 15);
      } else {
        map.setView([26.175, -98.055], 15);
      }
    }

    function populateSubdivisionsTable() {
      var tbody = document.getElementById('dmSubdivisionsTbody');
      if (!tbody) return;
      tbody.innerHTML = '';

      FEATURED_SUBDIVISIONS.forEach(function (s) {
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        tr.title = 'Click to filter & zoom to individual property lines in ' + s.name + ' (' + s.city + ')';

        var isHaven = s.group === 'Haven';
        var badgeHtml = isHaven
          ? '<span class="dm-badge haven">Shaded Haven</span>'
          : '<span class="dm-badge gap">Bare New Build</span>';
        var uriSign = s.dUri >= 0 ? '+' : '';
        var uriColor = s.dUri <= -3 ? '#B91C1C' : s.dUri >= 3 ? '#15803D' : '#475569';

        tr.innerHTML = [
          '<td><strong>' + s.name + '</strong><br/><span style="font-size:11px; color:#64748B;">' + s.city + ' • ' + badgeHtml + '</span></td>',
          '<td>' + s.lots + ' lots<br/><span style="font-size:11px; color:#64748B;">Med. ' + s.yr + '</span></td>',
          '<td><strong style="color:' + (s.can < 6 ? '#B91C1C' : '#14532D') + ';">' + s.can.toFixed(2) + '%</strong></td>',
          '<td>' + s.fCan.toFixed(1) + '%</td>',
          '<td>' + s.hMax.toFixed(1) + 'm<br/><span style="font-size:11px; font-weight:700; color:' + uriColor + ';">Uri ' + uriSign + s.dUri.toFixed(1) + ' pp</span></td>'
        ].join('');

        tr.addEventListener('click', function () {
          // Activate parcels scale
          activeScale = 'parcels';
          var scaleBtns = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var k = 0; k < scaleBtns.length; k++) {
            scaleBtns[k].classList.toggle('active', scaleBtns[k].getAttribute('data-scale') === 'parcels');
          }
          var searchInput = document.getElementById('dmGridSearchInput');
          if (searchInput) {
            searchInput.value = s.name;
          }
          searchTerm = s.name.toLowerCase();
          renderThematicLayer();
          zoomToSubdivision(s.name, s.city);
        });

        tbody.appendChild(tr);
      });
    }

    function populateHotspotsTable() {
      var tbody = document.getElementById('dmHotspotsTbody');
      if (!tbody || !DATA.summary || !DATA.summary.neighborhoodHotspotsLowestToHighestCanopy) return;

      var rows = DATA.summary.neighborhoodHotspotsLowestToHighestCanopy;
      tbody.innerHTML = '';

      rows.forEach(function (r) {
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        tr.title = 'Click to switch to 300m Grid and highlight ' + r.neighborhood;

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
          activeScale = 'grid';
          var scaleBtns = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var k = 0; k < scaleBtns.length; k++) {
            scaleBtns[k].classList.toggle('active', scaleBtns[k].getAttribute('data-scale') === 'grid');
          }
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
              label: 'T2: New-Build Bare (<12y, <8%)',
              data: buckets.T2,
              backgroundColor: 'rgba(245, 158, 11, 0.85)',
              pointRadius: 4
            },
            {
              label: 'T4: Young Greened (<20y, ≥12%)',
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

    // Geodesign Scenario Simulator Engine
    function updateGeodesignSimulator() {
      var newTreesEl = document.getElementById('dmSimNewTrees');
      var retroEl = document.getElementById('dmSimRetrofitPct');
      var horEl = document.getElementById('dmSimHorizon');
      var soilEl = document.getElementById('dmSimSoilMode');

      if (!newTreesEl || !retroEl || !horEl || !soilEl) return;

      simState.newTreesPerLot = parseInt(newTreesEl.value, 10) || 0;
      simState.retrofitPct = parseInt(retroEl.value, 10) || 0;
      simState.horizonYrs = parseInt(horEl.value, 10) || 15;
      simState.soilMode = parseInt(soilEl.value, 10) || 3;

      var newTreesValEl = document.getElementById('dmSimNewTreesVal');
      var retroValEl = document.getElementById('dmSimRetrofitPctVal');
      var horValEl = document.getElementById('dmSimHorizonVal');
      var soilValEl = document.getElementById('dmSimSoilModeVal');

      var t2Lots = 4233; // 3,222 Donna + 1,011 Mercedes
      var t3Lots = 4492; // 2,700 Donna + 1,792 Mercedes
      var retroHomes = Math.round(t3Lots * (simState.retrofitPct / 100));
      var treesPerRetro = Math.max(1, simState.newTreesPerLot || 1);
      var totalTrees = (t2Lots * simState.newTreesPerLot) + (simState.retrofitPct > 0 ? retroHomes * treesPerRetro : 0);

      if (newTreesValEl) {
        newTreesValEl.textContent = simState.newTreesPerLot === 0
          ? '0 Trees (Status Quo Exemption)'
          : simState.newTreesPerLot + (simState.newTreesPerLot === 1 ? ' Tree / Lot (Cool Lot Standard)' : ' Trees / Lot (Enhanced Front + West)');
      }
      if (retroValEl) {
        retroValEl.textContent = simState.retrofitPct + '% Retrofitted (' + retroHomes.toLocaleString() + ' Homes)';
      }
      if (horValEl) {
        var stageLbl = simState.horizonYrs <= 5 ? 'Establishment' : simState.horizonYrs <= 15 ? 'Mature Crown Stage' : 'Full Heritage Canopy';
        horValEl.textContent = simState.horizonYrs + ' Years (' + stageLbl + ')';
      }
      if (soilValEl) {
        soilValEl.textContent = simState.soilMode === 3
          ? 'Ripped 8×8 ft Zone (<1.30 g/cm³ • 0.93×)'
          : simState.soilMode === 2
            ? 'Standard 3× Saucer Pit (1.48 g/cm³ • 0.76×)'
            : 'Unripped Compacted Caliche (1.72 g/cm³ • 0.52×)';
      }

      var survival = simState.soilMode === 3 ? 0.96 : simState.soilMode === 2 ? 0.91 : 0.82;
      var survivingTrees = Math.round(totalTrees * survival);
      var crownSqFt = singleTreeCrownSqFt();

      // Weighted Single-Family (A1) baseline across 13,858 A1 lots (~8,850 sq ft mean lot) = 15.16%
      var baseA1Pct = 15.16;
      var totalA1AreaSqFt = 13858 * 8850;
      var addedCanopyPct = (survivingTrees * crownSqFt / totalA1AreaSqFt) * 100;
      var projA1Pct = Math.min(36.0, baseA1Pct + addedCanopyPct);

      // Walkshed afternoon radiant cooling (calibrated: ~1.1 degF Tmrt per +1% walkshed canopy gain)
      var deltaTmrtF = -(addedCanopyPct * 1.12);

      // i-Tree Eco v6.0 RGV residential shade energy & stormwater rates per mature-equivalent tree
      var crownMaturityFrac = crownSqFt / (540 * 0.93);
      var mwhSaved = (survivingTrees * 0.215 * crownMaturityFrac); // 215 kWh/yr per mature west/front shade tree
      var dollarsSaved = mwhSaved * 142; // ~$0.142/kWh RGV residential retail rate
      var stormMillionGal = (survivingTrees * 1180 * crownMaturityFrac) / 1e6;

      var outTrees = document.getElementById('dmSimOutTrees');
      var outCan = document.getElementById('dmSimOutCanopy');
      var outTemp = document.getElementById('dmSimOutTemp');
      var outEn = document.getElementById('dmSimOutEnergy');
      var outStorm = document.getElementById('dmSimOutStorm');

      if (outTrees) outTrees.textContent = survivingTrees.toLocaleString() + ' Trees';
      if (outCan) outCan.textContent = baseA1Pct.toFixed(1) + '% → ' + projA1Pct.toFixed(1) + '%';
      if (outTemp) outTemp.textContent = (deltaTmrtF === 0 ? '0.0' : deltaTmrtF.toFixed(1)) + ' °F Tmrt';
      if (outEn) outEn.textContent = '$' + Math.round(dollarsSaved / 1000).toLocaleString() + 'K / yr';
      if (outStorm) {
        outStorm.textContent = Math.round(mwhSaved).toLocaleString() + ' MWh A/C • ' + stormMillionGal.toFixed(2) + 'M Gal Rain/yr';
      }

      if (simState.previewOnMap && activeScale === 'parcels') {
        renderThematicLayer();
      }
    }

    // Re-adjust parcel line weight smoothly on zoom end
    map.on('zoomend', function () {
      if (activeScale === 'parcels') {
        renderThematicLayer();
      }
    });

    // Bind Map Layer Buttons
    var layerBtns = document.querySelectorAll('.dm-layer-btn[data-layer]');
    for (var i = 0; i < layerBtns.length; i++) {
      layerBtns[i].addEventListener('click', function () {
        activeLayerMode = this.getAttribute('data-layer') || 'typology';
        for (var j = 0; j < layerBtns.length; j++) {
          layerBtns[j].classList.remove('active');
        }
        this.classList.add('active');
        if (activeLayerMode === 'equity' && activeScale !== 'bg') {
          activeScale = 'bg';
          var sb = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var x = 0; x < sb.length; x++) sb[x].classList.toggle('active', sb[x].getAttribute('data-scale') === 'bg');
        } else if (activeLayerMode === 'lst_f' && activeScale === 'parcels') {
          activeScale = 'grid';
          var sb2 = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var y = 0; y < sb2.length; y++) sb2[y].classList.toggle('active', sb2[y].getAttribute('data-scale') === 'grid');
        }
        renderThematicLayer();
      });
    }

    // Bind Scale Buttons (22,467 Parcels vs 621 Grid vs 64 Block Groups)
    var scaleBtns = document.querySelectorAll('.dm-city-btn[data-scale]');
    for (var s = 0; s < scaleBtns.length; s++) {
      scaleBtns[s].addEventListener('click', function () {
        activeScale = this.getAttribute('data-scale') || 'parcels';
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
          map.setView([26.174, -98.052], 14);
        } else if (target === 'mercedes') {
          map.setView([26.149, -97.913], 14);
        } else if (target === 'zoomlot') {
          map.setView([26.1715, -98.0518], 16);
        } else {
          map.setView([26.168, -97.988], 12);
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

    // Helper for Checkbox Layer Toggles
    function bindLayerCheckbox(chkId, group) {
      var el = document.getElementById(chkId);
      if (!el) return;
      el.addEventListener('change', function () {
        if (this.checked) group.addTo(map);
        else map.removeLayer(group);
      });
    }

    function populateCensusTable() {
      var tbody = document.getElementById('dmCensusTbody');
      if (!tbody || !DATA.blockGroups || !DATA.blockGroups.features) return;
      tbody.innerHTML = '';

      var sortedBgs = DATA.blockGroups.features.slice().sort(function (a, b) {
        return (Number(b.properties.heatEquityPriorityScore) || 0) - (Number(a.properties.heatEquityPriorityScore) || 0);
      });

      sortedBgs.slice(0, 32).forEach(function (f) {
        var p = f.properties || {};
        var tr = document.createElement('tr');
        tr.style.cursor = 'pointer';
        tr.title = 'Click to switch to Block Groups (64) & fly to ' + p.GEOID;
        var eq = Number(p.heatEquityPriorityScore) || 0;
        var eqCls = eq >= 62 ? 'dm-badge gap' : (eq >= 48 ? 'dm-badge lag' : 'dm-badge haven');

        tr.innerHTML = [
          '<td><strong>BG ' + p.GEOID.slice(-5) + '</strong><br/><span style="font-size:11px; color:#64748B;">' + p.cityStudyArea + ' • ' + (p.neighborhoodLabel || '') + '</span></td>',
          '<td><strong>' + Number(p.children0to14 || 0).toLocaleString() + ' kids</strong> (' + (p.children0to14Pct || 0) + '%)<br/><span style="font-size:11px; color:#64748B;">Pov: ' + (p.povertyBelow100FplPct || 0) + '%</span></td>',
          '<td><strong style="color:#B91C1C;">' + (p.summerLandSurfaceTempF || '--') + ' °F</strong><br/><span style="font-size:11px; color:#14532D;">Canopy: ' + Number(p.canopyPct || 0).toFixed(1) + '%</span></td>',
          '<td>Asthma ' + (p.asthmaPrevalencePct || '--') + '%<br/><span style="font-size:11px; color:#64748B;">Elec: ' + (p.estElectricityBurdenPct || '--') + '% inc</span></td>',
          '<td><span class="' + eqCls + '">' + eq.toFixed(1) + '</span></td>'
        ].join('');

        tr.addEventListener('click', function () {
          activeScale = 'bg';
          activeLayerMode = 'equity';
          var sb = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var x = 0; x < sb.length; x++) sb[x].classList.toggle('active', sb[x].getAttribute('data-scale') === 'bg');
          var lb = document.querySelectorAll('.dm-layer-btn[data-layer]');
          for (var y = 0; y < lb.length; y++) lb[y].classList.toggle('active', lb[y].getAttribute('data-layer') === 'equity');
          renderThematicLayer();
          if (p.centroidLat && p.centroidLon) {
            map.setView([Number(p.centroidLat), Number(p.centroidLon)], 14);
          }
          updateInspectorGrid(p, true);
        });
        tbody.appendChild(tr);
      });
    }

    bindLayerCheckbox('dmChkLstRaster', rasterLstGroup);
    bindLayerCheckbox('dmChkCanopyRaster', rasterCanopyGroup);
    bindLayerCheckbox('dmChkFreezeRaster', rasterFreezeGroup);
    bindLayerCheckbox('dmChkWalksheds', walkshedsGroup);
    bindLayerCheckbox('dmChkWaterways', waterwaysGroup);
    bindLayerCheckbox('dmChkSoils', soilsGroup);
    bindLayerCheckbox('dmChkPower', powerGroup);
    bindLayerCheckbox('dmChkSchools', schoolsGroup);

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

    // Bind Geodesign Simulator Controls
    ['dmSimNewTrees', 'dmSimRetrofitPct', 'dmSimHorizon', 'dmSimSoilMode'].forEach(function (id) {
      var sEl = document.getElementById(id);
      if (sEl) sEl.addEventListener('input', updateGeodesignSimulator);
    });

    var simPreviewChk = document.getElementById('dmSimPreviewMapChk');
    if (simPreviewChk) {
      simPreviewChk.addEventListener('change', function () {
        simState.previewOnMap = Boolean(this.checked);
        if (simState.previewOnMap && activeScale !== 'parcels' && hasParcels) {
          activeScale = 'parcels';
          var sBtns = document.querySelectorAll('.dm-city-btn[data-scale]');
          for (var q = 0; q < sBtns.length; q++) {
            sBtns[q].classList.toggle('active', sBtns[q].getAttribute('data-scale') === 'parcels');
          }
        }
        renderThematicLayer();
      });
    }

    var simMaxBtn = document.getElementById('dmSimPresetMaxBtn');
    if (simMaxBtn) {
      simMaxBtn.addEventListener('click', function () {
        var nEl = document.getElementById('dmSimNewTrees');
        var rEl = document.getElementById('dmSimRetrofitPct');
        var hEl = document.getElementById('dmSimHorizon');
        var mEl = document.getElementById('dmSimSoilMode');
        if (nEl) nEl.value = '2';
        if (rEl) rEl.value = '75';
        if (hEl) hEl.value = '25';
        if (mEl) mEl.value = '3';
        if (simPreviewChk) {
          simPreviewChk.checked = true;
          simState.previewOnMap = true;
        }
        updateGeodesignSimulator();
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

    // Initialize Views
    initImageOverlays();
    renderContextLayers();
    renderReferenceOverlays();
    renderThematicLayer();
    populateSubdivisionsTable();
    populateHotspotsTable();
    populateCensusTable();
    renderTrajectoryChart();
    updateGeodesignSimulator();

    if (hasParcels) {
      updateInspectorParcel(allParcels[0].properties);
    } else if (DATA.gridCells && DATA.gridCells.features && DATA.gridCells.features.length > 0) {
      updateInspectorGrid(DATA.gridCells.features[0].properties, false);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initApp);
  } else {
    initApp();
  }
})();
