/**
 * RGV Nature Centers, BioBlitzes & 625-School K-12 iNaturalist Leaderboard Controller
 * Texas Trees Foundation (TTFS) x UTRGV Project Cool Schools
 *
 * Strict IIFE isolation, Zero-PII (Global Rule 1: campus/park/project aggregate counts only;
 * zero observer usernames, logins, or student identifiers), Canvas-accelerated Leaflet GIS.
 */
(function () {
  'use strict';

  var DATA = window.RGV_INAT_BUNDLE || { schools: [], parks: [], projects: [], districts: [], summary: {} };

  var map = null;
  var canvasRenderer = null;
  var lightTiles = null;
  var satTiles = null;
  var isSatellite = false;

  var parksLayer = null;
  var activeSchoolsLayer = null;
  var zeroSchoolsLayer = null;

  var showParks = true;
  var showActiveSchools = true;
  var showZeroSchools = false;

  var selectedItemKey = null;
  var currentLevelFilter = 'ALL';

  function fmtNum(n) {
    return Number(n || 0).toLocaleString('en-US');
  }

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function tierClass(tier) {
    var t = String(tier || '');
    if (t.indexOf('Active Classroom') !== -1 || t.indexOf('Hub') !== -1) return 'hub';
    if (t.indexOf('Emerging') !== -1) return 'emerging';
    if (t.indexOf('Incidental') !== -1 || t.indexOf('Early') !== -1) return 'incidental';
    return 'zero';
  }

  function tierShortLabel(tier) {
    var c = tierClass(tier);
    if (c === 'hub') return '🔥 BioBlitz Hub';
    if (c === 'emerging') return '🌱 Emerging';
    if (c === 'incidental') return '📍 Early (1–4)';
    return '⚪ 0 Obs';
  }

  function levelTagClass(lvl) {
    if (lvl === 'High' || lvl === 'Middle' || lvl === 'Elementary') return lvl;
    return 'Other';
  }

  function haversineMiles(lat1, lon1, lat2, lon2) {
    var R = 3958.8;
    var dLat = ((lat2 - lat1) * Math.PI) / 180;
    var dLon = ((lon2 - lon1) * Math.PI) / 180;
    var a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos((lat1 * Math.PI) / 180) *
        Math.cos((lat2 * Math.PI) / 180) *
        Math.sin(dLon / 2) *
        Math.sin(dLon / 2);
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  function findNearestPark(lat, lon) {
    var best = null;
    var bestDist = 9999;
    (DATA.parks || []).forEach(function (p) {
      if (!p.lat || !p.lon) return;
      var d = haversineMiles(lat, lon, p.lat, p.lon);
      if (d < bestDist) {
        bestDist = d;
        best = p;
      }
    });
    return best ? { park: best, miles: bestDist } : null;
  }

  function populateKpis() {
    var s = DATA.summary || {};
    var schools = DATA.schools || [];
    var parks = DATA.parks || [];
    var projects = DATA.projects || [];

    var elTotal = document.getElementById('kpiTotalSchools');
    var elSub = document.getElementById('kpiSchoolsSub');
    if (elTotal) elTotal.textContent = fmtNum(schools.length);
    if (elSub && s.level_counts) {
      elSub.textContent =
        fmtNum(s.level_counts.Elementary || 0) +
        ' Elem • ' +
        fmtNum(s.level_counts.Middle || 0) +
        ' Mid • ' +
        fmtNum(s.level_counts.High || 0) +
        ' High';
    }

    var activeCount = s.active_schools_count || 0;
    var pct = schools.length ? ((activeCount / schools.length) * 100).toFixed(1) : '0.0';
    var elActive = document.getElementById('kpiActiveSchools');
    var elActivePct = document.getElementById('kpiActiveSchoolsPct');
    if (elActive) elActive.textContent = fmtNum(activeCount) + ' (' + pct + '%)';
    if (elActivePct) {
      elActivePct.textContent = fmtNum(schools.length - activeCount) + ' campuses still untapped (0 obs)';
    }

    var elHubs = document.getElementById('kpiHubSchools');
    var elSchoolObs = document.getElementById('kpiTotalSchoolObs');
    if (elHubs) elHubs.textContent = fmtNum(s.hub_schools_count || 0) + ' Campuses';
    if (elSchoolObs) elSchoolObs.textContent = fmtNum(s.total_school_obs_220m || 0) + ' pinpoint on-campus obs';

    var elParks = document.getElementById('kpiParksCount');
    var elParksObs = document.getElementById('kpiParksObs');
    if (elParks) elParks.textContent = fmtNum(parks.length) + ' Hotspots';
    if (elParksObs) elParksObs.textContent = fmtNum(s.total_park_observations || 0) + ' park observations';

    var elProj = document.getElementById('kpiProjectsCount');
    var elProjSub = document.getElementById('kpiProjectsSub');
    if (elProj) elProj.textContent = fmtNum(projects.length) + ' Projects';
    if (elProjSub) elProjSub.textContent = fmtNum(s.total_project_observations || 0) + ' project-tagged obs';

    var elCool = document.getElementById('kpiCoolSchoolsObs');
    if (elCool) elCool.textContent = fmtNum(s.cool_schools_total_obs || 0) + ' Obs Across 14';
  }

  function initMap() {
    var mapEl = document.getElementById('rgvInatMap');
    if (!mapEl || typeof L === 'undefined') return;

    canvasRenderer = L.canvas({ padding: 0.5 });
    map = L.map('rgvInatMap', {
      center: [26.2, -97.96],
      zoom: 9,
      preferCanvas: true
    });

    lightTiles = L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; OpenStreetMap &copy; CARTO',
      maxZoom: 19
    }).addTo(map);

    satTiles = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      {
        attribution: 'Tiles &copy; Esri',
        maxZoom: 19
      }
    );

    parksLayer = L.layerGroup().addTo(map);
    activeSchoolsLayer = L.layerGroup().addTo(map);
    zeroSchoolsLayer = L.layerGroup();

    (DATA.schools || []).forEach(function (sch) {
      if (!sch.lat || !sch.lon) return;
      var obs = sch.campus_obs_220m || 0;
      var isCool = Boolean(sch.cool_school_id);
      var tc = tierClass(sch.usage_tier);

      if (obs === 0 && !isCool) {
        var zMarker = L.circleMarker([sch.lat, sch.lon], {
          renderer: canvasRenderer,
          radius: 4,
          color: '#94a3b8',
          weight: 1,
          fillColor: '#cbd5e1',
          fillOpacity: 0.65
        });
        zMarker.bindTooltip(sch.name + ' (' + sch.district + ') — 0 obs');
        zMarker.on('click', function () {
          selectSchoolDossier(sch, false);
        });
        zeroSchoolsLayer.addLayer(zMarker);
      } else {
        var fill = tc === 'hub' ? '#EA580C' : tc === 'emerging' ? '#16A34A' : obs > 0 ? '#0284C7' : '#FACC15';
        var stroke = isCool ? '#B91C1C' : '#ffffff';
        var rad = tc === 'hub' ? 8 : tc === 'emerging' ? 6.5 : isCool ? 7 : 5;
        var aMarker = L.circleMarker([sch.lat, sch.lon], {
          renderer: canvasRenderer,
          radius: rad,
          color: stroke,
          weight: isCool ? 2.5 : 1.3,
          fillColor: isCool && obs === 0 ? '#FACC15' : fill,
          fillOpacity: 0.9
        });
        aMarker.bindTooltip(
          (isCool ? '⭐ Cool School: ' : '') +
            sch.name +
            ' (' +
            sch.level +
            ') — ' +
            fmtNum(obs) +
            ' on-campus obs'
        );
        aMarker.on('click', function () {
          selectSchoolDossier(sch, false);
        });
        activeSchoolsLayer.addLayer(aMarker);
      }
    });

    (DATA.parks || []).forEach(function (pk) {
      if (!pk.lat || !pk.lon) return;
      var pObs = pk.total_observations || 0;
      var pRad = Math.max(7, Math.min(14, 5 + Math.log10(Math.max(10, pObs)) * 2));
      var pMarker = L.circleMarker([pk.lat, pk.lon], {
        renderer: canvasRenderer,
        radius: pRad,
        color: '#ECFDF5',
        weight: 2,
        fillColor: '#047857',
        fillOpacity: 0.92
      });
      pMarker.bindTooltip('🌲 ' + pk.name + ' — ' + fmtNum(pObs) + ' obs (' + fmtNum(pk.total_species) + ' spp.)');
      pMarker.on('click', function () {
        selectParkDossier(pk, false);
      });
      parksLayer.addLayer(pMarker);
    });
  }

  function selectSchoolDossier(sch, fly) {
    if (!sch) return;
    selectedItemKey = 'SCH-' + sch.id;

    if (fly && map && sch.lat && sch.lon) {
      map.flyTo([sch.lat, sch.lon], 15, { duration: 0.7 });
    }

    var badge = document.getElementById('dosBadge');
    var title = document.getElementById('dosTitle');
    var sub = document.getElementById('dosSubtitle');
    if (badge) {
      badge.textContent =
        (sch.cool_school_id ? '⭐ COOL SCHOOLS PARTNER • ' : '') +
        (sch.level || 'School') +
        ' • RANK #' +
        (sch.overall_rank || '--') +
        ' IN RGV';
    }
    if (title) title.textContent = sch.name;
    if (sub) {
      sub.textContent =
        sch.district + ' • ' + sch.city + ', ' + sch.county + ' County (' + (sch.usage_tier || '') + ')';
    }

    var obs = sch.campus_obs_220m || 0;
    var rg = sch.research_grade_obs || 0;
    var rgPct = obs > 0 ? Math.round((rg / obs) * 100) + '%' : '0%';

    document.getElementById('dosObs').textContent = fmtNum(obs);
    document.getElementById('dosObsLbl').textContent = 'On-Campus (220m)';
    document.getElementById('dosSpecies').textContent = fmtNum(sch.species_count || 0);
    document.getElementById('dosRgPct').textContent = rgPct;
    document.getElementById('dosExtra').textContent = fmtNum(sch.unique_observers || 0);
    document.getElementById('dosExtraLbl').textContent = 'Anon. Observers';

    var sigEl = document.getElementById('dosSignalNote');
    var nearest = findNearestPark(sch.lat, sch.lon);
    var nearTxt = nearest
      ? 'Nearest BioBlitz Partner Park: <strong>' +
        esc(nearest.park.name) +
        '</strong> (' +
        nearest.miles.toFixed(1) +
        ' mi away).'
      : '';
    if (sigEl) {
      sigEl.innerHTML =
        '<strong>350m Perimeter:</strong> ' +
        fmtNum(sch.walkshed_obs_350m || 0) +
        ' obs &bull; <strong>School-Week Obs:</strong> ' +
        fmtNum(sch.academic_season_obs || 0) +
        ' &bull; <strong>BioBlitz Burst Days (5+):</strong> ' +
        fmtNum(sch.bioblitz_burst_days || 0) +
        (sch.latest_obs_date ? ' &bull; <strong>Latest:</strong> ' + esc(sch.latest_obs_date) : '') +
        '<br/>' +
        nearTxt;
    }

    var pillsEl = document.getElementById('dosSpeciesPills');
    if (pillsEl) {
      var tops = sch.top_species || [];
      if (tops.length === 0) {
        pillsEl.innerHTML =
          '<span class="sp-pill">🌱 Zero pinpoint iNaturalist observations yet — prime candidate for a Cool Schools Seek + Steward BioBlitz!</span>';
      } else {
        pillsEl.innerHTML = tops
          .map(function (sp) {
            var nm = sp.common_name || sp.scientific_name;
            return '<span class="sp-pill">' + esc(nm) + ' (' + fmtNum(sp.count) + ')</span>';
          })
          .join('');
      }
    }

    var linksEl = document.getElementById('dosLinksRow');
    if (linksEl) {
      var inatUrl =
        sch.inat_campus_url ||
        'https://www.inaturalist.org/observations?lat=' + sch.lat + '&lng=' + sch.lon + '&radius=0.25&verifiable=true';
      var html =
        '<a class="dossier-link-btn" href="' +
        esc(inatUrl) +
        '" target="_blank" rel="noopener noreferrer">🔎 Explore Campus on iNaturalist &nearr;</a>';
      if (nearest && nearest.park.inat_explore_url) {
        html +=
          '<a class="dossier-link-btn alt" href="' +
          esc(nearest.park.inat_explore_url) +
          '" target="_blank" rel="noopener noreferrer">🌲 Nearest Partner Park iNat &nearr;</a>';
      }
      linksEl.innerHTML = html;
    }

    document.querySelectorAll('#schoolsTableBody tr').forEach(function (tr) {
      tr.classList.toggle('selected-row', tr.getAttribute('data-sch-id') === sch.id);
    });
  }

  function selectParkDossier(pk, fly) {
    if (!pk) return;
    selectedItemKey = 'PARK-' + pk.id;

    if (fly && map && pk.lat && pk.lon) {
      map.flyTo([pk.lat, pk.lon], 13, { duration: 0.7 });
    }

    document.getElementById('dosBadge').textContent = '🌲 RGV NATURE CENTER / BIOBLITZ HOTSPOT • ' + (pk.county || '') + ' CO.';
    document.getElementById('dosTitle').textContent = pk.name;
    var distMi = pk.distance_from_midvalley_miles != null ? pk.distance_from_midvalley_miles : pk.miles_from_midvalley;
    document.getElementById('dosSubtitle').textContent =
      (pk.city || '') +
      (distMi != null ? ' • ' + Number(distMi).toFixed(1) + ' mi from Donna/Mercedes' : '');

    document.getElementById('dosObs').textContent = fmtNum(pk.total_observations || 0);
    document.getElementById('dosObsLbl').textContent = 'Total Park Obs';
    document.getElementById('dosSpecies').textContent = fmtNum(pk.total_species || 0);
    document.getElementById('dosRgPct').textContent = (pk.research_grade_pct || 0) + '%';
    document.getElementById('dosExtra').textContent = fmtNum(pk.research_grade_observations || 0);
    document.getElementById('dosExtraLbl').textContent = 'Research Grade';

    var sigEl = document.getElementById('dosSignalNote');
    if (sigEl) {
      sigEl.innerHTML = esc(pk.category || 'Regional Nature Sanctuary & Field-Trip BioBlitz Site');
    }

    var pillsEl = document.getElementById('dosSpeciesPills');
    if (pillsEl) {
      pillsEl.innerHTML = (pk.top_species || [])
        .slice(0, 6)
        .map(function (sp) {
          return '<span class="sp-pill">' + esc(sp.common_name || sp.scientific_name) + ' (' + fmtNum(sp.count) + ')</span>';
        })
        .join('');
    }

    var linksEl = document.getElementById('dosLinksRow');
    if (linksEl) {
      linksEl.innerHTML =
        '<a class="dossier-link-btn" href="' +
        esc(pk.inat_explore_url || 'https://www.inaturalist.org') +
        '" target="_blank" rel="noopener noreferrer">🔎 Explore All Park Observations on iNaturalist &nearr;</a>';
    }
  }

  function renderPodium() {
    var grid = document.getElementById('schoolPodiumGrid');
    if (!grid) return;
    var schools = DATA.schools || [];
    var topHigh = schools.find(function (s) {
      return s.level === 'High' && (s.campus_obs_220m || 0) > 0;
    });
    var topMid = schools.find(function (s) {
      return s.level === 'Middle' && (s.campus_obs_220m || 0) > 0;
    });
    var topElem = schools.find(function (s) {
      return s.level === 'Elementary' && (s.campus_obs_220m || 0) > 0;
    });

    var cards = [
      { cls: '', kicker: '🥇 #1 RGV High School', item: topHigh },
      { cls: 'middle', kicker: '🥇 #1 RGV Middle / Int. School', item: topMid },
      { cls: 'elem', kicker: '🥇 #1 RGV Elementary School', item: topElem }
    ];

    grid.innerHTML = cards
      .map(function (c) {
        if (!c.item) {
          return '<div class="podium-card ' + c.cls + '"><span class="lvl-kicker">' + c.kicker + '</span><strong>No active campus</strong></div>';
        }
        return (
          '<div class="podium-card ' +
          c.cls +
          '" data-podium-id="' +
          esc(c.item.id) +
          '">' +
          '<span class="lvl-kicker">' +
          c.kicker +
          '</span>' +
          '<strong>' +
          esc(c.item.name) +
          '</strong>' +
          '<small>' +
          fmtNum(c.item.campus_obs_220m) +
          ' obs • ' +
          fmtNum(c.item.species_count) +
          ' spp. • ' +
          esc(c.item.district) +
          '</small>' +
          '</div>'
        );
      })
      .join('');

    grid.querySelectorAll('[data-podium-id]').forEach(function (el) {
      el.addEventListener('click', function () {
        var id = el.getAttribute('data-podium-id');
        var found = (DATA.schools || []).find(function (s) {
          return s.id === id;
        });
        if (found) selectSchoolDossier(found, true);
      });
    });
  }

  function populateDistrictDropdown() {
    var sel = document.getElementById('districtFilterSelect');
    if (!sel) return;
    var distSet = {};
    (DATA.schools || []).forEach(function (s) {
      if (s.district) distSet[s.district] = (distSet[s.district] || 0) + 1;
    });
    var sorted = Object.keys(distSet).sort();
    sorted.forEach(function (d) {
      var opt = document.createElement('option');
      opt.value = d;
      opt.textContent = d + ' (' + distSet[d] + ')';
      sel.appendChild(opt);
    });
  }

  function renderSchoolsTable() {
    var tbody = document.getElementById('schoolsTableBody');
    var countLbl = document.getElementById('schoolFilterCountLabel');
    if (!tbody) return;

    var q = (document.getElementById('schoolSearchInput').value || '').trim().toLowerCase();
    var cnty = document.getElementById('countyFilterSelect').value;
    var dist = document.getElementById('districtFilterSelect').value;
    var tier = document.getElementById('tierFilterSelect').value;

    var filtered = (DATA.schools || []).filter(function (s) {
      if (currentLevelFilter === 'COOL') {
        if (!s.cool_school_id) return false;
      } else if (currentLevelFilter !== 'ALL') {
        if (s.level !== currentLevelFilter) return false;
      }
      if (cnty !== 'ALL' && s.county !== cnty) return false;
      if (dist !== 'ALL' && s.district !== dist) return false;
      if (tier === 'ACTIVE_ONLY') {
        if ((s.campus_obs_220m || 0) < 1) return false;
      } else if (tier !== 'ALL') {
        if (s.usage_tier !== tier) return false;
      }
      if (q) {
        var hay = (
          (s.name || '') +
          ' ' +
          (s.district || '') +
          ' ' +
          (s.city || '') +
          ' ' +
          (s.top_species || [])
            .map(function (sp) {
              return (sp.common_name || '') + ' ' + (sp.scientific_name || '');
            })
            .join(' ')
        ).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });

    if (countLbl) {
      countLbl.textContent = 'Showing ' + fmtNum(filtered.length) + ' of ' + fmtNum((DATA.schools || []).length) + ' RGV schools';
    }

    tbody.innerHTML = filtered
      .map(function (s, idx) {
        var obs = s.campus_obs_220m || 0;
        var tc = tierClass(s.usage_tier);
        var isCool = Boolean(s.cool_school_id);
        var isSel = selectedItemKey === 'SCH-' + s.id;
        var rowCls = (isCool ? 'cool-school-row ' : '') + (isSel ? 'selected-row' : '');
        var rankNum = currentLevelFilter === 'ALL' && cnty === 'ALL' && dist === 'ALL' && tier === 'ALL' && !q ? s.overall_rank || idx + 1 : idx + 1;

        var signalDetail = '';
        if (s.bioblitz_burst_days > 0) {
          signalDetail = '<div style="font-size:10.5px; color:#9a3412; margin-top:2px;">⚡ ' + s.bioblitz_burst_days + ' burst day(s)</div>';
        } else if (s.academic_season_obs > 0) {
          signalDetail = '<div style="font-size:10.5px; color:#475569; margin-top:2px;">' + s.academic_season_obs + ' weekday school obs</div>';
        }

        return (
          '<tr class="' +
          rowCls.trim() +
          '" data-sch-id="' +
          esc(s.id) +
          '">' +
          '<td><strong>#' +
          rankNum +
          '</strong></td>' +
          '<td>' +
          (isCool ? '<span style="color:#F05023; font-weight:800;">⭐ </span>' : '') +
          '<strong>' +
          esc(s.name) +
          '</strong><br/><span style="font-size:11px; color:#475569;">' +
          esc(s.district) +
          ' • ' +
          esc(s.city) +
          ' (' +
          esc(s.county) +
          ')</span></td>' +
          '<td><span class="lvl-tag ' +
          levelTagClass(s.level) +
          '">' +
          esc(s.level) +
          '</span></td>' +
          '<td><strong style="font-size:13.5px; color:#173f30;">' +
          fmtNum(obs) +
          '</strong></td>' +
          '<td>' +
          fmtNum(s.walkshed_obs_350m || 0) +
          '</td>' +
          '<td>' +
          fmtNum(s.species_count || 0) +
          '</td>' +
          '<td><span class="tier-badge ' +
          tc +
          '">' +
          tierShortLabel(s.usage_tier) +
          '</span>' +
          signalDetail +
          '</td>' +
          '</tr>'
        );
      })
      .join('');

    tbody.querySelectorAll('tr[data-sch-id]').forEach(function (tr) {
      tr.addEventListener('click', function () {
        var id = tr.getAttribute('data-sch-id');
        var found = (DATA.schools || []).find(function (s) {
          return s.id === id;
        });
        if (found) selectSchoolDossier(found, true);
      });
    });
  }

  function renderParksCards() {
    var grid = document.getElementById('parksCardsGrid');
    if (!grid) return;
    var q = ((document.getElementById('parkSearchInput') || {}).value || '').trim().toLowerCase();
    var cnty = ((document.getElementById('parkCountyFilter') || {}).value || 'ALL');

    var parks = (DATA.parks || []).filter(function (p) {
      if (cnty !== 'ALL' && String(p.county || '').indexOf(cnty) === -1) return false;
      if (q) {
        var hay = (
          (p.name || '') +
          ' ' +
          (p.city || '') +
          ' ' +
          (p.top_species || [])
            .map(function (sp) {
              return (sp.common_name || '') + ' ' + (sp.scientific_name || '');
            })
            .join(' ')
        ).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });

    grid.innerHTML = parks
      .map(function (p, i) {
        var topNames = (p.top_species || [])
          .slice(0, 3)
          .map(function (sp) {
            return sp.common_name || sp.scientific_name;
          })
          .join(', ');
        return (
          '<article class="bio-card">' +
          '<div>' +
          '<span style="font-size:10.5px; font-weight:800; color:#F05023; text-transform:uppercase;">#' +
          (i + 1) +
          ' RGV Hotspot • ' +
          esc(p.city || p.county) +
          '</span>' +
          '<h3>' +
          esc(p.name) +
          '</h3>' +
          '<div class="bio-stat-strip">' +
          '<span>📸 ' +
          fmtNum(p.total_observations) +
          ' Obs</span>' +
          '<span>🦋 ' +
          fmtNum(p.total_species) +
          ' Species</span>' +
          '<span>✔ ' +
          (p.research_grade_pct || 0) +
          '% RG</span>' +
          '</div>' +
          (topNames ? '<p style="margin-top:6px;"><strong>Signature Wildlife:</strong> ' + esc(topNames) + '</p>' : '') +
          '</div>' +
          '<div style="display:flex; gap:8px; margin-top:6px;">' +
          '<button type="button" class="layer-chip active btn-map-park" data-park-id="' +
          esc(p.id) +
          '">📍 Focus on Map</button>' +
          '<a class="layer-chip" style="text-decoration:none;" href="' +
          esc(p.inat_explore_url || 'https://www.inaturalist.org') +
          '" target="_blank" rel="noopener noreferrer">🔎 Open iNat &nearr;</a>' +
          '</div>' +
          '</article>'
        );
      })
      .join('');

    grid.querySelectorAll('.btn-map-park').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var pid = btn.getAttribute('data-park-id');
        var pk = (DATA.parks || []).find(function (x) {
          return String(x.id) === String(pid);
        });
        if (pk) selectParkDossier(pk, true);
      });
    });
  }

  function renderProjectsCards() {
    var grid = document.getElementById('projectsCardsGrid');
    if (!grid) return;
    var projects = DATA.projects || [];

    grid.innerHTML = projects
      .map(function (pr) {
        var topNames = (pr.top_species || [])
          .slice(0, 3)
          .map(function (sp) {
            return sp.common_name || sp.scientific_name;
          })
          .join(', ');
        return (
          '<article class="bio-card">' +
          '<div>' +
          '<span style="font-size:10.5px; font-weight:800; color:#0284C7; text-transform:uppercase;">' +
          esc(pr.category || 'RGV BioBlitz Project') +
          '</span>' +
          '<h3>' +
          esc(pr.title) +
          '</h3>' +
          '<div class="bio-stat-strip">' +
          '<span>📸 ' +
          fmtNum(pr.total_observations) +
          ' Obs</span>' +
          '<span>🌿 ' +
          fmtNum(pr.total_species) +
          ' Species</span>' +
          (pr.anonymous_participant_count
            ? '<span>👥 ' + fmtNum(pr.anonymous_participant_count) + ' Participants</span>'
            : '') +
          '</div>' +
          (pr.description_clean ? '<p style="margin-top:6px;">' + esc(pr.description_clean) + '</p>' : '') +
          (topNames ? '<p style="margin-top:5px; font-size:11.5px; color:#173f30;"><strong>Top Taxa:</strong> ' + esc(topNames) + '</p>' : '') +
          '</div>' +
          '<div style="margin-top:6px;">' +
          '<a class="dossier-link-btn" href="' +
          esc(pr.project_url || 'https://www.inaturalist.org/projects/' + pr.project_id) +
          '" target="_blank" rel="noopener noreferrer">⚡ Explore iNaturalist Project &nearr;</a>' +
          '</div>' +
          '</article>'
        );
      })
      .join('');
  }

  function renderDistrictsAndPlaybook() {
    var pBox = document.getElementById('playbookInsightParagraph');
    var s = DATA.summary || {};
    if (pBox) {
      pBox.innerHTML =
        'Across all <strong>' +
        fmtNum((DATA.schools || []).length) +
        ' K–12 schools</strong> in Hidalgo, Cameron, Starr, and Willacy counties, only <strong>' +
        fmtNum(s.hub_schools_count || 0) +
        ' campuses</strong> currently operate as active classroom/club BioBlitz hubs—led largely by AP/High School science clubs (such as Harlingen CISD, Brownsville ISD, McAllen ISD, Edinburg CISD, and South Texas ISD), while <strong>' +
        fmtNum(((DATA.schools || []).length || 0) - (s.active_schools_count || 0)) +
        ' RGV campuses (mostly Elementary &amp; Middle schools) have zero pinpoint observations</strong> because iNaturalist accounts require age 13+. ' +
        'By equipping Donna ISD &amp; Mercedes ISD with <strong>Seek on student iPads + 1 Adult Campus Eco-Steward account + our $289 Photo Kit</strong> and pairing with nearby <strong>Estero Llano Grande State Park, Frontera Audubon, Valley Nature Center, and Santa Ana NWR</strong> (5–10 minutes away), Cool Schools can immediately become the <strong>#1 Elementary &amp; Middle School Biodiversity Network in the Rio Grande Valley</strong>!';
    }

    var tbody = document.getElementById('districtsTableBody');
    if (!tbody) return;
    tbody.innerHTML = (DATA.districts || [])
      .map(function (d, idx) {
        var pct = d.total_campuses ? Math.round((d.active_campuses / d.total_campuses) * 100) : 0;
        var isPartner = d.district.indexOf('Donna') !== -1 || d.district.indexOf('Mercedes') !== -1;
        return (
          '<tr class="' +
          (isPartner ? 'cool-school-row' : '') +
          '">' +
          '<td><strong>#' +
          (idx + 1) +
          '</strong></td>' +
          '<td>' +
          (isPartner ? '⭐ ' : '') +
          '<strong>' +
          esc(d.district) +
          '</strong></td>' +
          '<td>' +
          fmtNum(d.total_campuses) +
          '</td>' +
          '<td>' +
          fmtNum(d.active_campuses) +
          ' (' +
          pct +
          '%)</td>' +
          '<td><strong>' +
          fmtNum(d.hub_campuses) +
          '</strong></td>' +
          '<td><strong style="color:#173f30;">' +
          fmtNum(d.total_obs) +
          '</strong></td>' +
          '<td>' +
          esc(d.top_campus_name || '—') +
          (d.top_campus_obs ? ' (' + fmtNum(d.top_campus_obs) + ')' : '') +
          '</td>' +
          '</tr>'
        );
      })
      .join('');
  }

  function csvCell(v) {
    var s = String(v == null ? '' : v);
    if (/[",\n\r]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function exportSchoolsCsv() {
    var header = [
      'RGV_Rank',
      'School_Name',
      'District',
      'School_Level',
      'Sector',
      'City',
      'County',
      'Cool_Schools_Partner',
      'Campus_Obs_220m',
      'Walkshed_Obs_350m',
      'Research_Grade_Obs',
      'Distinct_Species',
      'Anonymous_Unique_Observers',
      'School_Week_Obs',
      'BioBlitz_Burst_Days',
      'Usage_Tier',
      'Latest_Obs_Date',
      'Lat',
      'Lon',
      'iNaturalist_Campus_URL'
    ];
    var lines = [header.join(',')];
    (DATA.schools || []).forEach(function (s) {
      lines.push(
        [
          s.overall_rank || '',
          csvCell(s.name),
          csvCell(s.district),
          csvCell(s.level),
          csvCell(s.sector),
          csvCell(s.city),
          csvCell(s.county),
          s.cool_school_id ? 'YES' : 'NO',
          s.campus_obs_220m || 0,
          s.walkshed_obs_350m || 0,
          s.research_grade_obs || 0,
          s.species_count || 0,
          s.unique_observers || 0,
          s.academic_season_obs || 0,
          s.bioblitz_burst_days || 0,
          csvCell(s.usage_tier),
          csvCell(s.latest_obs_date || ''),
          s.lat,
          s.lon,
          csvCell(s.inat_campus_url || '')
        ].join(',')
      );
    });
    var blob = new Blob([lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'RGV_625_K12_Schools_iNaturalist_Rankings.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1500);
  }

  document.addEventListener('DOMContentLoaded', function () {
    populateKpis();
    initMap();
    renderPodium();
    populateDistrictDropdown();
    renderSchoolsTable();
    renderParksCards();
    renderProjectsCards();
    renderDistrictsAndPlaybook();

    if (DATA.schools && DATA.schools.length > 0) {
      selectSchoolDossier(DATA.schools[0], false);
    }

    // Tab switching
    document.querySelectorAll('.wb-tab').forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('data-tab');
        document.querySelectorAll('.wb-tab').forEach(function (t) {
          var act = t === tab;
          t.classList.toggle('active', act);
          t.setAttribute('aria-selected', act ? 'true' : 'false');
        });
        document.querySelectorAll('.tab-pane').forEach(function (pane) {
          pane.classList.toggle('active', pane.id === 'pane-' + target);
        });
      });
    });

    // Level pills
    document.querySelectorAll('.lvl-pill').forEach(function (pill) {
      pill.addEventListener('click', function () {
        currentLevelFilter = pill.getAttribute('data-level') || 'ALL';
        document.querySelectorAll('.lvl-pill').forEach(function (p) {
          p.classList.toggle('active', p === pill);
        });
        renderSchoolsTable();
      });
    });

    ['schoolSearchInput', 'countyFilterSelect', 'districtFilterSelect', 'tierFilterSelect'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) {
        el.addEventListener('input', renderSchoolsTable);
        el.addEventListener('change', renderSchoolsTable);
      }
    });

    ['parkSearchInput', 'parkCountyFilter'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) {
        el.addEventListener('input', renderParksCards);
        el.addEventListener('change', renderParksCards);
      }
    });

    // Map layer toggles
    var btnParks = document.getElementById('btnToggleParks');
    if (btnParks) {
      btnParks.addEventListener('click', function () {
        showParks = !showParks;
        btnParks.classList.toggle('active', showParks);
        if (!map) return;
        if (showParks) map.addLayer(parksLayer);
        else map.removeLayer(parksLayer);
      });
    }

    var btnAct = document.getElementById('btnToggleActiveSch');
    if (btnAct) {
      btnAct.addEventListener('click', function () {
        showActiveSchools = !showActiveSchools;
        btnAct.classList.toggle('active', showActiveSchools);
        if (!map) return;
        if (showActiveSchools) map.addLayer(activeSchoolsLayer);
        else map.removeLayer(activeSchoolsLayer);
      });
    }

    var btnZero = document.getElementById('btnToggleZeroSch');
    if (btnZero) {
      btnZero.addEventListener('click', function () {
        showZeroSchools = !showZeroSchools;
        btnZero.classList.toggle('active', showZeroSchools);
        if (!map) return;
        if (showZeroSchools) map.addLayer(zeroSchoolsLayer);
        else map.removeLayer(zeroSchoolsLayer);
      });
    }

    var btnSat = document.getElementById('btnToggleSatellite');
    if (btnSat) {
      btnSat.addEventListener('click', function () {
        isSatellite = !isSatellite;
        btnSat.classList.toggle('active', isSatellite);
        if (!map) return;
        if (isSatellite) {
          map.removeLayer(lightTiles);
          map.addLayer(satTiles);
        } else {
          map.removeLayer(satTiles);
          map.addLayer(lightTiles);
        }
      });
    }

    var btnCsv = document.getElementById('btnExportSchoolsCsv');
    if (btnCsv) btnCsv.addEventListener('click', exportSchoolsCsv);

    var btnPrint = document.getElementById('btnPrintLeaderboard');
    if (btnPrint) {
      btnPrint.addEventListener('click', function () {
        window.print();
      });
    }
  });
})();
