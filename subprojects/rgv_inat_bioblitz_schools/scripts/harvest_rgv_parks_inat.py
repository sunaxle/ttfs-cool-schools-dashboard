#!/usr/bin/env python3
"""
RGV Nature Centers, Parks & Exemplar Campuses — iNaturalist Biodiversity Harvester
TTFS × UTRGV Project Cool Schools (`subprojects/rgv_inat_bioblitz_schools`)

STRICT PRIVACY & COMPLIANCE (GLOBAL RULE 1 — ZERO-PII):
- NEVER stores, logs, or writes `user.login`, `user.name`, photo `attribution` names,
  or individual observer usernames/emails anywhere in memory outputs or disk artifacts.
- Observer engagement is represented strictly as an anonymous campus/park-level integer
  (`unique_observer_count`) obtained from `/v1/observations/observers?per_page=1` (`total_results`),
  with response records discarded immediately in memory.
- Species photos use strictly clean Wikimedia Commons CC/PD URLs or iNaturalist CC-licensed
  image URLs (`medium_url` / `square_url`) stripped of all user/attribution metadata.
- Paces all `api.inaturalist.org/v1` requests with `time.sleep(1.4)` and exponential
  backoff (`time.sleep(8 * (2 ** attempt))`) on HTTP 429 / transient 5xx responses.
"""

import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

# Mid-Valley Cool Schools Centroid (Donna ISD / Mercedes ISD corridor)
MID_VALLEY_CENTROID_LAT = 26.1650
MID_VALLEY_CENTROID_LNG = -97.9850

INAT_API_BASE = "https://api.inaturalist.org/v1"
WIKI_SUMMARY_BASE = "https://en.wikipedia.org/api/rest_v1/page/summary"

# Compliant User-Agent (no personal email; institutional project domain only)
REQUEST_HEADERS = {
    "User-Agent": "TTFS-UTRGV-CoolSchools-Biodiversity-Atlas/1.0 (+https://dashboard.texastrees.org)",
    "Accept": "application/json",
}

INAT_PACE_SECONDS = 1.4
INAT_429_BASE_SLEEP = 8.0
MAX_RETRIES = 4

CC_LICENSE_CODES = {
    "cc0",
    "pd",
    "cc-by",
    "cc-by-sa",
    "cc-by-nc",
    "cc-by-nc-sa",
    "cc-by-nd",
    "cc-by-nc-nd",
}

ICONIC_TAXA_ORDER = [
    "Aves",
    "Insecta",
    "Plantae",
    "Reptilia",
    "Mammalia",
    "Arachnida",
    "Amphibia",
    "Fungi",
    "Actinopterygii",
    "Mollusca",
    "Protozoa",
    "Chromista",
    "Animalia",
]

