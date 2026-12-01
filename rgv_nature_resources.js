/**
 * RGV Nature & Science Family Explorer — Interactive Directory & Visual Photo Menu Controller
 * Texas Trees Foundation (TTFS) × UTRGV Project Cool Schools
 *
 * Strict IIFE isolation, Zero Student PII (COPPA/FERPA campus/device-only anonymous
 * field passport), Mid-Valley (Weslaco, Mercedes, Donna) priority ranking,
 * 4-county Rio Grande Valley coverage (Hidalgo, Cameron, Willacy, Starr), and
 * publicly available Wikimedia Commons & local RGV photo thumbnails for every card.
 */

(function () {
  'use strict';

  var STORAGE_KEY = 'ttfs_rgv_family_passport_v1';
  var FALLBACK_PHOTO = 'assets/realistic_thornscrub.jpg';

  var RGV_LOCATIONS = [
    {
      id: 'estero_llano_grande',
      name: 'Estero Llano Grande State Park (World Birding Center)',
      city: 'Weslaco, TX',
      county: 'Hidalgo',
      regionTier: 'midvalley',
      priorityLabel: '⭐ Mid-Valley Priority (Weslaco)',
      distanceNote: '5–10 mins from Donna & Mercedes schools',
      address: '3301 S. International Blvd (FM 1015), Weslaco, TX 78596',
      treesAndHabitat: 'Montezuma Bald Cypress groves, Texas Ebony, Anacua, Tropical Wetlands & Resacas',
      kidHighlight: 'Walk across wooden boardwalks over Ibis Pond and Alligator Lake, spot Green Jays & Plain Chachalacas, and borrow family birding binoculars!',
      familyInfo: 'Wheelchair/stroller-friendly boardwalks, visitor deck, tram tours, and shaded picnic areas.',
      url: 'https://tpwd.texas.gov/state-parks/estero-llano-grande',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7d/A_resaca_in_Estero_Llano_Grande_State_Park%2C_Hidalgo_County%2C_Texas%2C_USA_%2813_April_2016%29.jpg/500px-A_resaca_in_Estero_Llano_Grande_State_Park%2C_Hidalgo_County%2C_Texas%2C_USA_%2813_April_2016%29.jpg',
      imageCaption: '📷 Resaca & Montezuma Cypress Boardwalk at Estero Llano Grande (Weslaco)',
      mapX: 228,
      mapY: 162
    },
    {
      id: 'frontera_audubon',
      name: 'Frontera Audubon Thicket & Historic Skaggs House',
      city: 'Weslaco, TX',
      county: 'Hidalgo',
      regionTier: 'midvalley',
      priorityLabel: '⭐ Mid-Valley Priority (Weslaco)',
      distanceNote: '8 mins from Donna & Mercedes schools',
      address: '1101 S. Texas Blvd, Weslaco, TX 78596',
      treesAndHabitat: '15-acre native Tamaulipan Thornscrub, Honey Mesquite, Hackberry, Orchard Butterfly Gardens & Wetlands',
      kidHighlight: 'Explore a secret 15-acre forest right inside town where rare warblers, hummingbirds, and Queen butterflies rest!',
      familyInfo: 'Shaded trails, historic 1927 Spanish Mediterranean landmark house, and quiet bird-feeding blinds.',
      url: 'https://www.fronteraaudubon.org/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/Green_jay_%28Cyanocorax_luxuosus%29_in_Mission%2C_Texas%2C_USA.png/500px-Green_jay_%28Cyanocorax_luxuosus%29_in_Mission%2C_Texas%2C_USA.png',
      imageCaption: '📷 Green Jay in Mid-Valley Tamaulipan Thornscrub Thicket',
      mapX: 218,
      mapY: 152
    },
    {
      id: 'valley_nature_center',
      name: 'Valley Nature Center (Gibson Park)',
      city: 'Weslaco, TX',
      county: 'Hidalgo',
      regionTier: 'midvalley',
      priorityLabel: '⭐ Mid-Valley Priority (Weslaco)',
      distanceNote: '8 mins from Donna & Mercedes schools',
      address: '301 S. Border Ave, Weslaco, TX 78596',
      treesAndHabitat: '6-acre native South Texas botanical sanctuary, Cactus Garden, Cedar Elm, Texas Ebony & Pollinator Plots',
      kidHighlight: 'The oldest nature center in the RGV! Meet live native reptiles inside, inspect butterfly host plants, and walk 1 mile of trails.',
      familyInfo: 'Located beside Gibson Park playground; features native plant nursery and weekend family science talks.',
      url: 'https://www.valleynaturecenter.org/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/ee/Gopherus_berlandieri_-_Turner_Brockman_-_585283971.jpeg/500px-Gopherus_berlandieri_-_Turner_Brockman_-_585283971.jpeg',
      imageCaption: '📷 Native Texas Tortoise & Thornscrub Habitat (Weslaco)',
      mapX: 222,
      mapY: 144
    },
    {
      id: 'llano_grande_arroyo_mercedes',
      name: 'Llano Grande Lake & Arroyo Colorado Riparian Corridor',
      city: 'Mercedes & Weslaco, TX',
      county: 'Hidalgo',
      regionTier: 'midvalley',
      priorityLabel: '⭐ Mid-Valley Priority (Mercedes)',
      distanceNote: 'Right in Mercedes & South Weslaco',
      address: 'Arroyo Colorado / Llano Grande Resaca Corridor, Mercedes, TX 78570',
      treesAndHabitat: 'Ancient Rio Grande distributary resaca banks, Black Willow, Mexican Sycamore, Retama & Riparian Brush',
      kidHighlight: 'See how water flows from the Mid-Valley all the way to the Laguna Madre while watching kingfishers, herons, and turtles!',
      familyInfo: 'Community birding lookouts, Mercedes butterfly garden stops, and Arroyo Colorado watershed learning.',
      url: 'https://www.theworldbirdingcenter.com/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Great_kiskadee_%2870240%29.jpg/500px-Great_kiskadee_%2870240%29.jpg',
      imageCaption: '📷 Great Kiskadee Along the Mid-Valley Resaca & Arroyo Corridor',
      mapX: 242,
      mapY: 158
    },
    {
      id: 'donna_tracts_lrgv_nwr',
      name: 'Donna Resaca Tracts & Lower Rio Grande Valley NWR Brush Corridors',
      city: 'Donna, TX',
      county: 'Hidalgo',
      regionTier: 'midvalley',
      priorityLabel: '⭐ Mid-Valley Priority (Donna)',
      distanceNote: 'Right in South Donna along the River Corridor',
      address: 'South Donna Wildlife Corridor Tracts (FM 493 South toward Rio Grande), Donna, TX 78537',
      treesAndHabitat: 'Restored Tamaulipan riverine thornforest, Tepeguaje, Huisache, Texas Persimmon & Mesquite savannah',
      kidHighlight: 'Discover the wildlife highway that connects isolated pockets of native brush for bobcats, roadrunners, and migrating hawks!',
      familyInfo: 'Great for dawn family birdwatching drives and seeing how native tree restoration reconnects the Rio Grande delta.',
      url: 'https://www.fws.gov/refuge/lower-rio-grande-valley',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/Road_through_Tamaulipan_thornscrub_2%2C_Webb_County%2C_Texas%2C_USA_%2810_June_2016%29.jpg/500px-Road_through_Tamaulipan_thornscrub_2%2C_Webb_County%2C_Texas%2C_USA_%2810_June_2016%29.jpg',
      imageCaption: '📷 Restored Tamaulipan Thornscrub Wildlife Corridor Trail',
      mapX: 204,
      mapY: 164
    },
    {
      id: 'santa_ana_nwr',
      name: 'Santa Ana National Wildlife Refuge',
      city: 'Alamo, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: '🏆 Mid-Valley Neighbor (Alamo — 10 mins from Donna)',
      distanceNote: '10 mins west of Donna ISD on US-281',
      address: '3325 Green Jay Rd, Alamo, TX 78516',
      treesAndHabitat: '2,088-acre subtropical riparian forest, Giant Cedar Elms draped in Spanish Moss, Montezuma Cypress & Sabal Palms',
      kidHighlight: 'Walk across the famous Canopy Rope Skywalk suspended high up in the tree crowns and climb the 40-foot Cattail Lakes tower!',
      familyInfo: 'Free outdoor trails, visitor center exhibits, nature tram, and home to nearly half of all North American butterfly species.',
      url: 'https://www.fws.gov/refuge/santa-ana',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Pintail_Lakes_Trail_Bench_-_Flickr_-_pinemikey_%28cropped%29.jpg/500px-Pintail_Lakes_Trail_Bench_-_Flickr_-_pinemikey_%28cropped%29.jpg',
      imageCaption: '📷 Pintail Lakes & Subtropical Forest at Santa Ana NWR (Alamo)',
      mapX: 192,
      mapY: 170
    },
    {
      id: 'quinta_mazatlan',
      name: 'Quinta Mazatlán World Birding Center & Urban Sanctuary',
      city: 'McAllen, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: 'Hidalgo County (McAllen)',
      distanceNote: '20 mins west via I-2',
      address: '600 Sunset Dr, McAllen, TX 78503',
      treesAndHabitat: '20+ acres of urban Tamaulipan thornforest, massive Live Oaks, Ebony groves, Soil Ecology & Native Plant Trails',
      kidHighlight: 'Follow the bronze wildlife sculpture trail, search for Buff-bellied Hummingbirds, and check out the youth nature discovery stations!',
      familyInfo: 'Historic 1930s adobe mansion surrounded by shaded forest paths, forest tots programs, and Saturday family nature walks.',
      url: 'https://www.quintamazatlan.com/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/df/Plain_Chachalaca_Roadside.png/500px-Plain_Chachalaca_Roadside.png',
      imageCaption: '📷 Plain Chachalaca — Signature Bird of Quinta Mazatlán & RGV Thornforests',
      mapX: 166,
      mapY: 154
    },
    {
      id: 'edinburg_scenic_wetlands',
      name: 'Edinburg Scenic Wetlands & World Birding Center',
      city: 'Edinburg, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: 'Hidalgo County (Edinburg)',
      distanceNote: '22 mins northwest of Donna/Weslaco',
      address: '710 S. Raul Longoria Rd, Edinburg, TX 78542',
      treesAndHabitat: '40-acre constructed wetland oasis, Butterfly & Dragonfly Gardens, Native Pond Edge Treescapes',
      kidHighlight: 'Spot dozens of colorful dragonflies, pond turtles, and ducks from the 2-story observation pavilion and waterfront piers!',
      familyInfo: 'Interactive indoor science exhibits, kid fishing and pond-dipping events, and paved stroller trails.',
      url: 'https://www.edinburgwbc.org/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/25/Whistling_duck_flight02_-_natures_pics-edit1.jpg/500px-Whistling_duck_flight02_-_natures_pics-edit1.jpg',
      imageCaption: '📷 Black-Bellied Whistling Ducks Over RGV Wetland Ponds',
      mapX: 176,
      mapY: 132
    },
    {
      id: 'bentsen_rgv_sp',
      name: 'Bentsen-Rio Grande Valley State Park (WBC Headquarters)',
      city: 'Mission, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: 'Hidalgo County (Mission)',
      distanceNote: '30 mins west via I-2',
      address: '2800 S. Bentsen Palm Dr, Mission, TX 78572',
      treesAndHabitat: '797 acres of dense subtropical resaca woodlands, Texas Ebony, Anacua, Retama & Hackberry',
      kidHighlight: 'Car-free trails where you can ride bikes or hop the open-air tram to see Green Jays, Kiskadees, and javelinas up close!',
      familyInfo: 'Two-story Hawk Observation Tower, feeding stations with bird blinds, and bike rentals.',
      url: 'https://tpwd.texas.gov/state-parks/bentsen-rio-grande-valley',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Altamira_Oriole_Bentsen_SP.jpg/500px-Altamira_Oriole_Bentsen_SP.jpg',
      imageCaption: '📷 Vibrant Altamira Oriole Photographed at Bentsen-RGV State Park',
      mapX: 138,
      mapY: 162
    },
    {
      id: 'national_butterfly_center',
      name: 'National Butterfly Center',
      city: 'Mission, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: 'Hidalgo County (Mission)',
      distanceNote: '28 mins west via I-2',
      address: '3333 Butterfly Park Dr, Mission, TX 78572',
      treesAndHabitat: '100-acre native botanical garden & wild butterfly sanctuary with 240+ recorded butterfly species',
      kidHighlight: 'Walk among thousands of free-flying wild butterflies—including giant Blue Morphos, Malachites, and Monarchs—and see caterpillars feeding on host plants!',
      familyInfo: 'Living entomology laboratory with labeled native host/nectar plant gardens and shaded palapas.',
      url: 'https://www.nationalbutterflycenter.org/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/c4/Malachite_%28Siproeta_stelenes%29_dorsal_%281%29.jpg/500px-Malachite_%28Siproeta_stelenes%29_dorsal_%281%29.jpg',
      imageCaption: '📷 Tropical Malachite Butterfly (Siproeta stelenes) in the RGV',
      mapX: 146,
      mapY: 168
    },
    {
      id: 'old_hidalgo_pumphouse',
      name: 'Old Hidalgo Pumphouse Museum & World Birding Center',
      city: 'Hidalgo, TX',
      county: 'Hidalgo',
      regionTier: 'hidalgo',
      priorityLabel: 'Hidalgo County (Hidalgo)',
      distanceNote: '22 mins southwest of Donna',
      address: '902 S. 2nd St, Hidalgo, TX 78557',
      treesAndHabitat: 'Rio Grande riverfront woods, Hummingbird Gardens & Historic 1909 Steam Irrigation Canal Headworks',
      kidHighlight: 'See the giant historic steam engines that pumped river water to transform the RGV into the Magic Valley, then hike the butterfly trails!',
      familyInfo: 'Connects the history of RGV water cycles and agriculture directly with native bird habitats.',
      url: 'https://www.theworldbirdingcenter.com/Hidalgo.html',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/Cordia_boisseri_whole.jpg/500px-Cordia_boisseri_whole.jpg',
      imageCaption: '📷 Native Texas Wild Olive (Anacahuita) & Hummingbird Gardens',
      mapX: 162,
      mapY: 172
    },
    {
      id: 'la_sal_del_rey',
      name: 'La Sal del Rey (Hypersaline Salt Lake Tract)',
      city: 'Linn / Edinburg (Hidalgo–Willacy Line)',
      county: 'Hidalgo / Willacy',
      regionTier: 'willacy',
      priorityLabel: 'Hidalgo / Willacy Border',
      distanceNote: '35 mins north via US-281 & TX-186',
      address: 'TX-186 East of US-281, Edinburg / Raymondville, TX',
      treesAndHabitat: '530-acre natural hypersaline lake (far saltier than the ocean!) ringed by undisturbed Mesquite & Oak brush',
      kidHighlight: 'Touch real white salt crystals forming along the shoreline of an ancient geological salt lake where water evaporates faster than rain falls!',
      familyInfo: 'Bring water, hats, and closed shoes—an unforgettable Earth Science & Water Cycle field trip.',
      url: 'https://www.fws.gov/refuge/lower-rio-grande-valley',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/Lac_de_l%27Entonnoir_-_img_49473.jpg/500px-Lac_de_l%27Entonnoir_-_img_49473.jpg',
      imageCaption: '📷 Hypersaline Salt-Crusted Shoreline & Brushland Basin',
      mapX: 205,
      mapY: 86
    },
    {
      id: 'harlingen_arroyo_colorado',
      name: 'Hugh Ramsey Nature Park & Harlingen Arroyo Colorado WBC',
      city: 'Harlingen, TX',
      county: 'Cameron',
      regionTier: 'cameron',
      priorityLabel: 'Cameron County (Harlingen — 18 mins East of Mercedes)',
      distanceNote: '18 mins east of Mercedes on I-2',
      address: '1000 S. Loop 499, Harlingen, TX 78550',
      treesAndHabitat: '55+ acres along the Arroyo Colorado banks, Native Wildscape Gardens, Cordia, Anacua & Ebony groves',
      kidHighlight: 'Created and maintained with help from RGV Texas Master Naturalists! Cross the Arroyo suspension bridge and visit the butterfly gardens.',
      familyInfo: 'Free admission daily dawn-to-dusk, covered picnic pavilions, and labeled native plant gardens.',
      url: 'https://harlingentx.gov/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/de/Ehretia_anacua_flowers.jpg/500px-Ehretia_anacua_flowers.jpg',
      imageCaption: '📷 Blooming Native Anacua (Sandpaper Tree) in the Arroyo Gardens',
      mapX: 274,
      mapY: 156
    },
    {
      id: 'resaca_de_la_palma',
      name: 'Resaca de la Palma State Park (World Birding Center)',
      city: 'Brownsville, TX',
      county: 'Cameron',
      regionTier: 'cameron',
      priorityLabel: 'Cameron County (Brownsville)',
      distanceNote: '40 mins southeast of Mercedes',
      address: '1000 New Carmen Ave, Brownsville, TX 78521',
      treesAndHabitat: '1,200 acres—the largest tract of native Tamaulipan thornscrub in the World Birding Center network + ancient Resaca oxbows',
      kidHighlight: 'Look out over the giant curved resaca loops from wooden boardwalk decks and listen for booming Chachalaca choruses in the treetops!',
      familyInfo: '8 miles of walking/biking trails, tram tours, butterfly garden, and visitor center.',
      url: 'https://tpwd.texas.gov/state-parks/resaca-de-la-palma',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3c/Resaca_de_la_Palma_State_Park.jpg/500px-Resaca_de_la_Palma_State_Park.jpg',
      imageCaption: '📷 Wooden Overlook Deck Across the Resaca at Resaca de la Palma SP',
      mapX: 302,
      mapY: 186
    },
    {
      id: 'sabal_palm_sanctuary',
      name: 'Sabal Palm Sanctuary (Gorgas Science Foundation)',
      city: 'Brownsville, TX',
      county: 'Cameron',
      regionTier: 'cameron',
      priorityLabel: 'Cameron County (Brownsville)',
      distanceNote: '48 mins southeast of Mercedes',
      address: '8435 Sabal Palm Grove Rd, Brownsville, TX 78521',
      treesAndHabitat: '557-acre preserve protecting one of the last old-growth native Texas Sabal Palm (Sabal mexicana) forests on Earth',
      kidHighlight: 'Step inside a prehistoric-looking jungle of towering native palm trees where Green Jays, Orioles, and Coral Beans thrive!',
      familyInfo: 'Historic 1892 Rabb Plantation house, resaca underwater viewing blind, and shaded palm jungle trails.',
      url: 'https://sabalpalmsanctuary.org/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/67/Sabal_mexicana_-_Turner_Brockman_-_679429810.jpeg/500px-Sabal_mexicana_-_Turner_Brockman_-_679429810.jpeg',
      imageCaption: '📷 Native Old-Growth Texas Sabal Palms (Sabal mexicana) in Brownsville',
      mapX: 318,
      mapY: 196
    },
    {
      id: 'laguna_atascosa_nwr',
      name: 'Laguna Atascosa National Wildlife Refuge (Ocelot Stronghold)',
      city: 'Los Fresnos / Rio Hondo, TX',
      county: 'Cameron / Willacy',
      regionTier: 'cameron',
      priorityLabel: 'Cameron & Willacy Coast',
      distanceNote: '40 mins northeast of Mercedes',
      address: '22688 Buena Vista Blvd, Los Fresnos, TX 78566',
      treesAndHabitat: '97,000+ acres of coastal prairie, loma clay dunes, thorny brush, and Laguna Madre estuaries',
      kidHighlight: 'Learn how biologists protect Texas’s rarest wild cat—the endangered Ocelot—and see Aplomado Falcons and coastal shorebirds!',
      familyInfo: 'Visitor center, Kiskadee Trail, biking routes, and wildlife viewing overlooks.',
      url: 'https://www.fws.gov/refuge/laguna-atascosa',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/016_Ocelot_in_Encontro_das_%C3%81guas_State_Park_Photo_by_Giles_Laurent.jpg/500px-016_Ocelot_in_Encontro_das_%C3%81guas_State_Park_Photo_by_Giles_Laurent.jpg',
      imageCaption: '📷 Endangered Wild Ocelot (Leopardus pardalis) & Coastal Brush Habitat',
      mapX: 312,
      mapY: 136
    },
    {
      id: 'spi_birding_nature_center',
      name: 'South Padre Island Birding, Nature Center & Alligator Sanctuary',
      city: 'South Padre Island, TX',
      county: 'Cameron',
      regionTier: 'cameron',
      priorityLabel: 'Cameron County (Gulf Coast)',
      distanceNote: '60 mins east to the Gulf & Laguna Madre',
      address: '6801 Padre Blvd, South Padre Island, TX 78597',
      treesAndHabitat: '50+ acres of coastal salt marsh, Black & White Mangroves, Laguna Madre flats & barrier island dunes',
      kidHighlight: 'Climb the 5-story observation tower overlooking the bay, walk a half-mile of boardwalks over the marsh, and see rescued American alligators!',
      familyInfo: 'Teaches how inland Rio Grande Valley watersheds meet the hyper-saline Laguna Madre and Gulf of Mexico.',
      url: 'https://www.spibirding.com/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/ba/Roseate_Spoonbill_-_Myakka_River_State_Park.jpg/500px-Roseate_Spoonbill_-_Myakka_River_State_Park.jpg',
      imageCaption: '📷 Roseate Spoonbill Wading in the Laguna Madre Coastal Marsh',
      mapX: 348,
      mapY: 158
    },
    {
      id: 'port_mansfield_willacy',
      name: 'East Foundation El Sauz & Port Mansfield Laguna Madre Nature Park',
      city: 'Raymondville / Port Mansfield, TX',
      county: 'Willacy',
      regionTier: 'willacy',
      priorityLabel: 'Willacy County (Ranchland & Coast)',
      distanceNote: '40 mins northeast of Weslaco/Mercedes',
      address: 'Port Mansfield / East Willacy Coastal Corridor, TX 78598',
      treesAndHabitat: 'Live Oak Sand Sheet mottes, coastal marshes, tidal flats, and working ranchland conservation habitats',
      kidHighlight: 'See how giant wind-sculpted Live Oak trees survive in sandy coastal soils and watch roseate spoonbills feeding in the flats!',
      familyInfo: 'Public boardwalks at Port Mansfield and East Foundation educational programs across RGV schools.',
      url: 'https://www.eastfoundation.net/',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/FL_Volusia_Oak03.jpg/500px-FL_Volusia_Oak03.jpg',
      imageCaption: '📷 Wind-Sculpted Southern Live Oak Motte on the Coastal Sand Sheet',
      mapX: 294,
      mapY: 96
    },
    {
      id: 'roma_bluffs_falcon_sp',
      name: 'Roma Bluffs World Birding Center & Falcon State Park',
      city: 'Roma / Falcon Heights, TX',
      county: 'Starr',
      regionTier: 'starr',
      priorityLabel: 'Starr County (Upper Valley River Bluffs)',
      distanceNote: '70 mins west along US-83',
      address: '610 N. Portscheller St, Roma, TX 78584',
      treesAndHabitat: 'Sandstone river bluffs above the Rio Grande, Chihuahuan Desert scrub transition, Guayacán, Cenizo & Acacia',
      kidHighlight: 'Look straight across the Rio Grande canyon from high sandstone cliffs to spot Red-billed Pigeons, Muscovy Ducks, and desert lizards!',
      familyInfo: 'Western anchor of the 9-site World Birding Center network; pair with Falcon Lake Dam to see where our valley water is stored.',
      url: 'https://www.theworldbirdingcenter.com/Roma.html',
      imageUrl: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f9/Falcon_State_Park%2C_Roma%2C_TX.jpg/500px-Falcon_State_Park%2C_Roma%2C_TX.jpg',
      imageCaption: '📷 Falcon State Park & Starr County Rio Grande Sandstone Bluffs',
      mapX: 66,
      mapY: 124
    }
  ];

  /* ==========================================================================
     STATE & LOCALSTORAGE FIELD PASSPORT (ZERO-PII)
     ========================================================================== */

  var currentFilter = 'all';
  var searchQuery = '';
  var selectedSiteId = 'estero_llano_grande';
  var visitedSites = loadVisitedSites();

  function loadVisitedSites() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      var parsed = JSON.parse(raw);
      return typeof parsed === 'object' && parsed !== null ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function saveVisitedSites() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(visitedSites));
    } catch (e) {
      // Ignore storage quota errors
    }
  }

  function toggleSiteVisited(siteId) {
    if (visitedSites[siteId]) {
      delete visitedSites[siteId];
    } else {
      visitedSites[siteId] = true;
    }
    saveVisitedSites();
    renderPassportMeter();
    renderLocationCards();
  }

  function renderPassportMeter() {
    var countBadge = document.getElementById('passportCountBadge');
    var barFill = document.getElementById('passportBarFill');
    var total = RGV_LOCATIONS.length;
    var visitedCount = Object.keys(visitedSites).length;

    if (countBadge) {
      countBadge.textContent = visitedCount + ' / ' + total + ' Visited';
    }
    if (barFill) {
      var pct = total > 0 ? Math.min(100, Math.round((visitedCount / total) * 100)) : 0;
      barFill.style.width = pct + '%';
    }
  }

  /* ==========================================================================
     LEFT RAIL: MAP PINS & SELECTED SITE DOSSIER
     ========================================================================== */

  function renderMapPins() {
    var pinsContainer = document.getElementById('rgvMapPinsLayer');
    if (!pinsContainer) return;

    pinsContainer.innerHTML = '';

    RGV_LOCATIONS.forEach(function (loc) {
      var g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('class', 'map-pin-group');
      g.setAttribute('data-site-id', loc.id);
      g.setAttribute('tabindex', '0');
      g.setAttribute('role', 'button');
      g.setAttribute('aria-label', loc.name + ' in ' + loc.city);

      var circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      circle.setAttribute('cx', String(loc.mapX));
      circle.setAttribute('cy', String(loc.mapY));
      var isMid = loc.regionTier === 'midvalley';
      var isSelected = loc.id === selectedSiteId;
      circle.setAttribute('r', isSelected ? '8.5' : isMid ? '7' : '5.5');

      var cls = 'map-pin-circle ' + (isMid ? 'priority-midvalley' : 'regional-site');
      if (isSelected) cls += ' active-pin';
      circle.setAttribute('class', cls);

      var title = document.createElementNS('http://www.w3.org/2000/svg', 'title');
      title.textContent = loc.name + ' (' + loc.city + ')';

      g.appendChild(title);
      g.appendChild(circle);

      g.addEventListener('click', function () {
        selectLocation(loc.id, true);
      });

      g.addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          selectLocation(loc.id, true);
        }
      });

      pinsContainer.appendChild(g);
    });
  }

  function renderSelectedDossier() {
    var site = null;
    for (var i = 0; i < RGV_LOCATIONS.length; i++) {
      if (RGV_LOCATIONS[i].id === selectedSiteId) {
        site = RGV_LOCATIONS[i];
        break;
      }
    }
    if (!site) site = RGV_LOCATIONS[0];

    var photoEl = document.getElementById('dossierHeroPhoto');
    var captionEl = document.getElementById('dossierPhotoCaption');
    var cityEl = document.getElementById('dossierCityTag');
    var distEl = document.getElementById('dossierDistanceTag');
    var titleEl = document.getElementById('dossierSiteTitle');
    var highlightEl = document.getElementById('dossierKidHighlight');
    var treesEl = document.getElementById('dossierTreesHabitat');
    var addrEl = document.getElementById('dossierAddress');
    var familyEl = document.getElementById('dossierFamilyInfo');
    var linkEl = document.getElementById('dossierExternalLink');

    if (photoEl) {
      photoEl.src = site.imageUrl || FALLBACK_PHOTO;
      photoEl.alt = site.name;
    }
    if (captionEl) captionEl.textContent = site.imageCaption || site.name;
    if (cityEl) cityEl.textContent = site.city + ' • ' + site.county + ' County';
    if (distEl) distEl.textContent = site.distanceNote;
    if (titleEl) titleEl.textContent = site.name;
    if (highlightEl) highlightEl.textContent = site.kidHighlight;
    if (treesEl) treesEl.textContent = site.treesAndHabitat;
    if (addrEl) addrEl.textContent = site.address;
    if (familyEl) familyEl.textContent = site.familyInfo;
    if (linkEl) linkEl.setAttribute('href', site.url);
  }

  function selectLocation(siteId, scrollCardIntoView) {
    selectedSiteId = siteId;
    renderMapPins();
    renderSelectedDossier();

    var cards = document.querySelectorAll('.location-card');
    for (var i = 0; i < cards.length; i++) {
      var card = cards[i];
      if (card.getAttribute('data-site-id') === siteId) {
        card.classList.add('selected-card');
        if (scrollCardIntoView && card.scrollIntoView) {
          card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
      } else {
        card.classList.remove('selected-card');
      }
    }
  }

  /* ==========================================================================
     RIGHT WORKBENCH: LOCATION CARDS & SEARCH FILTERING
     ========================================================================== */

  function matchesFilterAndSearch(loc) {
    if (currentFilter !== 'all') {
      if (currentFilter === 'midvalley' && loc.regionTier !== 'midvalley') return false;
      if (currentFilter === 'hidalgo' && loc.regionTier !== 'midvalley' && loc.regionTier !== 'hidalgo') return false;
      if (currentFilter === 'cameron' && loc.regionTier !== 'cameron') return false;
      if (currentFilter === 'willacy' && loc.regionTier !== 'willacy') return false;
      if (currentFilter === 'starr' && loc.regionTier !== 'starr') return false;
    }

    if (searchQuery) {
      var hay = (
        loc.name + ' ' +
        loc.city + ' ' +
        loc.county + ' ' +
        loc.treesAndHabitat + ' ' +
        loc.kidHighlight + ' ' +
        loc.familyInfo
      ).toLowerCase();
      if (hay.indexOf(searchQuery) === -1) return false;
    }

    return true;
  }

  function renderLocationCards() {
    var grid = document.getElementById('locationsGridContainer');
    var countLabel = document.getElementById('locationsShowingCount');
    if (!grid) return;

    var filtered = RGV_LOCATIONS.filter(matchesFilterAndSearch);
    if (countLabel) {
      countLabel.textContent = 'Showing ' + filtered.length + ' of ' + RGV_LOCATIONS.length + ' RGV Nature Destinations';
    }

    grid.innerHTML = '';

    if (filtered.length === 0) {
      var emptyDiv = document.createElement('div');
      emptyDiv.style.padding = '18px';
      emptyDiv.style.color = '#475569';
      emptyDiv.style.fontWeight = '600';
      emptyDiv.textContent = 'No parks or nature centers matched that search. Try clearing the search box or clicking "All 4 Counties (19)".';
      grid.appendChild(emptyDiv);
      return;
    }

    filtered.forEach(function (loc) {
      var isMid = loc.regionTier === 'midvalley';
      var isVisited = Boolean(visitedSites[loc.id]);
      var isSelected = loc.id === selectedSiteId;

      var card = document.createElement('article');
      card.className = 'location-card' +
        (isMid ? ' midvalley-highlight' : '') +
        (isSelected ? ' selected-card' : '');
      card.setAttribute('data-site-id', loc.id);

      var topBodyWrap = document.createElement('div');

      var photoWrap = document.createElement('div');
      photoWrap.className = 'loc-menu-photo-wrap';

      var img = document.createElement('img');
      img.className = 'loc-menu-photo';
      img.src = loc.imageUrl || FALLBACK_PHOTO;
      img.alt = loc.name;
      img.loading = 'lazy';
      img.addEventListener('error', function () {
        if (this.src.indexOf(FALLBACK_PHOTO) === -1) {
          this.src = FALLBACK_PHOTO;
        }
      });

      var dishTag = document.createElement('span');
      dishTag.className = 'loc-photo-dish-tag';
      dishTag.textContent = loc.imageCaption || loc.city;

      photoWrap.appendChild(img);
      photoWrap.appendChild(dishTag);

      var topRow = document.createElement('div');
      topRow.className = 'loc-card-top';

      var badge = document.createElement('span');
      badge.className = 'loc-priority-badge ' + (isMid ? 'tier-midvalley' : 'tier-county');
      badge.textContent = loc.priorityLabel;

      var countySpan = document.createElement('span');
      countySpan.className = 'loc-county-label';
      countySpan.textContent = loc.county + ' Co.';

      topRow.appendChild(badge);
      topRow.appendChild(countySpan);

      var h3 = document.createElement('h3');
      h3.textContent = loc.name;

      var distDiv = document.createElement('div');
      distDiv.className = 'loc-city-distance';
      distDiv.textContent = '📍 ' + loc.city + ' • ' + loc.distanceNote;

      var pHighlight = document.createElement('p');
      pHighlight.textContent = loc.kidHighlight;

      var treesDiv = document.createElement('div');
      treesDiv.className = 'loc-trees-callout';
      var strongTree = document.createElement('strong');
      strongTree.textContent = '🌳 Treescapes & Habitat: ';
      treesDiv.appendChild(strongTree);
      treesDiv.appendChild(document.createTextNode(loc.treesAndHabitat));

      topBodyWrap.appendChild(photoWrap);
      topBodyWrap.appendChild(topRow);
      topBodyWrap.appendChild(h3);
      topBodyWrap.appendChild(distDiv);
      topBodyWrap.appendChild(pHighlight);
      topBodyWrap.appendChild(treesDiv);

      var footer = document.createElement('div');
      footer.className = 'loc-card-footer';

      var checkBtn = document.createElement('button');
      checkBtn.type = 'button';
      checkBtn.className = 'loc-visit-check-btn' + (isVisited ? ' visited' : '');
      checkBtn.textContent = isVisited ? '✅ Family Visited!' : '⬜ Stamp Field Passport';
      checkBtn.addEventListener('click', function (ev) {
        ev.stopPropagation();
        toggleSiteVisited(loc.id);
      });

      var extLink = document.createElement('a');
      extLink.className = 'loc-external-link';
      extLink.href = loc.url;
      extLink.target = '_blank';
      extLink.rel = 'noopener noreferrer';
      extLink.textContent = 'Visit Website ↗';
      extLink.addEventListener('click', function (ev) {
        ev.stopPropagation();
      });

      footer.appendChild(checkBtn);
      footer.appendChild(extLink);

      card.appendChild(topBodyWrap);
      card.appendChild(footer);

      card.addEventListener('click', function () {
        selectLocation(loc.id, false);
      });

      grid.appendChild(card);
    });
  }

  function filterLongFormLinks() {
    var items = document.querySelectorAll('.longform-link-item, .nursery-card, .foundation-partner-tile');
    for (var i = 0; i < items.length; i++) {
      var item = items[i];
      if (!searchQuery) {
        item.style.display = '';
      } else {
        var text = (item.textContent || '').toLowerCase();
        item.style.display = text.indexOf(searchQuery) !== -1 ? '' : 'none';
      }
    }
  }

  function attachStaticImageFallbacks() {
    var imgs = document.querySelectorAll('.tile-menu-thumb, .lf-dish-thumb, #dossierHeroPhoto');
    for (var i = 0; i < imgs.length; i++) {
      imgs[i].addEventListener('error', function () {
        if (this.src.indexOf(FALLBACK_PHOTO) === -1) {
          this.src = FALLBACK_PHOTO;
        }
      });
    }
  }

  /* ==========================================================================
     EVENT WIRING & INITIALIZATION
     ========================================================================== */

  function bindEvents() {
    var filterBtns = document.querySelectorAll('.filter-pill-btn');
    for (var i = 0; i < filterBtns.length; i++) {
      filterBtns[i].addEventListener('click', function () {
        var targetFilter = this.getAttribute('data-filter') || 'all';
        currentFilter = targetFilter;
        for (var j = 0; j < filterBtns.length; j++) {
          filterBtns[j].classList.remove('active');
        }
        this.classList.add('active');
        renderLocationCards();
      });
    }

    var countyShapes = document.querySelectorAll('.county-shape');
    for (var k = 0; k < countyShapes.length; k++) {
      countyShapes[k].addEventListener('click', function () {
        var countyFilter = this.getAttribute('data-county-filter');
        if (!countyFilter) return;
        currentFilter = countyFilter;
        for (var m = 0; m < filterBtns.length; m++) {
          var b = filterBtns[m];
          if (b.getAttribute('data-filter') === countyFilter) {
            b.classList.add('active');
          } else {
            b.classList.remove('active');
          }
        }
        renderLocationCards();
      });
    }

    var searchInput = document.getElementById('explorerSearchInput');
    if (searchInput) {
      searchInput.addEventListener('input', function () {
        searchQuery = (this.value || '').trim().toLowerCase();
        renderLocationCards();
        filterLongFormLinks();
      });
    }

    var clearSearchBtn = document.getElementById('clearExplorerSearchBtn');
    if (clearSearchBtn) {
      clearSearchBtn.addEventListener('click', function () {
        if (searchInput) searchInput.value = '';
        searchQuery = '';
        currentFilter = 'all';
        for (var n = 0; n < filterBtns.length; n++) {
          filterBtns[n].classList.toggle('active', filterBtns[n].getAttribute('data-filter') === 'all');
        }
        renderLocationCards();
        filterLongFormLinks();
      });
    }

    var printBtn = document.getElementById('printFamilyGuideBtn');
    if (printBtn) {
      printBtn.addEventListener('click', function () {
        window.print();
      });
    }

    var jumpReforestationBtn = document.getElementById('jumpToReforestationBtn');
    if (jumpReforestationBtn) {
      jumpReforestationBtn.addEventListener('click', function () {
        var sec = document.getElementById('reforestationNurseriesSection');
        if (sec && sec.scrollIntoView) {
          sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    }

    var jumpChachalacaBtn = document.getElementById('jumpToChachalacaBtn');
    if (jumpChachalacaBtn) {
      jumpChachalacaBtn.addEventListener('click', function () {
        var sec = document.getElementById('chachalacaMagazineSection');
        if (sec && sec.scrollIntoView) {
          sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    }

    var jumpLongFormBtn = document.getElementById('jumpToLongFormScienceBtn');
    if (jumpLongFormBtn) {
      jumpLongFormBtn.addEventListener('click', function () {
        var sec = document.getElementById('compendiumOneSection');
        if (sec && sec.scrollIntoView) {
          sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    }
  }

  function init() {
    renderPassportMeter();
    renderMapPins();
    renderSelectedDossier();
    renderLocationCards();
    attachStaticImageFallbacks();
    bindEvents();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
