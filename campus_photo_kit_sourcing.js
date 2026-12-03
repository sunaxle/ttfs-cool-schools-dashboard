/**
 * Per-Package Vendor Sourcing & Purchase Links Controller
 * Campus iPad & Phone Nature Photography Kit (Birds, Leaves & Bugs)
 * Texas Trees Foundation (TTFS) x UTRGV Project Cool Schools — TFS Grant #25065
 *
 * 100% Zero-PII: localStorage stores only anonymous item checkmarks ('ttfs_photo_kit_checked_v1').
 */
(function () {
  'use strict';

  var STORAGE_KEY = 'ttfs_photo_kit_checked_v1';

  var PACKAGES = {
    starter: {
      id: 'starter',
      shortName: 'Tier 1 Starter Pod',
      kicker: 'PACKAGE 1 • STARTER ECO-STEWARD POD ($148 / SCHOOL)',
      title: 'Package 1: Starter Pod — Direct Sourcing Links ($148 / School)',
      desc: 'Equips 1 Lead Teacher + 2 Student Stations with rugged-case-safe optical tools for leaves, bark, insects, and canopy birds.',
      perSchoolUsd: 148,
      items: [
        {
          key: 'st_1_wifi_wand',
          num: 1,
          name: 'Skybasic Wireless Wi-Fi / USB-C Pocket Microscope Wand (50×–1000×, 8 LEDs)',
          skuLabel: 'Amazon ASIN: B07DVFBVPF',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves & Bark' }
          ],
          verifySpec: 'Confirm "Wi-Fi + USB" wireless iOS/iPadOS support (NOT USB-A PC-only). Built-in local Wi-Fi hotspot requires zero school internet or student login.',
          why: 'Bypasses thick OtterBox iPad cases completely—no clip needed! Up to 4 student iPads can view and snap HD insect/leaf-pore photos simultaneously.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 wand',
          unitUsd: 34,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07DVFBVPF)', url: 'https://www.amazon.com/dp/B07DVFBVPF' },
            { cls: 'amz-search', label: '🔎 Amazon Business Backup Search', url: 'https://www.amazon.com/s?k=Skybasic+Wireless+Digital+Microscope+50x+1000x+WiFi+iPad' },
            { cls: 'edu-po', label: '🔬 Carolina Biological (School PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=wireless+digital+microscope' }
          ]
        },
        {
          key: 'st_2_macro_clamp',
          num: 2,
          name: 'Apexel / Xenvo Screw-Clamp 15× Macro + Wide Lens Set (≥15 mm Jaw)',
          skuLabel: 'ASIN: B075R7MBQN / Alt: B01A6D2JVI',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Pollinators' }
          ],
          verifySpec: 'Verify universal screw-tightened clamp or heavy-duty ≥15 mm rubber pad so it fits OVER district OtterBox/STM iPad cases without removing them.',
          why: 'Locks sharp close-up focus 0.5–1.5 inches from Mesquite/Ebony leaflets, galls, and tree bark where bare iPad cameras blur out.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 sets',
          unitUsd: 22,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Apexel Kit (B075R7MBQN)', url: 'https://www.amazon.com/dp/B075R7MBQN' },
            { cls: 'amz-search', label: '🛒 Alt: Xenvo Pro 15× (B01A6D2JVI)', url: 'https://www.amazon.com/dp/B01A6D2JVI' },
            { cls: 'edu-po', label: '🏫 Apexel Official Store', url: 'https://www.shopapexel.com/collections/macro-lens' }
          ]
        },
        {
          key: 'st_3_telephoto_combo',
          num: 3,
          name: 'Apexel 18× Optical Telephoto Monocular + Mini Wrap Tripod Combo',
          skuLabel: 'Amazon ASIN: B079MJQ2SP',
          tags: [{ cls: 'birds', label: 'RGV Birds' }],
          verifySpec: 'Confirm 18× multi-coated glass telephoto with screw-clamp mount, rubber eyecup (doubles as handheld monocular), and mini tripod.',
          why: 'Brings perched Green Jays, Great Kiskadees, and Chachalacas 40–70 ft up in canopy trees into true optical focus for Seek & Merlin Bird ID.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 kit',
          unitUsd: 28,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B079MJQ2SP)', url: 'https://www.amazon.com/dp/B079MJQ2SP' },
            { cls: 'amz-search', label: '🔎 Amazon Business Backup Search', url: 'https://www.amazon.com/s?k=Apexel+18x+telephoto+phone+lens+monocular+tripod' },
            { cls: 'edu-po', label: '📷 B&H Photo Mobile Optics (PO)', url: 'https://www.bhphotovideo.com/c/buy/Smartphones-Lenses/ci/24610' }
          ]
        },
        {
          key: 'st_4_ipad_clamp',
          num: 4,
          name: 'Universal Heavy-Duty iPad / Tablet Tripod Mount Clamp + Bluetooth Clicker',
          skuLabel: 'Amazon ASIN: B07Z2MTJ97',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'steady', label: 'iPad Fit' }
          ],
          verifySpec: 'Must expand 4.7"–12.9" with deep ≥18 mm jaws so full-size school iPads inside OtterBox cases screw onto the mini tripod above!',
          why: 'Standard phone tripods only open 3.5" wide; adding this $10 tablet clamp + Bluetooth remote lets students mount school iPads steady on fences.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 clamp',
          unitUsd: 10,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07Z2MTJ97)', url: 'https://www.amazon.com/dp/B07Z2MTJ97' },
            { cls: 'amz-search', label: '🔎 Heavy-Duty iPad Clamp + Remote', url: 'https://www.amazon.com/s?k=universal+iPad+tripod+mount+clamp+heavy+duty+case+remote' },
            { cls: 'edu-po', label: '📷 B&H Photo Tablet Mounts (PO)', url: 'https://www.bhphotovideo.com/c/search?q=universal%20tablet%20tripod%20mount' }
          ]
        },
        {
          key: 'st_5_bug_cups',
          num: 5,
          name: 'Clear Vented Bug-Viewer Magnifier Cups (3× Lid + 5 mm Scale Grid, 6-Pack)',
          skuLabel: '6-Pack Grid Cups / Carson B000JQ5AZK',
          tags: [{ cls: 'bugs', label: 'Ground Bugs' }],
          verifySpec: 'Choose clear acrylic vented observation cups with a 5 mm floor grid so students never touch stinging insects and get automatic size scale.',
          why: 'Holds fast ground beetles, ants, or fallen seed pods steady for 30 seconds for crisp iPad photos before gentle release right where found.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 pack (6)',
          unitUsd: 14,
          links: [
            { cls: 'amazon', label: '🛒 Amazon 6-Pack Grid Bug Viewers', url: 'https://www.amazon.com/s?k=bug+viewer+magnifier+jar+scale+grid+6+pack+clear' },
            { cls: 'amz-search', label: '🛒 Alt: Carson BugView (B000JQ5AZK)', url: 'https://www.amazon.com/dp/B000JQ5AZK' },
            { cls: 'edu-po', label: '🔬 Carolina Biological Bug Jars (PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=insect+magnifying+viewer+jar' }
          ]
        },
        {
          key: 'st_6_tote_wipes',
          num: 6,
          name: 'Compact Weather-Tight Latching Tote + ZEISS Lens Wipes + Matte Focus Card',
          skuLabel: 'ZEISS ASIN: B00GL64QG6 + Latching Box',
          tags: [
            { cls: 'leaves', label: 'Focus Card' },
            { cls: 'steady', label: 'Kit Care' }
          ],
          verifySpec: 'Combine 1 box of ZEISS pre-moistened lens wipes, 1 gasket-sealed latching plastic box (12 qt), and matte gray cardstock/focus card.',
          why: 'Matte gray card behind a narrow leaf stops iPad autofocus from jumping to grass; ZEISS wipes clean sunscreen/fingerprints off iPad cameras.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 kit',
          unitUsd: 18,
          links: [
            { cls: 'amazon', label: '🛒 ZEISS Lens Wipes (B00GL64QG6)', url: 'https://www.amazon.com/dp/B00GL64QG6' },
            { cls: 'amz-search', label: '🛒 Gasket Weather-Tight Tote (12 Qt)', url: 'https://www.amazon.com/s?k=Sterilite+gasket+box+weather+tight+latching+12+quart' },
            { cls: 'edu-po', label: '🛒 Waterproof Matte Gray Scale Card', url: 'https://www.amazon.com/s?k=18%25+matte+gray+focus+scale+card+photography+waterproof' }
          ]
        }
      ]
    },

    standard: {
      id: 'standard',
      shortName: 'Tier 2 Classroom Kit',
      kicker: '⭐ RECOMMENDED PACKAGE • TIER 2 CLASSROOM 5-TEAM FIELD KIT ($289 / SCHOOL)',
      title: 'Package 2: Classroom 5-Team Kit — Direct Sourcing Links ($289 / School)',
      desc: 'Recommended turnkey kit for Donna ISD & Mercedes ISD: equips 20–25 students in 5 pods to photograph leaves, bark, insects, and RGV canopy birds.',
      perSchoolUsd: 289,
      items: [
        {
          key: 'std_1_wifi_wand',
          num: 1,
          name: 'Skybasic Wireless Wi-Fi / USB-C Pocket Microscope Wand (50×–1000×, 8 LEDs)',
          skuLabel: 'Amazon ASIN: B07DVFBVPF',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves & Bark' }
          ],
          verifySpec: 'Confirm "Wi-Fi + USB" wireless iOS/iPadOS model (NOT USB-only). Broadcasts its own local Wi-Fi signal—zero school internet or student login.',
          why: 'Zero physical clip needed—completely ignores thick OtterBox iPad cases! Two wands let 2 insect/bark pods stream live HD macro video to 4 iPads each.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 wands',
          unitUsd: 34,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07DVFBVPF)', url: 'https://www.amazon.com/dp/B07DVFBVPF' },
            { cls: 'amz-search', label: '🔎 Amazon Business Backup Search', url: 'https://www.amazon.com/s?k=Skybasic+Wireless+Digital+Microscope+50x+1000x+WiFi+iPad' },
            { cls: 'edu-po', label: '🔬 Carolina Biological (School PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=wireless+digital+microscope' }
          ]
        },
        {
          key: 'std_2_macro_clamp',
          num: 2,
          name: 'Apexel / Xenvo Screw-Clamp 15× Macro + 0.6× Wide Lens Set (≥15 mm Jaw)',
          skuLabel: 'ASIN: B075R7MBQN / Alt: B01A6D2JVI',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Pollinators' }
          ],
          verifySpec: 'Must use screw-tightened EVA-padded universal clamp (Apexel) or ≥15 mm TruGrip clamp (Xenvo)—do NOT buy cheap spring clothespin clips.',
          why: 'Four macro sets equip 4 student pods + teacher phone to capture razor-sharp leaf venation, chlorosis, insect galls, and flower pollinators.',
          qtyPerSchool: 4,
          qtyUnitLabel: '4 sets',
          unitUsd: 22,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Apexel Screw-Clamp (B075R7MBQN)', url: 'https://www.amazon.com/dp/B075R7MBQN' },
            { cls: 'amz-search', label: '🛒 Alt: Xenvo Pro 15× (B01A6D2JVI)', url: 'https://www.amazon.com/dp/B01A6D2JVI' },
            { cls: 'edu-po', label: '🏫 Apexel Official Store', url: 'https://www.shopapexel.com/collections/macro-lens' }
          ]
        },
        {
          key: 'std_3_telephoto',
          num: 3,
          name: 'Apexel 18×–22× Optical Telephoto Phone/iPad Monocular Lens + Eyecup',
          skuLabel: 'ASIN: B07KXCZJFG (22×) / B079MJQ2SP (18×)',
          tags: [{ cls: 'birds', label: 'Canopy Birds' }],
          verifySpec: 'Confirm 18× or 22× optical glass telephoto with screw-clamp universal mount and rubber eyecup so kids can also scout handheld.',
          why: 'Brings Green Jays, Great Kiskadees, and Plain Chachalacas 40–80 ft away into clear optical range so Seek & Merlin Bird ID identify them instantly.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 lenses',
          unitUsd: 36,
          links: [
            { cls: 'amazon', label: '🛒 Amazon 22× Kit (B07KXCZJFG)', url: 'https://www.amazon.com/dp/B07KXCZJFG' },
            { cls: 'amz-search', label: '🛒 Alt: 18× Kit (B079MJQ2SP)', url: 'https://www.amazon.com/dp/B079MJQ2SP' },
            { cls: 'edu-po', label: '📷 B&H Photo Mobile Telephoto (PO)', url: 'https://www.bhphotovideo.com/c/buy/Smartphones-Lenses/ci/24610' }
          ]
        },
        {
          key: 'std_4a_tripod',
          num: 4,
          name: 'UBeesize Flexible Fence-Wrap Tripod + Wireless Bluetooth Shutter Clicker',
          skuLabel: 'Amazon ASIN: B06Y2VP3C7',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'steady', label: 'Zero Shake' }
          ],
          verifySpec: 'Confirm rubberized bendable "octopus" legs + 1/4"-20 ball head + included Bluetooth remote shutter button (pairs natively with iPad/iPhone).',
          why: 'Wraps tightly around schoolyard chain-link fences, benches, or low branches; thumb remote snaps bird/butterfly photos from 10 ft away with zero shake!',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 tripod+remote',
          unitUsd: 15,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B06Y2VP3C7)', url: 'https://www.amazon.com/dp/B06Y2VP3C7' },
            { cls: 'amz-search', label: '🔎 Flexible Wrap Tripod + Remote Search', url: 'https://www.amazon.com/s?k=UBeesize+flexible+tripod+with+wireless+remote' },
            { cls: 'edu-po', label: '📷 B&H Flexible Mini Tripods (PO)', url: 'https://www.bhphotovideo.com/c/search?q=flexible%20mini%20tripod%20bluetooth%20remote' }
          ]
        },
        {
          key: 'std_4b_ipad_mount',
          num: 5,
          name: 'Universal Heavy-Duty iPad / Tablet Tripod Mount Adapter (OtterBox Compatible)',
          skuLabel: 'Amazon ASIN: B07Z2MTJ97',
          tags: [
            { cls: 'birds', label: 'iPad Mount' },
            { cls: 'steady', label: 'OtterBox Safe' }
          ],
          verifySpec: 'Threads onto the 1/4"-20 ball head of Item #4 above; verify wide 4.7"–12.9" opening and deep ≥18 mm claws for rugged school iPad cases.',
          why: 'Lets student iPads (not just teacher phones) lock safely onto the fence-wrap tripod without ever removing district protective cases.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 iPad mount',
          unitUsd: 10,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07Z2MTJ97)', url: 'https://www.amazon.com/dp/B07Z2MTJ97' },
            { cls: 'amz-search', label: '🔎 Heavy-Duty Case Tablet Mount Search', url: 'https://www.amazon.com/s?k=heavy+duty+tablet+tripod+mount+thick+case+iPad' },
            { cls: 'edu-po', label: '📷 B&H Universal Tablet Clamps (PO)', url: 'https://www.bhphotovideo.com/c/search?q=universal%20tablet%20tripod%20mount%20case' }
          ]
        },
        {
          key: 'std_5_bug_cups',
          num: 6,
          name: 'Clear Vented Bug-Viewer Magnifier Cups (3× Lid + 5 mm Floor Grid, 6-Pack)',
          skuLabel: '6-Pack Grid Cups / Carson B000JQ5AZK',
          tags: [{ cls: 'bugs', label: 'Bugs & Seeds' }],
          verifySpec: '6-pack clear vented acrylic insect jars (~2.8" wide) with 3×/5× magnifying lid and molded 5 mm measurement grid on the bottom.',
          why: 'Gives all 5 student teams + teacher a safe 30-second "catch, photograph over 5 mm scale grid, and gently release" vessel.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 pack (6)',
          unitUsd: 14,
          links: [
            { cls: 'amazon', label: '🛒 Amazon 6-Pack Grid Bug Viewers', url: 'https://www.amazon.com/s?k=bug+viewer+magnifier+jar+scale+grid+6+pack+clear' },
            { cls: 'amz-search', label: '🛒 Alt: Carson BugView (B000JQ5AZK)', url: 'https://www.amazon.com/dp/B000JQ5AZK' },
            { cls: 'edu-po', label: '🔬 Carolina Biological Bug Jars (PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=insect+magnifying+viewer+jar' }
          ]
        },
        {
          key: 'std_6_tote_care',
          num: 7,
          name: 'IP65 Gasket Latching Classroom Tote + 100 ZEISS Lens Wipes + Matte Focus Cards',
          skuLabel: 'ZEISS ASIN: B00GL64QG6 + 20-Qt Gasket Tote',
          tags: [
            { cls: 'leaves', label: 'Focus Cards' },
            { cls: 'steady', label: 'Storage' }
          ],
          verifySpec: '20-quart Sterilite/Iris gasket weather-tight latching bin + 100-pack ZEISS pre-moistened wipes + 5 matte gray 15 cm ruler/focus cards.',
          why: 'Holding a matte gray card behind narrow native leaves forces iPad autofocus onto the leaf; weather-tight tote keeps all 5 team pods dust-free.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 kit',
          unitUsd: 22,
          links: [
            { cls: 'amazon', label: '🛒 ZEISS 100-Pack Wipes (B00GL64QG6)', url: 'https://www.amazon.com/dp/B00GL64QG6' },
            { cls: 'amz-search', label: '🛒 20-Qt Gasket Latching Field Tote', url: 'https://www.amazon.com/s?k=Sterilite+20+quart+gasket+box+weather+tight+latching' },
            { cls: 'edu-po', label: '🛒 Matte Gray 15cm Scale/Focus Cards', url: 'https://www.amazon.com/s?k=18%25+matte+gray+focus+scale+card+photography+waterproof' }
          ]
        }
      ]
    },

    deluxe: {
      id: 'deluxe',
      shortName: 'Tier 3 Deluxe Birding Lab',
      kicker: 'PACKAGE 3 • DELUXE BIRDING, DIGISCOPING & SOUND ID LAB ($465 / SCHOOL)',
      title: 'Package 3: Deluxe Birding & STEAM Lab — Direct Sourcing Links ($465 / School)',
      desc: 'Includes the full Tier 2 Classroom Kit PLUS Celestron 8×42 waterproof binoculars, 3-axis digiscoping adapter, USB-C directional bird-song mic, and courtyard bird water station.',
      perSchoolUsd: 465,
      items: [
        {
          key: 'dlx_1_wifi_wand',
          num: 1,
          name: 'Skybasic Wireless Wi-Fi / USB-C Pocket Microscope Wand (50×–1000×, 8 LEDs)',
          skuLabel: 'Amazon ASIN: B07DVFBVPF',
          tags: [
            { cls: 'bugs', label: 'Bugs' },
            { cls: 'leaves', label: 'Leaves & Bark' }
          ],
          verifySpec: 'Wireless iOS/iPadOS + USB model; zero physical clip required over thick OtterBox cases.',
          why: 'Streams live HD macro video of bark, leaf pores, and insects to 1–4 iPads simultaneously with zero internet or logins.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 wands',
          unitUsd: 34,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07DVFBVPF)', url: 'https://www.amazon.com/dp/B07DVFBVPF' },
            { cls: 'amz-search', label: '🔎 Amazon Business Backup Search', url: 'https://www.amazon.com/s?k=Skybasic+Wireless+Digital+Microscope+50x+1000x+WiFi+iPad' },
            { cls: 'edu-po', label: '🔬 Carolina Biological (School PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=wireless+digital+microscope' }
          ]
        },
        {
          key: 'dlx_2_macro_clamp',
          num: 2,
          name: 'Apexel / Xenvo Screw-Clamp 15× Macro + 0.6× Wide Lens Set (≥15 mm Jaw)',
          skuLabel: 'ASIN: B075R7MBQN / Alt: B01A6D2JVI',
          tags: [
            { cls: 'leaves', label: 'Leaves' },
            { cls: 'bugs', label: 'Pollinators' }
          ],
          verifySpec: 'Screw-tightened EVA-padded universal clamp (NOT spring clothespins) for rugged school iPad cases.',
          why: 'Equips 4 student leaf/pollinator pods with razor-sharp close-up optics.',
          qtyPerSchool: 4,
          qtyUnitLabel: '4 sets',
          unitUsd: 22,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Apexel Screw-Clamp (B075R7MBQN)', url: 'https://www.amazon.com/dp/B075R7MBQN' },
            { cls: 'amz-search', label: '🛒 Alt: Xenvo Pro 15× (B01A6D2JVI)', url: 'https://www.amazon.com/dp/B01A6D2JVI' },
            { cls: 'edu-po', label: '🏫 Apexel Official Store', url: 'https://www.shopapexel.com/collections/macro-lens' }
          ]
        },
        {
          key: 'dlx_3_telephoto',
          num: 3,
          name: 'Apexel 18×–22× Optical Telephoto Phone/iPad Monocular Lens + Eyecup',
          skuLabel: 'ASIN: B07KXCZJFG / B079MJQ2SP',
          tags: [{ cls: 'birds', label: 'Canopy Birds' }],
          verifySpec: '18×–22× multi-coated telephoto with universal screw clamp + standalone monocular eyecup.',
          why: 'Equips two student birding pods with lightweight optical reach for 40–80 ft tree crowns.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 lenses',
          unitUsd: 36,
          links: [
            { cls: 'amazon', label: '🛒 Amazon 22× Kit (B07KXCZJFG)', url: 'https://www.amazon.com/dp/B07KXCZJFG' },
            { cls: 'amz-search', label: '🛒 Alt: 18× Kit (B079MJQ2SP)', url: 'https://www.amazon.com/dp/B079MJQ2SP' },
            { cls: 'edu-po', label: '📷 B&H Photo Mobile Telephoto (PO)', url: 'https://www.bhphotovideo.com/c/buy/Smartphones-Lenses/ci/24610' }
          ]
        },
        {
          key: 'dlx_4_binoculars',
          num: 4,
          name: 'Celestron Outland X 8×42 Waterproof Roof-Prism Binoculars',
          skuLabel: 'Model #71346 • ASIN: B004KM82IQ',
          tags: [{ cls: 'birds', label: 'Pro Birding' }],
          verifySpec: 'Celestron Model #71346 (8×42 BaK-4 glass, nitrogen-purged waterproof/fogproof, twist-up eyecups for digiscoping).',
          why: 'Bright, wide-field optics for spotting Altamira Orioles, Green Jays, and Harris\'s Hawks in dense schoolyard or resaca canopies.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 binocular',
          unitUsd: 60,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B004KM82IQ)', url: 'https://www.amazon.com/dp/B004KM82IQ' },
            { cls: 'amz-search', label: '🔎 Celestron 71346 Outland X 8×42', url: 'https://www.amazon.com/s?k=Celestron+71346+Outland+X+8x42+Binoculars' },
            { cls: 'edu-po', label: '📷 B&H Photo Edu (#71346 PO)', url: 'https://www.bhphotovideo.com/c/search?q=Celestron%20Outland%20X%208x42%2071346' }
          ]
        },
        {
          key: 'dlx_5_nexyz',
          num: 5,
          name: 'Celestron NexYZ 3-Axis Universal Digiscoping Smartphone Adapter',
          skuLabel: 'Model #81055 • ASIN: B07D7V3B8M',
          tags: [
            { cls: 'birds', label: 'Digiscoping' },
            { cls: 'steady', label: '3-Axis Knob' }
          ],
          verifySpec: 'Celestron Model #81055 with geared X-Y-Z alignment knobs (fits 30–60 mm binocular eyepieces & phones inside cases).',
          why: 'Clamps a teacher/Eco-Steward phone onto the 8×42 Celestron binoculars in 15 seconds for crisp, Research-Grade iNaturalist bird portraits.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 adapter',
          unitUsd: 35,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07D7V3B8M)', url: 'https://www.amazon.com/dp/B07D7V3B8M' },
            { cls: 'amz-search', label: '🔎 Celestron 81055 NexYZ Adapter', url: 'https://www.amazon.com/s?k=Celestron+81055+NexYZ+3-Axis+Universal+Smartphone+Adapter' },
            { cls: 'edu-po', label: '📷 B&H Photo Edu (#81055 PO)', url: 'https://www.bhphotovideo.com/c/search?q=Celestron%20NexYZ%2081055' }
          ]
        },
        {
          key: 'dlx_6_tripods',
          num: 6,
          name: 'UBeesize Flexible Fence-Wrap Tripods + Wireless Bluetooth Shutter Clickers',
          skuLabel: 'Amazon ASIN: B06Y2VP3C7',
          tags: [
            { cls: 'birds', label: 'Birds' },
            { cls: 'steady', label: '2 Rigs' }
          ],
          verifySpec: 'Two complete flexible wrap tripods + 2 Bluetooth shutter remotes so two birding teams can shoot shake-free simultaneously.',
          why: 'Eliminates hand-shake on fence rails and courtyard benches.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 tripods',
          unitUsd: 15,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B06Y2VP3C7)', url: 'https://www.amazon.com/dp/B06Y2VP3C7' },
            { cls: 'amz-search', label: '🔎 Flexible Wrap Tripod + Remote', url: 'https://www.amazon.com/s?k=UBeesize+flexible+tripod+with+wireless+remote' },
            { cls: 'edu-po', label: '📷 B&H Flexible Mini Tripods (PO)', url: 'https://www.bhphotovideo.com/c/search?q=flexible%20mini%20tripod%20bluetooth%20remote' }
          ]
        },
        {
          key: 'dlx_7_ipad_mounts',
          num: 7,
          name: 'Universal Heavy-Duty iPad / Tablet Tripod Clamp Adapters (OtterBox Safe)',
          skuLabel: 'Amazon ASIN: B07Z2MTJ97',
          tags: [{ cls: 'steady', label: '2 iPad Mounts' }],
          verifySpec: 'Wide 4.7"–12.9" heavy-duty clamps with deep ≥18 mm jaws for rugged district iPad cases.',
          why: 'Pairs with both flexible fence tripods above.',
          qtyPerSchool: 2,
          qtyUnitLabel: '2 mounts',
          unitUsd: 10,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Direct (B07Z2MTJ97)', url: 'https://www.amazon.com/dp/B07Z2MTJ97' },
            { cls: 'amz-search', label: '🔎 Heavy-Duty Case Tablet Mount', url: 'https://www.amazon.com/s?k=heavy+duty+tablet+tripod+mount+thick+case+iPad' },
            { cls: 'edu-po', label: '📷 B&H Universal Tablet Clamps (PO)', url: 'https://www.bhphotovideo.com/c/search?q=universal%20tablet%20tripod%20mount%20case' }
          ]
        },
        {
          key: 'dlx_8_mic',
          num: 8,
          name: 'BOYA Mini Directional Cardioid Shotgun Mic + Furry Windscreen (USB-C / Mobile)',
          skuLabel: 'BOYA BY-MM1 USB-C / BH #BOBYMM1',
          tags: [{ cls: 'birds', label: 'Merlin Sound ID' }],
          verifySpec: 'Choose USB-C plug-and-play version (plus Lightning dongle if campus uses older 9th-Gen Lightning iPads) with furry "deadcat" windscreen.',
          why: 'Cuts RGV breeze and distant traffic noise so Cornell Lab Merlin Sound ID identifies singing canopy birds in real time!',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 mic kit',
          unitUsd: 32,
          links: [
            { cls: 'amazon', label: '🛒 Amazon BOYA USB-C Shotgun Mic', url: 'https://www.amazon.com/s?k=BOYA+BY-MM1+USB-C+mini+shotgun+microphone+iPad+iPhone' },
            { cls: 'amz-search', label: '🔎 Alt: USB-C Mini Directional Mic', url: 'https://www.amazon.com/s?k=USB-C+mini+cardioid+directional+microphone+windscreen+iPad' },
            { cls: 'edu-po', label: '📷 B&H Photo BOYA BY-MM1 (PO)', url: 'https://www.bhphotovideo.com/c/search?q=BOYA%20BY-MM1%20shotgun%20microphone' }
          ]
        },
        {
          key: 'dlx_9_bird_bath',
          num: 9,
          name: 'Clamp-On Courtyard / Post Shallow Bird Water Dish (Eye-Level Photo Station)',
          skuLabel: 'Powder-Coated Clamp-On Shallow Dish',
          tags: [{ cls: 'birds', label: 'Eye-Level Birds' }],
          verifySpec: '10"–12" shallow (<2" deep) metal or poly dish with steel C-clamp for courtyard fence posts or shaded bench rails; lifts out for 10-second daily rinse.',
          why: 'Draws thirsty RGV songbirds down to eye level 12 ft from a shaded bench so even Pre-K–2 students capture effortless close-up bird photos.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 station',
          unitUsd: 24,
          links: [
            { cls: 'amazon', label: '🛒 Amazon Clamp-On Bird Bath Dish', url: 'https://www.amazon.com/s?k=clamp+on+deck+rail+metal+bird+bath+bowl+shallow' },
            { cls: 'amz-search', label: '🛒 Home Depot Clamp Bird Baths', url: 'https://www.homedepot.com/s/clamp%20on%20deck%20bird%20bath' },
            { cls: 'edu-po', label: '🛒 Walmart Business Clamp Bird Dish', url: 'https://www.walmart.com/search?q=clamp+on+rail+bird+bath+dish' }
          ]
        },
        {
          key: 'dlx_10_bug_cups',
          num: 10,
          name: 'Clear Vented Bug-Viewer Magnifier Cups (3× Lid + 5 mm Floor Grid, 6-Pack)',
          skuLabel: '6-Pack Grid Cups / Carson B000JQ5AZK',
          tags: [{ cls: 'bugs', label: 'Bugs & Seeds' }],
          verifySpec: '6-pack clear vented acrylic insect jars with magnifying lid and 5 mm bottom grid.',
          why: 'Safe 30-second catch-photograph-release cups for ground beetles, ants, and seed pods.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 pack (6)',
          unitUsd: 14,
          links: [
            { cls: 'amazon', label: '🛒 Amazon 6-Pack Grid Bug Viewers', url: 'https://www.amazon.com/s?k=bug+viewer+magnifier+jar+scale+grid+6+pack+clear' },
            { cls: 'amz-search', label: '🛒 Alt: Carson BugView (B000JQ5AZK)', url: 'https://www.amazon.com/dp/B000JQ5AZK' },
            { cls: 'edu-po', label: '🔬 Carolina Biological Bug Jars (PO)', url: 'https://www.carolina.com/catalog/search-results.jsp?question=insect+magnifying+viewer+jar' }
          ]
        },
        {
          key: 'dlx_11_tote_care',
          num: 11,
          name: 'IP65 Gasket Latching Classroom Tote + 100 ZEISS Lens Wipes + Matte Focus Cards',
          skuLabel: 'ZEISS ASIN: B00GL64QG6 + Gasket Tote',
          tags: [
            { cls: 'leaves', label: 'Focus Cards' },
            { cls: 'steady', label: 'Storage' }
          ],
          verifySpec: 'Weather-tight latching tote + 100 ZEISS lens wipes + matte gray 15 cm leaf focus/scale cards.',
          why: 'Organizes all pods, cleans dusty lenses, and forces sharp iPad focus on narrow leaflets.',
          qtyPerSchool: 1,
          qtyUnitLabel: '1 kit',
          unitUsd: 22,
          links: [
            { cls: 'amazon', label: '🛒 ZEISS 100-Pack Wipes (B00GL64QG6)', url: 'https://www.amazon.com/dp/B00GL64QG6' },
            { cls: 'amz-search', label: '🛒 Gasket Latching Field Tote', url: 'https://www.amazon.com/s?k=Sterilite+20+quart+gasket+box+weather+tight+latching' },
            { cls: 'edu-po', label: '🛒 Matte Gray 15cm Scale/Focus Cards', url: 'https://www.amazon.com/s?k=18%25+matte+gray+focus+scale+card+photography+waterproof' }
          ]
        }
      ]
    }
  };

  var currentPkgKey = 'standard';
  var checkedMap = loadCheckedState();

  function loadCheckedState() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (e) {
      return {};
    }
  }

  function saveCheckedState() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(checkedMap));
    } catch (e) {
      /* ignore private-mode quota */
    }
  }

  function formatUsd(n) {
    return '$' + Number(n).toLocaleString('en-US');
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function getCampusCount() {
    var sel = document.getElementById('sourcingCampusSelect');
    var parsed = sel ? parseInt(sel.value, 10) : 14;
    return isNaN(parsed) || parsed < 1 ? 14 : parsed;
  }

  function updateChecklistProgress() {
    var pkg = PACKAGES[currentPkgKey] || PACKAGES.standard;
    var done = 0;
    pkg.items.forEach(function (it) {
      if (checkedMap[it.key]) {
        done += 1;
      }
    });
    var el = document.getElementById('sourcedProgressText');
    if (el) {
      el.textContent = 'Cart Checklist: ' + done + ' / ' + pkg.items.length + ' items checked';
    }
  }

  function renderSourcingPage() {
    var pkg = PACKAGES[currentPkgKey] || PACKAGES.standard;
    var campuses = getCampusCount();

    var wbKicker = document.getElementById('wbKicker');
    var wbTitle = document.getElementById('wbTitle');
    var wbDesc = document.getElementById('wbDesc');
    if (wbKicker) wbKicker.textContent = pkg.kicker;
    if (wbTitle) wbTitle.textContent = pkg.title;
    if (wbDesc) wbDesc.textContent = pkg.desc;

    var rcptPkgName = document.getElementById('rcptPkgName');
    var rcptPerSchool = document.getElementById('rcptPerSchool');
    var rcptCampuses = document.getElementById('rcptCampuses');
    var rcptGrandTotal = document.getElementById('rcptGrandTotal');
    if (rcptPkgName) rcptPkgName.textContent = pkg.shortName;
    if (rcptPerSchool) rcptPerSchool.textContent = formatUsd(pkg.perSchoolUsd);
    if (rcptCampuses) rcptCampuses.textContent = campuses + (campuses === 1 ? ' Campus' : ' Schools');
    if (rcptGrandTotal) rcptGrandTotal.textContent = formatUsd(pkg.perSchoolUsd * campuses);

    var btns = document.querySelectorAll('.pkg-select-btn');
    btns.forEach(function (btn) {
      var active = btn.getAttribute('data-pkg') === currentPkgKey;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
    });

    var container = document.getElementById('sourcingCardsContainer');
    if (container) {
      var html = pkg.items
        .map(function (item) {
          var isChecked = Boolean(checkedMap[item.key]);
          var totalUnits = item.qtyPerSchool * campuses;
          var perSchoolSubtotal = item.qtyPerSchool * item.unitUsd;
          var multiCampusSubtotal = totalUnits * item.unitUsd;

          var tagsHtml = item.tags
            .map(function (t) {
              return '<span class="s-tag ' + escapeHtml(t.cls) + '">' + escapeHtml(t.label) + '</span>';
            })
            .join('');
          tagsHtml += ' <span class="s-tag sku">' + escapeHtml(item.skuLabel) + '</span>';

          var linksHtml = item.links
            .map(function (lnk) {
              return (
                '<a class="v-link ' +
                escapeHtml(lnk.cls) +
                '" href="' +
                escapeHtml(lnk.url) +
                '" target="_blank" rel="noopener noreferrer">' +
                escapeHtml(lnk.label) +
                ' &nearr;</a>'
              );
            })
            .join('');

          var qtySummary =
            campuses === 1
              ? item.qtyUnitLabel + ' × ' + formatUsd(item.unitUsd)
              : item.qtyPerSchool + '/school • ' + totalUnits + ' total units (' + formatUsd(multiCampusSubtotal) + ')';

          return (
            '<article class="sourcing-card' +
            (isChecked ? ' checked' : '') +
            '" data-card-key="' +
            escapeHtml(item.key) +
            '">' +
            '<div class="card-top-row">' +
            '<div class="card-title-group">' +
            '<div class="card-tags">' +
            tagsHtml +
            '</div>' +
            '<h3>' +
            item.num +
            '. ' +
            escapeHtml(item.name) +
            '</h3>' +
            '</div>' +
            '<div class="card-price-box">' +
            '<strong>' +
            formatUsd(perSchoolSubtotal) +
            ' / school</strong>' +
            '<span>' +
            escapeHtml(qtySummary) +
            '</span>' +
            '</div>' +
            '</div>' +
            '<div class="spec-verify-box">' +
            '<strong>✔ Spec to Verify Before Checkout:</strong> ' +
            escapeHtml(item.verifySpec) +
            '</div>' +
            '<p class="card-why">' +
            escapeHtml(item.why) +
            '</p>' +
            '<div class="vendor-links-row">' +
            '<div class="vendor-btns">' +
            linksHtml +
            '</div>' +
            '<label class="sourced-check-label">' +
            '<input type="checkbox" class="sourced-item-chk" data-item-key="' +
            escapeHtml(item.key) +
            '"' +
            (isChecked ? ' checked' : '') +
            ' />' +
            '<span>Added to Cart / PO</span>' +
            '</label>' +
            '</div>' +
            '</article>'
          );
        })
        .join('');
      container.innerHTML = html;

      var checkboxes = container.querySelectorAll('.sourced-item-chk');
      checkboxes.forEach(function (chk) {
        chk.addEventListener('change', function () {
          var key = chk.getAttribute('data-item-key');
          if (!key) return;
          checkedMap[key] = chk.checked;
          saveCheckedState();
          var card = chk.closest('.sourcing-card');
          if (card) {
            card.classList.toggle('checked', chk.checked);
          }
          updateChecklistProgress();
        });
      });
    }

    updateChecklistProgress();
  }

  function buildPlainTextOrderList() {
    var pkg = PACKAGES[currentPkgKey] || PACKAGES.standard;
    var campuses = getCampusCount();
    var out = [
      'TTFS x UTRGV Project Cool Schools — Campus iPad & Phone Photo Kit Purchase List',
      'Package: ' + pkg.shortName + ' (' + formatUsd(pkg.perSchoolUsd) + '/school)',
      'Campuses: ' + campuses + '  |  Estimated Grand Total: ' + formatUsd(pkg.perSchoolUsd * campuses),
      '-------------------------------------------------------------------------'
    ];
    pkg.items.forEach(function (item) {
      var totalUnits = item.qtyPerSchool * campuses;
      out.push(
        item.num +
          '. ' +
          item.name +
          ' [' +
          item.skuLabel +
          ']\n' +
          '   Qty: ' +
          item.qtyPerSchool +
          ' per school (' +
          totalUnits +
          ' total units) @ ' +
          formatUsd(item.unitUsd) +
          ' = ' +
          formatUsd(totalUnits * item.unitUsd) +
          '\n' +
          '   Primary Link: ' +
          item.links[0].url +
          '\n' +
          '   School PO / Backup: ' +
          item.links[item.links.length - 1].url
      );
    });
    return out.join('\n');
  }

  function copyOrderList() {
    var txt = buildPlainTextOrderList();
    var toast = document.getElementById('copyToast');
    function showToast() {
      if (!toast) return;
      toast.style.display = 'block';
      setTimeout(function () {
        toast.style.display = 'none';
      }, 3200);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(showToast).catch(showToast);
    } else {
      showToast();
    }
  }

  function csvCell(v) {
    var s = String(v == null ? '' : v);
    if (/[",\n\r]/.test(s)) {
      return '"' + s.replace(/"/g, '""') + '"';
    }
    return s;
  }

  function downloadSourcingCsv() {
    var pkg = PACKAGES[currentPkgKey] || PACKAGES.standard;
    var campuses = getCampusCount();
    var rows = [
      [
        'Package',
        'Item_Number',
        'Item_Name',
        'Model_or_ASIN',
        'Qty_Per_School',
        'Campuses',
        'Total_Order_Units',
        'Est_Unit_USD',
        'Est_Line_Total_USD',
        'Primary_Purchase_URL',
        'Backup_Search_URL',
        'School_PO_Vendor_URL'
      ].join(',')
    ];

    pkg.items.forEach(function (item) {
      var totalUnits = item.qtyPerSchool * campuses;
      rows.push(
        [
          csvCell(pkg.shortName),
          item.num,
          csvCell(item.name),
          csvCell(item.skuLabel),
          item.qtyPerSchool,
          campuses,
          totalUnits,
          item.unitUsd,
          totalUnits * item.unitUsd,
          csvCell(item.links[0] ? item.links[0].url : ''),
          csvCell(item.links[1] ? item.links[1].url : ''),
          csvCell(item.links[2] ? item.links[2].url : '')
        ].join(',')
      );
    });

    rows.push(
      [
        csvCell(pkg.shortName),
        'TOTAL',
        csvCell('Estimated Package Total'),
        '',
        '',
        campuses,
        '',
        pkg.perSchoolUsd,
        pkg.perSchoolUsd * campuses,
        'https://sunaxle.github.io/ttfs-cool-schools-dashboard/campus_photo_kit_sourcing.html',
        '',
        ''
      ].join(',')
    );

    var blob = new Blob([rows.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8;' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'Cool_Schools_Photo_Kit_Sourcing_Links_' + pkg.id + '_' + campuses + 'campuses.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1500);
  }

  document.addEventListener('DOMContentLoaded', function () {
    var pkgBtns = document.querySelectorAll('.pkg-select-btn');
    pkgBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var next = btn.getAttribute('data-pkg');
        if (next && PACKAGES[next]) {
          currentPkgKey = next;
          renderSourcingPage();
        }
      });
    });

    var campusSel = document.getElementById('sourcingCampusSelect');
    if (campusSel) {
      campusSel.addEventListener('change', renderSourcingPage);
    }

    var copyBtn = document.getElementById('btnCopyOrderList');
    if (copyBtn) {
      copyBtn.addEventListener('click', copyOrderList);
    }

    var csvBtn = document.getElementById('btnDownloadSourcingCsv');
    if (csvBtn) {
      csvBtn.addEventListener('click', downloadSourcingCsv);
    }

    var printBtn = document.getElementById('btnPrintSourcing');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    var resetBtn = document.getElementById('btnResetChecks');
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        checkedMap = {};
        saveCheckedState();
        renderSourcingPage();
      });
    }

    renderSourcingPage();
  });
})();
