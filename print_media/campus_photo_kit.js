/**
 * Interactive Tier Calculator & Purchase-Order CSV Exporter
 * Campus iPad & Phone Nature Photography Field Kit (Birds, Leaves & Bugs)
 * Texas Trees Foundation (TTFS) x UTRGV Project Cool Schools — TFS Grant #25065
 */
(function () {
  'use strict';

  var TIERS = {
    starter: {
      id: 'starter',
      title: 'Recommended Shopping List Per School — Tier 1: Starter Eco-Steward Pod (1 Teacher + 2 Stations)',
      perSchoolUsd: 148,
      items: [
        {
          num: 1,
          name: 'Wireless Wi-Fi / USB-C Pocket Microscope Wand (50x-1000x, 8 LEDs)',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves' }
          ],
          targetCsv: 'Bugs & Leaves',
          specCsv: 'Wireless 50x-1000x handheld LED digital microscope (local Wi-Fi + USB-C, zero case clip)',
          why: 'Zero clip needed—bypasses bulky OtterBox iPad cases completely! Streams live HD macro video to 1–4 iPads/phones via built-in local Wi-Fi (no internet/login).',
          qtyLabel: '1',
          qtyNum: 1,
          unitUsd: 34
        },
        {
          num: 2,
          name: 'Deep-Jaw Screw-Clamp 15x Macro + 0.6x Wide Lens Set (>=15mm Jaw)',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Bugs' }
          ],
          targetCsv: 'Leaves & Bark',
          specCsv: 'Screw-tightened EVA-padded universal lens clamp (>=15mm jaw throat) with 15x glass macro',
          why: 'Uses a screw-tightened EVA pad clamp (Apexel/Xenvo style, NOT spring clothespins) so it fits securely over thick district iPad cases and multi-lens phones.',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 22
        },
        {
          num: 3,
          name: '18x Optical Telephoto Monocular + Mini Fence Tripod & Bluetooth Clicker Combo',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'safety', label: 'Steady' }
          ],
          targetCsv: 'Birds in Canopy',
          specCsv: '18x optical phone/tablet monocular lens bundled with flexible mini wrap tripod + Bluetooth shutter remote',
          why: 'Brings canopy birds (Green Jay, Kiskadee, Chachalaca) 40–70 ft away into sharp optical range; mini wrap tripod + clicker prevents hand-shake.',
          qtyLabel: '1 set',
          qtyNum: 1,
          unitUsd: 38
        },
        {
          num: 4,
          name: 'Clear Vented Bug-Viewer Cups (3x Magnifier Lid + 5mm Scale Grid, 6-Pack)',
          tags: [{ cls: 'bugs', label: 'Bugs' }],
          targetCsv: 'Bugs & Pollinators',
          specCsv: '6-pack clear acrylic vented insect observation cups with 5mm floor grid',
          why: 'Holds ground beetles, ants, or fallen leaves steady for 30 seconds over a 5 mm grid so iPads capture crisp photos before gentle release.',
          qtyLabel: '1 pk',
          qtyNum: 1,
          unitUsd: 14
        },
        {
          num: 5,
          name: 'Compact Latching Field Box + Matte 15cm Scale Cards + Zeiss Lens Wipes',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'safety', label: 'Care' }
          ],
          targetCsv: 'Focus & Kit Care',
          specCsv: 'Weather-sealed latching tote, laminated matte gray 15cm leaf backing cards, 50 lens wipes, COPPA lid card',
          why: 'Matte card stops iPad autofocus from jumping to grass behind narrow leaflets; lens wipes clean dusty fingerprints; latching tote protects gear.',
          qtyLabel: '1 kit',
          qtyNum: 1,
          unitUsd: 18
        }
      ]
    },

    standard: {
      id: 'standard',
      title: 'Recommended Shopping List Per School — Tier 2: Classroom 5-Team Field Kit (Recommended)',
      perSchoolUsd: 289,
      items: [
        {
          num: 1,
          name: 'Wireless Wi-Fi / USB-C Pocket Microscope Wand (50x-1000x, 8 LEDs)',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves' }
          ],
          targetCsv: 'Bugs & Leaves',
          specCsv: 'Wireless 50x-1000x handheld LED digital microscope (local Wi-Fi + USB-C, zero case clip)',
          why: 'Zero clip needed—bypasses bulky OtterBox iPad cases completely! Streams live HD macro video to 1–4 iPads/phones via built-in local Wi-Fi (no internet/login).',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 34
        },
        {
          num: 2,
          name: 'Deep-Jaw Screw-Clamp 15x Macro + 0.6x Wide Lens Set (>=15mm Jaw)',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Bugs' }
          ],
          targetCsv: 'Leaves & Bark',
          specCsv: 'Screw-tightened EVA-padded universal lens clamp (>=15mm jaw throat) with 15x glass macro + 0.6x wide',
          why: 'Must use screw-tightened EVA pad clamp (Apexel/Xenvo style, NOT spring clothespins) so it fits over thick district iPad cases & multi-lens phones.',
          qtyLabel: '4',
          qtyNum: 4,
          unitUsd: 22
        },
        {
          num: 3,
          name: '18x-22x Optical Telephoto Phone/iPad Monocular Lens + Eyecup',
          tags: [{ cls: 'birds', label: 'Birds' }],
          targetCsv: 'Birds in Canopy',
          specCsv: '18x-22x multi-coated optical telephoto lens with deep screw clamp + standalone monocular eyecup',
          why: 'Brings canopy birds (Green Jay, Kiskadee, Chachalaca) 40–80 ft away into optical range for Seek & Merlin Bird ID; doubles as handheld monocular.',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 36
        },
        {
          num: 4,
          name: 'Flexible Wrap Tripod + Universal Tablet/Phone Mount + Bluetooth Clicker',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'safety', label: 'Steady' }
          ],
          targetCsv: 'Birds & Stabilization',
          specCsv: 'Flexible rubberized fence/bench wrap tripod + spring-loaded iPad/phone mount + Bluetooth remote shutter',
          why: 'Wraps onto chain-link fences or benches; eliminates hand-shake at 18x bird zoom and lets kids snap bug/bird photos from 10 ft away via thumb remote.',
          qtyLabel: '1',
          qtyNum: 1,
          unitUsd: 25
        },
        {
          num: 5,
          name: 'Clear Vented Bug-Viewer Cups (3x Magnifier Lid + 5mm Scale Grid, 6-Pack)',
          tags: [{ cls: 'bugs', label: 'Bugs' }],
          targetCsv: 'Bugs & Pollinators',
          specCsv: '6-pack clear acrylic vented insect observation cups with 3x magnifier lid and 5mm floor grid',
          why: 'Holds ground beetles, ants, or fallen leaves steady for 30 seconds over a 5 mm grid so iPads get tack-sharp photos before gentle release.',
          qtyLabel: '1 pk',
          qtyNum: 1,
          unitUsd: 14
        },
        {
          num: 6,
          name: 'Matte 15cm Leaf Backing/Scale Cards + Lens Wipes + IP65 Latching Tote',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'safety', label: 'Care' }
          ],
          targetCsv: 'Focus & Kit Storage',
          specCsv: 'IP65 weatherproof latching classroom tote, 5 matte gray 15cm leaf scale cards, microfiber cloths + 100 lens wipes',
          why: 'Matte card stops iPad autofocus from jumping to grass behind a leaf; microfiber + Zeiss wipes clear dusty fingerprints; IP65 box organizes all 5 pods.',
          qtyLabel: '1 kit',
          qtyNum: 1,
          unitUsd: 22
        }
      ]
    },

    deluxe: {
      id: 'deluxe',
      title: 'Recommended Shopping List Per School — Tier 3: Deluxe Birding, Sound ID & STEAM Lab',
      perSchoolUsd: 465,
      items: [
        {
          num: 1,
          name: 'Wireless Wi-Fi / USB-C Pocket Microscope Wand (50x-1000x, 8 LEDs)',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves' }
          ],
          targetCsv: 'Bugs & Leaves',
          specCsv: 'Wireless 50x-1000x handheld LED digital microscope (local Wi-Fi + USB-C, zero case clip)',
          why: 'Bypasses bulky OtterBox iPad cases completely; streams live HD macro video of bark, leaf galls, and insects to 1–4 iPads simultaneously.',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 34
        },
        {
          num: 2,
          name: 'Deep-Jaw Screw-Clamp 15x Macro + 0.6x Wide Lens Set (>=15mm Jaw)',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Bugs' }
          ],
          targetCsv: 'Leaves & Bark',
          specCsv: 'Screw-tightened EVA-padded universal lens clamp (>=15mm jaw throat) with 15x glass macro + 0.6x wide',
          why: 'Fits securely over rugged district iPad cases and teacher phones for crisp close-ups of native leaflet venation and pollinators.',
          qtyLabel: '4',
          qtyNum: 4,
          unitUsd: 22
        },
        {
          num: 3,
          name: '18x-22x Optical Telephoto Phone/iPad Monocular Lens + Eyecup',
          tags: [{ cls: 'birds', label: 'Birds' }],
          targetCsv: 'Birds in Canopy',
          specCsv: '18x-22x multi-coated optical telephoto lens with deep screw clamp + standalone monocular eyecup',
          why: 'Equips two student birding pods with optical reach for 40–80 ft tree crowns and fence lines.',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 36
        },
        {
          num: 4,
          name: '8x42 Waterproof Binoculars + Universal Digiscoping Phone/Tablet Adapter',
          tags: [{ cls: 'birds', label: 'Birds' }],
          targetCsv: 'High-Clarity Bird Digiscoping',
          specCsv: '8x42 BAK4 roof-prism waterproof binoculars + universal eyepiece smartphone/iPad digiscoping clamp',
          why: 'Delivers bright, edge-to-edge RGV bird photography (Altamira Oriole, Green Jay, Harris\'s Hawk) for Campus Eco-Steward verification.',
          qtyLabel: '1 set',
          qtyNum: 1,
          unitUsd: 95
        },
        {
          num: 5,
          name: 'Flexible Wrap Tripods + Universal Tablet/Phone Mounts + Bluetooth Clickers',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'safety', label: 'Steady' }
          ],
          targetCsv: 'Birds & Stabilization',
          specCsv: 'Flexible rubberized fence/bench wrap tripods + universal iPad/phone mounts + Bluetooth remote shutters',
          why: 'Two full stabilization rigs so birding teams can clamp to chain-link fences and trigger shake-free photos remotely.',
          qtyLabel: '2',
          qtyNum: 2,
          unitUsd: 25
        },
        {
          num: 6,
          name: 'Compact USB-C / Lightning Directional Mic (for Merlin Bird Sound ID)',
          tags: [{ cls: 'birds', label: 'Birds' }],
          targetCsv: 'Bird Song Acoustic ID',
          specCsv: 'Plug-and-play cardioid mini shotgun microphone with furry windscreen (USB-C + adapter)',
          why: 'Cuts RGV wind and traffic noise so Cornell Lab Merlin Sound ID identifies hidden canopy birds by call in real time.',
          qtyLabel: '1',
          qtyNum: 1,
          unitUsd: 32
        },
        {
          num: 7,
          name: 'Clamp-On Post / Courtyard Shallow Bird Water Dish (Photo Station)',
          tags: [{ cls: 'birds', label: 'Birds' }],
          targetCsv: 'Eye-Level Bird Station',
          specCsv: 'Heavy-duty powder-coated clamp-on shallow bird bath / water dish (easy daily rinse)',
          why: 'Brings thirsty RGV songbirds down to eye level 12 ft from a shaded bench so elementary students capture effortless portraits.',
          qtyLabel: '1',
          qtyNum: 1,
          unitUsd: 24
        },
        {
          num: 8,
          name: 'Clear Vented Bug-Viewer Cups (3x Magnifier Lid + 5mm Scale Grid, 6-Pack)',
          tags: [{ cls: 'bugs', label: 'Bugs' }],
          targetCsv: 'Bugs & Pollinators',
          specCsv: '6-pack clear acrylic vented insect observation cups with 3x magnifier lid and 5mm floor grid',
          why: 'Safe 30-second catch-photograph-release vessels with built-in 5 mm measurement grid.',
          qtyLabel: '1 pk',
          qtyNum: 1,
          unitUsd: 14
        },
        {
          num: 9,
          name: 'Matte 15cm Leaf Backing/Scale Cards + Lens Wipes + IP65 Latching Tote',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'safety', label: 'Care' }
          ],
          targetCsv: 'Focus & Kit Storage',
          specCsv: 'IP65 weatherproof latching classroom tote, 5 matte gray 15cm leaf scale cards, microfiber cloths + 100 lens wipes',
          why: 'Complete classroom storage, optical cleaning supplies, matte leaf focus cards, and laminated Zero-PII lid rule card.',
          qtyLabel: '1 kit',
          qtyNum: 1,
          unitUsd: 22
        }
      ]
    }
  };

  var currentTierKey = 'standard';

  function formatUsd(amount) {
    return '$' + Number(amount).toLocaleString('en-US');
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function getCampusCount() {
    var sel = document.getElementById('campusCountSelect');
    var parsed = sel ? parseInt(sel.value, 10) : 14;
    return isNaN(parsed) || parsed < 1 ? 14 : parsed;
  }

  function renderTier() {
    var tier = TIERS[currentTierKey] || TIERS.standard;
    var campuses = getCampusCount();

    var titleEl = document.getElementById('tableTitle');
    if (titleEl) {
      titleEl.textContent = tier.title;
    }

    var tbody = document.getElementById('kitTableBody');
    if (tbody) {
      var rowsHtml = tier.items
        .map(function (item) {
          var lineSubtotal = item.qtyNum * item.unitUsd;
          var tagsHtml = item.tags
            .map(function (t) {
              return '<span class="tag ' + escapeHtml(t.cls) + '">' + escapeHtml(t.label) + '</span>';
            })
            .join(' ');
          return (
            '<tr>' +
            '<td><strong>' + item.num + '. ' + escapeHtml(item.name) + '</strong></td>' +
            '<td>' + tagsHtml + '</td>' +
            '<td>' + escapeHtml(item.why) + '</td>' +
            '<td><strong>' + escapeHtml(item.qtyLabel) + '</strong></td>' +
            '<td>' + formatUsd(item.unitUsd) + '</td>' +
            '<td><strong>' + formatUsd(lineSubtotal) + '</strong></td>' +
            '</tr>'
          );
        })
        .join('');
      tbody.innerHTML = rowsHtml;
    }

    var kpiPerSchool = document.getElementById('kpiPerSchool');
    if (kpiPerSchool) {
      kpiPerSchool.textContent = formatUsd(tier.perSchoolUsd);
    }

    var kpiGrandTotal = document.getElementById('kpiGrandTotal');
    if (kpiGrandTotal) {
      kpiGrandTotal.textContent = formatUsd(tier.perSchoolUsd * campuses);
    }

    var tierBtns = document.querySelectorAll('.tier-btn');
    tierBtns.forEach(function (btn) {
      var isMatch = btn.getAttribute('data-tier') === currentTierKey;
      btn.classList.toggle('active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });
  }

  function csvCell(val) {
    var s = String(val == null ? '' : val);
    if (/[",\n\r]/.test(s)) {
      return '"' + s.replace(/"/g, '""') + '"';
    }
    return s;
  }

  function exportPurchaseOrderCsv() {
    var tier = TIERS[currentTierKey] || TIERS.standard;
    var campuses = getCampusCount();
    var lines = [
      [
        'Item_Number',
        'Item_Name',
        'Target_Use',
        'Recommended_Spec',
        'Qty_Per_Campus',
        'Campuses',
        'Total_Units',
        'Est_Unit_Price_USD',
        'Est_Line_Total_USD'
      ].join(',')
    ];

    tier.items.forEach(function (item) {
      var totalUnits = item.qtyNum * campuses;
      var lineTotal = totalUnits * item.unitUsd;
      lines.push(
        [
          item.num,
          csvCell(item.name),
          csvCell(item.targetCsv),
          csvCell(item.specCsv),
          item.qtyNum,
          campuses,
          totalUnits,
          item.unitUsd,
          lineTotal
        ].join(',')
      );
    });

    lines.push(
      [
        'TOTAL',
        csvCell('Cool Schools Campus Nature Photo Kit (' + tier.id.toUpperCase() + ')'),
        csvCell('Leaves, Bugs & RGV Birds (COPPA Zero-PII)'),
        csvCell('TFS Grant #25065 — Donna ISD & Mercedes ISD'),
        '',
        campuses,
        '',
        tier.perSchoolUsd,
        tier.perSchoolUsd * campuses
      ].join(',')
    );

    var blob = new Blob([lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var link = document.createElement('a');
    link.href = url;
    link.download = 'Cool_Schools_Campus_Photo_Kit_PO_' + tier.id + '_' + campuses + 'campuses.csv';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1500);
  }

  document.addEventListener('DOMContentLoaded', function () {
    var tierBtns = document.querySelectorAll('.tier-btn');
    tierBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var nextTier = btn.getAttribute('data-tier');
        if (nextTier && TIERS[nextTier]) {
          currentTierKey = nextTier;
          renderTier();
        }
      });
    });

    var campusSelect = document.getElementById('campusCountSelect');
    if (campusSelect) {
      campusSelect.addEventListener('change', renderTier);
    }

    var exportBtn = document.getElementById('btnExportPoCsv');
    if (exportBtn) {
      exportBtn.addEventListener('click', exportPurchaseOrderCsv);
    }

    var printBtn = document.getElementById('btnPrintKit');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    renderTier();
  });
})();