# 31 Major Rio Grande Valley Nature Centers, World Birding Centers, State Parks,
# National Wildlife Refuges, Municipal Nature Parks, and UTRGV Exemplar Campuses
# spanning all 4 RGV counties (Hidalgo, Cameron, Willacy, Starr).
RGV_SITES: List[Dict[str, Any]] = [
    {
        "id": "estero-llano-grande-sp",
        "name": "Estero Llano Grande State Park",
        "city": "Weslaco",
        "county": "Hidalgo",
        "category": "State Park & World Birding Center",
        "place_id": 75980,
        "lat": 26.1246,
        "lng": -97.9536,
        "radius_km": 1.2,
        "ecological_zone": "Mid-Valley Freshwater Wetlands, Resacas & Thornforest",
    },
    {
        "id": "santa-ana-nwr",
        "name": "Santa Ana National Wildlife Refuge",
        "city": "Alamo",
        "county": "Hidalgo",
        "category": "National Wildlife Refuge",
        "place_id": 92509,
        "lat": 26.0694,
        "lng": -98.1462,
        "radius_km": 2.5,
        "ecological_zone": "Rio Grande Floodplain Forest & Subtropical Riparian Resacas",
    },
    {
        "id": "bentsen-rgv-sp",
        "name": "Bentsen-Rio Grande Valley State Park",
        "city": "Mission",
        "county": "Hidalgo",
        "category": "State Park & World Birding Center HQ",
        "place_id": 75981,
        "lat": 26.1732,
        "lng": -98.3856,
        "radius_km": 1.6,
        "ecological_zone": "Subtropical Riparian Woodland, Resaca Oxbow & Tamaulipan Brushland",
    },
    {
        "id": "quinta-mazatlan-wbc",
        "name": "Quinta Mazatlan World Birding Center",
        "city": "McAllen",
        "county": "Hidalgo",
        "category": "World Birding Center & Urban Sanctuary",
        "place_id": None,  # 0.5 km radius unites all 5 Quinta Mazatlan iNat sub-tracts (127949..142942)
        "sub_place_ids": [127949, 117733, 127950, 127951, 142942],
        "lat": 26.1762,
        "lng": -98.2315,
        "radius_km": 0.5,
        "ecological_zone": "Urban Tamaulipan Thornforest Sanctuary",
    },
    {
        "id": "national-butterfly-center",
        "name": "National Butterfly Center",
        "city": "Mission",
        "county": "Hidalgo",
        "category": "Botanical & Pollinator Sanctuary",
        "place_id": 122811,
        "lat": 26.1745,
        "lng": -98.3669,
        "radius_km": 0.8,
        "ecological_zone": "Native Pollinator Gardens & Lower Rio Grande Riparian Corridor",
    },
    {
        "id": "edinburg-scenic-wetlands-wbc",
        "name": "Edinburg Scenic Wetlands & World Birding Center",
        "city": "Edinburg",
        "county": "Hidalgo",
        "category": "World Birding Center & Municipal Wetland",
        "place_id": 80355,
        "lat": 26.2910,
        "lng": -98.1361,
        "radius_km": 0.7,
        "ecological_zone": "Constructed Municipal Wetlands & Native Brush Revegetation",
    },
    {
        "id": "frontera-audubon-thicket",
        "name": "Frontera Audubon Thicket",
        "city": "Weslaco",
        "county": "Hidalgo",
        "category": "Audubon Sanctuary",
        "place_id": 122585,
        "lat": 26.1464,
        "lng": -97.9887,
        "radius_km": 0.35,
        "ecological_zone": "Urban Tamaulipan Thornscrub & Orchard Micro-Sanctuary",
    },
    {
        "id": "valley-nature-center-weslaco",
        "name": "Valley Nature Center / Gibson Park",
        "city": "Weslaco",
        "county": "Hidalgo",
        "category": "Municipal Nature Center",
        "place_id": None,
        "lat": 26.1558,
        "lng": -97.9869,
        "radius_km": 0.35,
        "ecological_zone": "6-Acre Mid-Valley Native Brush Park & Cacti Garden",
    },
    {
        "id": "old-hidalgo-pumphouse-wbc",
        "name": "Old Hidalgo Pumphouse Museum & World Birding Center",
        "city": "Hidalgo",
        "county": "Hidalgo",
        "category": "World Birding Center & Heritage Park",
        "place_id": None,
        "lat": 26.0975,
        "lng": -98.2618,
        "radius_km": 0.45,
        "ecological_zone": "Rio Grande Levee, Irrigation Canal & Hummingbird Gardens",
    },
    {
        "id": "mcallen-nature-center",
        "name": "McAllen Nature Center",
        "city": "McAllen",
        "county": "Hidalgo",
        "category": "Municipal Nature Center",
        "place_id": 78799,
        "project_id": 19832,
        "lat": 26.2041,
        "lng": -98.2672,
        "radius_km": 0.4,
        "ecological_zone": "33-Acre Old-Growth Urban Tamaulipan Thornscrub",
    },
    {
        "id": "firemens-park-town-lake-mcallen",
        "name": "Firemen's Park & Town Lake",
        "city": "McAllen",
        "county": "Hidalgo",
        "category": "Municipal Lake & Urban Park",
        "place_id": None,
        "lat": 26.2010,
        "lng": -98.2198,
        "radius_km": 0.45,
        "ecological_zone": "Urban Lacustrine Open Water & Riparian Parkland",
    },
    {
        "id": "bill-schupp-park-mcallen",
        "name": "Bill Schupp Park",
        "city": "McAllen",
        "county": "Hidalgo",
        "category": "Municipal Urban Forest Park",
        "place_id": None,
        "lat": 26.2419,
        "lng": -98.2342,
        "radius_km": 0.35,
        "ecological_zone": "Mature Urban Canopy Migrant Trap & Community Park",
    },
    {
        "id": "tres-lagos-park-mcallen",
        "name": "Tres Lagos Park & Wetland Basins",
        "city": "McAllen",
        "county": "Hidalgo",
        "category": "Municipal Wetland & Greenbelt Park",
        "place_id": None,
        "lat": 26.3295,
        "lng": -98.2295,
        "radius_km": 0.8,
        "ecological_zone": "North McAllen Stormwater Detention Lakes & Savanna Greenbelt",
    },
    {
        "id": "donna-lakes-lrgv-nwr",
        "name": "Donna Reservoir / Donna Lakes & LRGV NWR Corridor",
        "city": "Donna",
        "county": "Hidalgo",
        "category": "Reservoir & NWR Corridor",
        "place_id": None,
        "lat": 26.1350,
        "lng": -98.0685,
        "radius_km": 1.5,
        "ecological_zone": "Donna Irrigation Reservoir, Canal Marsh & Mid-Valley Brush Tracts",
    },
    {
        "id": "llano-grande-lake-arroyo-colorado",
        "name": "Llano Grande Lake & Arroyo Colorado Corridor",
        "city": "Mercedes",
        "county": "Hidalgo",
        "category": "Riparian & Waterway Corridor",
        "place_id": None,
        "lat": 26.1310,
        "lng": -97.9250,
        "radius_km": 1.2,
        "ecological_zone": "Arroyo Colorado Floodway, Oxbow Lake & Mercedes Riparian Woodland",
    },
    {
        "id": "la-sal-del-rey-lrgv-nwr",
        "name": "La Sal del Rey Tract (Lower Rio Grande Valley NWR)",
        "city": "Edinburg / Linn",
        "county": "Hidalgo",
        "category": "National Wildlife Refuge (Hypersaline Lake)",
        "place_id": 218084,
        "lat": 26.5375,
        "lng": -98.0613,
        "radius_km": 2.2,
        "ecological_zone": "Inland Hypersaline Salt Lake, Salt Flats & Tamaulipan Savanna",
    },
    {
        "id": "resaca-de-la-palma-sp",
        "name": "Resaca de la Palma State Park & WBC",
        "city": "Brownsville",
        "county": "Cameron",
        "category": "State Park & World Birding Center",
        "place_id": 75982,
        "lat": 25.9871,
        "lng": -97.5643,
        "radius_km": 2.0,
        "ecological_zone": "1,200-Acre Ancient Rio Grande Resaca & Dense Subtropical Ebony Forest",
    },
    {
        "id": "sabal-palm-sanctuary",
        "name": "Sabal Palm Sanctuary",
        "city": "Brownsville",
        "county": "Cameron",
        "category": "Old-Growth Palm Sanctuary",
        "place_id": 92512,
        "lat": 25.8521,
        "lng": -97.4182,
        "radius_km": 1.2,
        "ecological_zone": "Old-Growth Sabal mexicana Palm Forest & Rio Grande Oxbow",
    },
    {
        "id": "laguna-atascosa-nwr",
        "name": "Laguna Atascosa National Wildlife Refuge",
        "city": "Los Fresnos / Rio Hondo",
        "county": "Cameron",
        "category": "National Wildlife Refuge",
        "place_id": 119402,
        "lat": 26.2847,
        "lng": -97.3298,
        "radius_km": 5.0,
        "ecological_zone": "Coastal Prairie, Tamaulipan Ocelot Brushland & Laguna Madre Estuary",
    },
    {
        "id": "spi-birding-nature-center",
        "name": "South Padre Island Birding, Nature Center & Alligator Sanctuary",
        "city": "South Padre Island",
        "county": "Cameron",
        "category": "World Birding Center & Coastal Sanctuary",
        "place_id": None,
        "official_place_id": 114935,
        "lat": 26.1378,
        "lng": -97.1714,
        "radius_km": 0.65,
        "ecological_zone": "Barrier Island Tidal Mudflats, Salt Marsh Boardwalks & Freshwater Ponds",
    },
    {
        "id": "isla-blanca-boca-chica",
        "name": "Isla Blanca Park & Brazos Santiago Jetty Corridor",
        "city": "South Padre Island",
        "county": "Cameron",
        "category": "Coastal Barrier Island Park",
        "place_id": None,
        "lat": 26.0715,
        "lng": -97.1595,
        "radius_km": 1.2,
        "ecological_zone": "Gulf Beach, Coastal Dunes, Rock Jetties & Brazos Santiago Pass",
    },
    {
        "id": "hugh-ramsey-nature-park",
        "name": "Hugh Ramsey Nature Park & Harlingen Thicket WBC",
        "city": "Harlingen",
        "county": "Cameron",
        "category": "World Birding Center & Municipal Nature Park",
        "place_id": 133326,
        "lat": 26.1860,
        "lng": -97.6631,
        "radius_km": 0.6,
        "ecological_zone": "Arroyo Colorado Riparian Woodland & Native Hummingbird/Butterfly Gardens",
    },
    {
        "id": "palo-alto-battlefield-nhp",
        "name": "Palo Alto Battlefield National Historical Park",
        "city": "Brownsville",
        "county": "Cameron",
        "category": "National Historical Park & Coastal Prairie",
        "place_id": 95297,
        "lat": 26.0239,
        "lng": -97.4630,
        "radius_km": 1.8,
        "ecological_zone": "Gulf Cordgrass Coastal Prairie, Mesquite Motte & Resaca Beds",
    },
    {
        "id": "resaca-de-la-guerra-dean-porter",
        "name": "Resaca de la Guerra / Dean Porter Park & Zoo Resaca Corridor",
        "city": "Brownsville",
        "county": "Cameron",
        "category": "Urban Resaca & Park Corridor",
        "place_id": None,
        "lat": 25.9140,
        "lng": -97.4935,
        "radius_km": 0.55,
        "ecological_zone": "Urban Resaca Oxbow, Colonial Waterbird Rookery & Mature Ficus/Taxodium Canopy",
    },
    {
        "id": "san-benito-resaca-heavin-park",
        "name": "San Benito Resaca Trail & Heavin Memorial Park",
        "city": "San Benito",
        "county": "Cameron",
        "category": "Municipal Resaca Park",
        "place_id": None,
        "lat": 26.1225,
        "lng": -97.6250,
        "radius_km": 0.6,
        "ecological_zone": "San Benito Urban Resaca Waterway & Riparian Trail",
    },
    {
        "id": "falcon-state-park",
        "name": "Falcon State Park",
        "city": "Falcon Heights",
        "county": "Starr",
        "category": "State Park & Thornscrub Reservoir",
        "place_id": 141375,
        "lat": 26.5789,
        "lng": -99.1442,
        "radius_km": 2.0,
        "ecological_zone": "Upper Valley Chihuahuan-Tamaulipan Arid Chaparral & Falcon Reservoir Shore",
    },
    {
        "id": "roma-bluffs-wbc",
        "name": "Roma Bluffs World Birding Center",
        "city": "Roma",
        "county": "Starr",
        "category": "World Birding Center & River Bluffs",
        "place_id": None,
        "lat": 26.4063,
        "lng": -99.0185,
        "radius_km": 0.6,
        "ecological_zone": "Sandstone Rio Grande River Bluffs, Cane Riparian Zone & Arid Thornscrub",
    },
    {
        "id": "salineno-wildlife-preserve",
        "name": "Salineño Wildlife Preserve & Rio Grande Riverfront",
        "city": "Salineño",
        "county": "Starr",
        "category": "Riparian Wildlife Preserve",
        "place_id": None,
        "lat": 26.5158,
        "lng": -99.1158,
        "radius_km": 0.8,
        "ecological_zone": "Free-Flowing Rio Grande Riffles, Montezuma Bald Cypress & Starr Thornforest",
    },
    {
        "id": "port-mansfield-nature-park-willacy",
        "name": "Port Mansfield Nature Park & East Willacy Coastal Flats",
        "city": "Port Mansfield",
        "county": "Willacy",
        "category": "Coastal Nature Park & Tidal Flats",
        "place_id": None,
        "lat": 26.5562,
        "lng": -97.4320,
        "radius_km": 1.5,
        "ecological_zone": "Laguna Madre Wind-Tidal Flats, Live Oak Motte & Coastal Salt Prairie",
    },
    {
        "id": "utrgv-edinburg-campus",
        "name": "UTRGV Edinburg Main Campus",
        "city": "Edinburg",
        "county": "Hidalgo",
        "category": "UTRGV Exemplar Campus",
        "place_id": 214507,
        "lat": 26.3089,
        "lng": -98.1752,
        "radius_km": 0.7,
        "ecological_zone": "Higher-Ed Urban Canopy, Native Plant Lab Gardens & Agroecology Plots",
    },
    {
        "id": "utrgv-brownsville-resaca-campus",
        "name": "UTRGV Brownsville Resaca Campus & Lozano Banco",
        "city": "Brownsville",
        "county": "Cameron",
        "category": "UTRGV Exemplar Campus",
        "place_id": None,
        "lat": 25.8945,
        "lng": -97.4885,
        "radius_km": 0.65,
        "ecological_zone": "Fort Brown Resaca Oxbow, Lozano Banco Wetland & Subtropical Campus Canopy",
    },
]

