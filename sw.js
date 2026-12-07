/**
 * Progressive Web App Service Worker (sw.js) - Version 3.0.0 (Network-First)
 * Texas Trees Foundation (TTFS) × UTRGV Project Cool Schools
 *
 * Purges legacy v2.0.0 caches that caused stale HTML/JS mismatches and uses
 * Network-First with safe offline fallback.
 */

'use strict';

const CACHE_VERSION = 'ttfs-cool-schools-v3.7.0-20261207';
const RUNTIME_CACHE = `ttfs-runtime-${CACHE_VERSION}`;

const PRECACHED_ASSETS = [
  'index.html',
  'dashboard_map.html',
  'campuses.html',
  'canopy.html',
  'albedo.html',
  'itree_ledger.html',
  'biodiversity.html',
  'rivas_tree_roster.html',
  'cool_schools_clean.html',
  'living_tree_twin.html',
  'living_tree_twin.css',
  'living_tree_twin.js',
  'rgv_nature_resources.html',
  'rgv_nature_resources.css',
  'rgv_nature_resources.js',
  'site_feedback.css',
  'site_feedback.js',
  'donna_mercedes_canopy_age_gis.html',
  'donna_mercedes_canopy_age_gis.css',
  'donna_mercedes_canopy_age_gis.js',
  'lunar_heights_arborist_pilot.html',
  'lunar_heights_arborist_pilot.css',
  'lunar_heights_arborist_pilot.js',
  'arcgis_bootcamp_donna_mercedes.html',
  'arcgis_bootcamp_donna_mercedes.css',
  'arcgis_bootcamp_donna_mercedes.js',
  'subprojects/lunar_heights_visual_arborist/data/lunar_heights_arborist_data.js',
  'subprojects/donna_mercedes_canopy_age_gis/data/donna_mercedes_canopy_age_data.js',
  'subprojects/donna_mercedes_canopy_age_gis/data/donna_mercedes_context_layers.js',
  'subprojects/donna_mercedes_canopy_age_gis/briefing/Donna_Mercedes_Cool_Lot_Ordinance_Brief.html',
  'subprojects/donna_mercedes_canopy_age_gis/briefing/donna_mercedes_cool_lot_ordinance_brief.js',
  'style.css',
  'config.js',
  'main.js',
  'data/donna_greenspace_10_to_17_data.js',
  'data/donna_greenspace_10_to_17.geojson',
  'data/living_tree_twins_data.js',
  'print_media/donna_10_to_17_greenspace_atlas.html',
  'print_media/donna_10_to_17_greenspace_atlas.js',
  'print_media/Campus_iPad_Phone_Nature_Photo_Kit.html',
  'print_media/campus_photo_kit.js',
  'campus_photo_kit_sourcing.html',
  'campus_photo_kit_sourcing.css',
  'campus_photo_kit_sourcing.js',
  'rgv_inat_bioblitz_schools.html',
  'rgv_inat_bioblitz_schools.css',
  'rgv_inat_bioblitz_schools.js',
  'subprojects/rgv_inat_bioblitz_schools/data/rgv_inat_bioblitz_bundle.js'
];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    Promise.all([
      caches.open(RUNTIME_CACHE).then((cache) =>
        cache.addAll(PRECACHED_ASSETS).catch(() => {})
      ),
      caches.keys().then((keys) =>
        Promise.all(
          keys.map((key) => {
            if (key !== RUNTIME_CACHE) {
              return caches.delete(key);
            }
          })
        )
      )
    ])
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.map((key) => {
          if (key !== RUNTIME_CACHE) {
            return caches.delete(key);
          }
        })
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  // Only handle same-origin requests; let external CDNs and map tiles load natively
  if (url.origin !== self.location.origin) return;

  event.respondWith(
    fetch(request)
      .then((networkResponse) => {
        if (networkResponse && networkResponse.status === 200 && networkResponse.type === 'basic') {
          const responseToCache = networkResponse.clone();
          caches.open(RUNTIME_CACHE).then((cache) => {
            cache.put(request, responseToCache);
          }).catch(() => {});
        }
        return networkResponse;
      })
      .catch(() => {
        return caches.match(request, { ignoreSearch: true });
      })
  );
});