# Cache Wikimedia thumbnail lookups across sites so repeated flagship species
# (e.g., Great Kiskadee, Green Jay, Queen Butterfly) only get queried once.
WIKI_PHOTO_CACHE: Dict[str, Optional[str]] = {}


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate great-circle distance in statute miles between two WGS84 coordinates."""
    r_miles = 3958.7613
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return round(2.0 * r_miles * math.atan2(math.sqrt(a), math.sqrt(1.0 - a)), 2)


def fetch_inat_json(endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a paced GET request against `api.inaturalist.org/v1` with mandatory
    1.4s pacing and exponential retry on HTTP 429 / transient 5xx errors.
    """
    qs = urllib.parse.urlencode(params)
    url = f"{INAT_API_BASE}/{endpoint.lstrip('/')}?{qs}"

    for attempt in range(MAX_RETRIES + 1):
        time.sleep(INAT_PACE_SECONDS)
        req = urllib.request.Request(url, headers=REQUEST_HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < MAX_RETRIES:
                backoff = INAT_429_BASE_SLEEP * (2 ** attempt)
                print(
                    f"  [WARN] HTTP 429 rate-limit on {endpoint}; backing off {backoff:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(backoff)
                continue
            if 500 <= exc.code < 600 and attempt < MAX_RETRIES:
                backoff = 4.0 * (2 ** attempt)
                print(
                    f"  [WARN] HTTP {exc.code} on {endpoint}; retrying in {backoff:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(backoff)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < MAX_RETRIES:
                backoff = 4.0 * (2 ** attempt)
                print(
                    f"  [WARN] Network error ({exc}) on {endpoint}; retrying in {backoff:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(backoff)
                continue
            raise

    return {}


def fetch_wikimedia_thumbnail(scientific_name: str) -> Optional[str]:
    """
    Fetch a clean Wikimedia Commons CC/PD thumbnail URL via Wikipedia's REST API
    when iNaturalist's default taxon photo lacks an open Creative Commons license.
    Contains zero user metadata.
    """
    if not scientific_name:
        return None
    if scientific_name in WIKI_PHOTO_CACHE:
        return WIKI_PHOTO_CACHE[scientific_name]

    slug = urllib.parse.quote(scientific_name.replace(" ", "_"))
    url = f"{WIKI_SUMMARY_BASE}/{slug}"
    req = urllib.request.Request(url, headers=REQUEST_HEADERS)
    photo_url: Optional[str] = None
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            thumb = data.get("thumbnail") or {}
            src = thumb.get("source")
            if isinstance(src, str) and src.startswith("https://upload.wikimedia.org/"):
                photo_url = src
    except Exception:
        photo_url = None

    WIKI_PHOTO_CACHE[scientific_name] = photo_url
    return photo_url


def extract_clean_species_photo(
    taxon: Dict[str, Any], scientific_name: str
) -> Tuple[Optional[str], Optional[str], str]:
    """
    Return `(photo_url, square_url, license_tag)` with ZERO user/attribution strings.
    Prefers CC-licensed iNaturalist open-data / Wikimedia URLs; falls back to Wikipedia
    REST Wikimedia Commons thumbnail when the iNat default photo has no open CC license.
    """
    default_photo = taxon.get("default_photo") or {}
    license_code = (default_photo.get("license_code") or "").strip().lower()
    medium_url = default_photo.get("medium_url") or default_photo.get("url")
    square_url = default_photo.get("square_url") or medium_url

    # Strip any query strings just in case
    if isinstance(medium_url, str) and "?" in medium_url:
        medium_url = medium_url.split("?", 1)[0]
    if isinstance(square_url, str) and "?" in square_url:
        square_url = square_url.split("?", 1)[0]

    is_open_cc = (
        license_code in CC_LICENSE_CODES
        or (isinstance(medium_url, str) and "inaturalist-open-data.s3.amazonaws.com" in medium_url)
        or (isinstance(medium_url, str) and "wikimedia.org" in medium_url)
    )

    if is_open_cc and medium_url:
        return medium_url, square_url, (license_code or "cc-open")

    # Fallback to Wikimedia Commons CC/PD summary thumbnail
    wiki_thumb = fetch_wikimedia_thumbnail(scientific_name)
    if wiki_thumb:
        return wiki_thumb, wiki_thumb, "wikimedia-cc"

    # Last-resort taxon reference image URL (still zero user metadata / zero attribution strings)
    if medium_url:
        return medium_url, square_url, "inat-taxon-ref"

    return None, None, "none"


def build_query_filter(site: Dict[str, Any], use_radius_fallback: bool = False) -> Tuple[Dict[str, Any], str, str]:
    """
    Build the iNaturalist API spatial filter dict, query mode label, and direct
    teacher/student clickable `inat_explore_url`.
    """
    place_id = site.get("place_id")
    if place_id and not use_radius_fallback:
        params = {"place_id": int(place_id)}
        explore_url = f"https://www.inaturalist.org/observations?place_id={int(place_id)}"
        return params, "place_id", explore_url

    lat = round(float(site["lat"]), 5)
    lng = round(float(site["lng"]), 5)
    rad = float(site["radius_km"])
    params = {"lat": lat, "lng": lng, "radius": rad}
    explore_url = f"https://www.inaturalist.org/observations?lat={lat}&lng={lng}&radius={rad}"
    return params, "lat_lng_radius", explore_url


def harvest_single_site(site: Dict[str, Any], index: int, total_sites: int) -> Dict[str, Any]:
    """Harvest zero-PII iNaturalist metrics for one RGV nature center, park, or campus."""
    spatial_params, query_mode, explore_url = build_query_filter(site, use_radius_fallback=False)

    print(
        f"[{index:02d}/{total_sites:02d}] Harvesting {site['name']} ({site['city']}, {site['county']} Co.) via {query_mode}...",
        flush=True,
    )

    # 1. Total observations
    obs_resp = fetch_inat_json("observations", {**spatial_params, "per_page": 1})
    total_obs = int(obs_resp.get("total_results", 0))

    # Automatic fallback to lat/lng/radius if a place_id polygon ever returns 0 observations
    if total_obs == 0 and query_mode == "place_id":
        print(
            f"  [INFO] place_id={site.get('place_id')} returned 0 obs; falling back to lat/lng radius...",
            flush=True,
        )
        spatial_params, query_mode, explore_url = build_query_filter(site, use_radius_fallback=True)
        obs_resp = fetch_inat_json("observations", {**spatial_params, "per_page": 1})
        total_obs = int(obs_resp.get("total_results", 0))

    # 2. Research-Grade observations
    rg_resp = fetch_inat_json(
        "observations",
        {**spatial_params, "quality_grade": "research", "per_page": 1},
    )
    rg_obs = int(rg_resp.get("total_results", 0))
    rg_pct = round((rg_obs / total_obs) * 100.0, 1) if total_obs > 0 else 0.0

    # 3. Anonymous unique observer count (ZERO-PII: read ONLY `total_results` integer; discard response immediately)
    observers_resp = fetch_inat_json("observations/observers", {**spatial_params, "per_page": 1})
    unique_observer_count = int(observers_resp.get("total_results", 0))
    del observers_resp  # Immediately discard raw observer response in memory

    # 4. Species counts (per_page=250 captures top 8 flagship species + broad iconic breakdown + exact total_species)
    sp_resp = fetch_inat_json("observations/species_counts", {**spatial_params, "per_page": 250})
    total_species = int(sp_resp.get("total_results", 0))
    sp_results = sp_resp.get("results") or []

    iconic_obs_counts: Dict[str, int] = {k: 0 for k in ICONIC_TAXA_ORDER}
    iconic_obs_counts["Other"] = 0
    iconic_species_counts: Dict[str, int] = {k: 0 for k in ICONIC_TAXA_ORDER}
    iconic_species_counts["Other"] = 0

    top_species: List[Dict[str, Any]] = []

    for idx, item in enumerate(sp_results):
        obs_count = int(item.get("count", 0))
        taxon = item.get("taxon") or {}
        iconic_name = taxon.get("iconic_taxon_name") or "Other"
        bucket = iconic_name if iconic_name in iconic_obs_counts else "Other"

        iconic_obs_counts[bucket] += obs_count
        iconic_species_counts[bucket] += 1

        if idx < 8:
            sci_name = taxon.get("name") or "Unknown Taxon"
            common_name = (
                taxon.get("preferred_common_name")
                or taxon.get("english_common_name")
                or sci_name
            )
            photo_url, square_url, photo_license = extract_clean_species_photo(taxon, sci_name)
            top_species.append(
                {
                    "rank": idx + 1,
                    "taxon_id": taxon.get("id"),
                    "scientific_name": sci_name,
                    "common_name": common_name,
                    "iconic_taxon": iconic_name,
                    "count": obs_count,
                    "photo_url": photo_url,
                    "photo_square_url": square_url,
                    "photo_license": photo_license,
                }
            )

    # Prune zero-count buckets beyond core iconic groups while always keeping core 7 groups explicit
    core_iconic_groups = {"Aves", "Insecta", "Plantae", "Reptilia", "Mammalia", "Arachnida", "Fungi", "Amphibia"}
    clean_iconic_breakdown = {
        k: v for k, v in iconic_obs_counts.items() if (v > 0 or k in core_iconic_groups)
    }
    clean_iconic_species_breakdown = {
        k: v for k, v in iconic_species_counts.items() if (v > 0 or k in core_iconic_groups)
    }

    dist_miles = haversine_miles(
        MID_VALLEY_CENTROID_LAT,
        MID_VALLEY_CENTROID_LNG,
        float(site["lat"]),
        float(site["lng"]),
    )

    print(
        f"    -> {total_obs:,} obs ({rg_pct:.1f}% RG) | {total_species:,} spp | "
        f"{unique_observer_count:,} anon observers | {dist_miles:.1f} mi from Mid-Valley",
        flush=True,
    )

    record: Dict[str, Any] = {
        "id": site["id"],
        "name": site["name"],
        "city": site["city"],
        "county": site["county"],
        "category": site["category"],
        "ecological_zone": site["ecological_zone"],
        "coordinates": {
            "lat": round(float(site["lat"]), 5),
            "lng": round(float(site["lng"]), 5),
        },
        "query_method": query_mode,
        "place_id": site.get("place_id") if query_mode == "place_id" else site.get("official_place_id"),
        "radius_km": None if query_mode == "place_id" else float(site["radius_km"]),
        "distance_from_midvalley_miles": dist_miles,
        "inat_explore_url": explore_url,
        "total_observations": total_obs,
        "research_grade_observations": rg_obs,
        "research_grade_pct": rg_pct,
        "total_species": total_species,
        "unique_observer_count": unique_observer_count,
        "sampled_top_taxa_window": len(sp_results),
        "iconic_breakdown": clean_iconic_breakdown,
        "iconic_species_breakdown_top250": clean_iconic_species_breakdown,
        "top_species": top_species,
    }
    if site.get("project_id"):
        record["project_id"] = int(site["project_id"])
    if site.get("sub_place_ids"):
        record["sub_place_ids"] = site["sub_place_ids"]

    return record


def assert_zero_pii(payload_obj: Dict[str, Any]) -> None:
    """
    Mechanical pre-write Zero-PII gate enforcing Global Rule 1 (COPPA / FERPA).
    Rejects any payload containing forbidden user/attribution keys or email addresses.
    """
    serialized = json.dumps(payload_obj, ensure_ascii=False)
    forbidden_keys = [
        '"login":',
        '"user_login":',
        '"user_name":',
        '"username":',
        '"attribution":',
        '"observer_name":',
        '"user_id":',
    ]
    for fk in forbidden_keys:
        if fk in serialized:
            raise ValueError(f"ZERO-PII GATE FAILURE: Forbidden key {fk} detected in output payload!")

    email_pattern = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    emails = email_pattern.findall(serialized)
    if emails:
        raise ValueError(f"ZERO-PII GATE FAILURE: Email pattern detected in output payload: {emails[:2]}")


def main() -> int:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    subproject_dir = os.path.dirname(script_dir)
    output_path = os.path.join(subproject_dir, "data", "rgv_parks_nature_centers_inat.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    started_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"=== RGV Parks, Nature Centers & Exemplar Campuses iNaturalist Harvest ===", flush=True)
    print(f"Sites scheduled: {len(RGV_SITES)} across Hidalgo, Cameron, Willacy & Starr Counties", flush=True)
    print(f"Mid-Valley Cool Schools Centroid: ({MID_VALLEY_CENTROID_LAT}, {MID_VALLEY_CENTROID_LNG})", flush=True)

    harvested_sites: List[Dict[str, Any]] = []
    for idx, site in enumerate(RGV_SITES, start=1):
        rec = harvest_single_site(site, idx, len(RGV_SITES))
        harvested_sites.append(rec)

    # Sort sites by total_observations descending for hotspot ranking, and assign biodiversity_rank
    ranked_by_obs = sorted(
        harvested_sites,
        key=lambda s: (s["total_observations"], s["total_species"]),
        reverse=True,
    )
    for rank_idx, rec in enumerate(ranked_by_obs, start=1):
        rec["rgv_observation_rank"] = rank_idx

    ranked_by_spp = sorted(
        harvested_sites,
        key=lambda s: (s["total_species"], s["total_observations"]),
        reverse=True,
    )
    spp_rank_map = {rec["id"]: r for r, rec in enumerate(ranked_by_spp, start=1)}
    for rec in ranked_by_obs:
        rec["rgv_species_richness_rank"] = spp_rank_map[rec["id"]]

    # Aggregate county & regional summary metrics (note: cross-site totals sum site records)
    counties_summary: Dict[str, Dict[str, Any]] = {}
    for rec in ranked_by_obs:
        cnty = rec["county"]
        if cnty not in counties_summary:
            counties_summary[cnty] = {
                "site_count": 0,
                "sum_site_observations": 0,
                "sum_research_grade_observations": 0,
                "max_single_site_species": 0,
                "top_hotspot": rec["name"],
            }
        counties_summary[cnty]["site_count"] += 1
        counties_summary[cnty]["sum_site_observations"] += rec["total_observations"]
        counties_summary[cnty]["sum_research_grade_observations"] += rec["research_grade_observations"]
        if rec["total_species"] > counties_summary[cnty]["max_single_site_species"]:
            counties_summary[cnty]["max_single_site_species"] = rec["total_species"]

    sum_obs = sum(r["total_observations"] for r in ranked_by_obs)
    sum_rg = sum(r["research_grade_observations"] for r in ranked_by_obs)

    payload: Dict[str, Any] = {
        "metadata": {
            "title": "Rio Grande Valley Nature Centers, Parks & Exemplar Campuses — iNaturalist Biodiversity Baseline",
            "project": "Texas Trees Foundation (TTFS) × UTRGV Project Cool Schools",
            "subproject": "rgv_inat_bioblitz_schools",
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "harvest_started_at_utc": started_utc,
            "source_api": "https://api.inaturalist.org/v1",
            "privacy_compliance": (
                "GLOBAL RULE 1 ZERO-PII ENFORCED: No observer usernames, logins, real names, user IDs, "
                "emails, or photo attribution names are stored anywhere in this dataset."
            ),
            "midvalley_cool_schools_centroid": {
                "label": "Donna ISD & Mercedes ISD Mid-Valley Centroid",
                "lat": MID_VALLEY_CENTROID_LAT,
                "lng": MID_VALLEY_CENTROID_LNG,
            },
            "total_sites_harvested": len(ranked_by_obs),
            "counties_covered": ["Hidalgo", "Cameron", "Willacy", "Starr"],
            "regional_totals_across_sites": {
                "sum_observations_across_31_sites": sum_obs,
                "sum_research_grade_observations": sum_rg,
                "overall_research_grade_pct": round((sum_rg / sum_obs) * 100.0, 1) if sum_obs else 0.0,
                "highest_species_single_site": ranked_by_spp[0]["name"] if ranked_by_spp else None,
                "highest_species_count": ranked_by_spp[0]["total_species"] if ranked_by_spp else 0,
            },
            "county_breakdown": counties_summary,
        },
        "sites": ranked_by_obs,
    }

    # Mechanical Zero-PII verification before writing a single byte to disk
    assert_zero_pii(payload)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"\n[SUCCESS] Zero-PII JSON written to: {output_path}", flush=True)
    print(f"[SUMMARY] {len(ranked_by_obs)} sites | {sum_obs:,} site-observations ({sum_rg:,} Research Grade)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
