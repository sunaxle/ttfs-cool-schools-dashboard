#!/usr/bin/env python3
"""
Shard 2 (West Hidalgo & Starr County) K-12 School iNaturalist Harvester
TTFS x UTRGV Project Cool Schools

STRICT PRIVACY / ZERO-PII COMPLIANCE (GLOBAL RULE 1):
- NEVER reads, logs, stores, or outputs `user.login`, `user.name`, or individual `user.id` values.
- Only computes anonymous campus-level integer counts (`unique_observers = len(user_id_set)`)
  transiently in memory and immediately discards raw IDs.
"""

from __future__ import annotations

import collections
import datetime
import json
import math
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT_DIR / "data" / "rgv_all_schools_directory.json"
OUTPUT_PATH = ROOT_DIR / "data" / "schools_inat_shard2_westhidalgo_starr.json"

INAT_OBS_ENDPOINT = "https://api.inaturalist.org/v1/observations"
USER_AGENT = "TTFS-UTRGV-CoolSchools-RGV-SchoolBioBlitz-Shard2/1.0 (Zero-PII Anonymous Aggregate Research)"

PACE_SECONDS = 2.4
RETRY_BACKOFFS = (8.0, 16.0, 25.0)

CLUSTER_SEED_RADIUS_DEG = 0.015
CLUSTER_MAX_SPAN_DEG = 0.026
PAD_LAT_DEG = 0.0034
PAD_LON_DEG = 0.0038
MAX_PAGES_PER_CLUSTER = 5
PER_PAGE = 200

CAMPUS_RADIUS_M = 220.0
WALKSHED_RADIUS_M = 350.0
NEAREST_TIE_TOLERANCE_M = 60.0
MAX_POSITIONAL_ACCURACY_M = 250.0

ACADEMIC_MONTHS = {1, 2, 3, 4, 5, 8, 9, 10, 11, 12}
ICONIC_BUCKETS = (
    "Aves",
    "Insecta",
    "Plantae",
    "Reptilia",
    "Mammalia",
    "Arachnida",
    "Fungi",
    "Amphibia",
    "Other",
)


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Exact Haversine distance in meters between two WGS84 points."""
    earth_r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2.0 * earth_r * math.asin(min(1.0, math.sqrt(a)))


def is_shard2_school(school: dict[str, Any]) -> bool:
    """Filter for Shard 2: Starr County OR West Hidalgo County (lon < -98.165)."""
    county = school.get("county")
    lon = float(school["lon"])
    return county == "Starr" or (county == "Hidalgo" and lon < -98.165)


def build_spatial_clusters(schools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Greedily cluster unassigned schools within 0.015 deg of a seed school,
    keeping max box span <= 0.026 deg lat/lon, then pad by 0.0034 lat / 0.0038 lon.
    """
    unassigned = sorted(schools, key=lambda s: (float(s["lat"]), float(s["lon"]), str(s["id"])))
    clusters: list[dict[str, Any]] = []

    while unassigned:
        best_idx = 0
        best_neighbors = -1
        for idx, cand in enumerate(unassigned):
            clat, clon = float(cand["lat"]), float(cand["lon"])
            cnt = sum(
                1
                for other in unassigned
                if abs(float(other["lat"]) - clat) <= CLUSTER_SEED_RADIUS_DEG
                and abs(float(other["lon"]) - clon) <= CLUSTER_SEED_RADIUS_DEG
            )
            if cnt > best_neighbors:
                best_neighbors = cnt
                best_idx = idx

        seed = unassigned.pop(best_idx)
        seed_lat, seed_lon = float(seed["lat"]), float(seed["lon"])
        members = [seed]
        min_lat = max_lat = seed_lat
        min_lon = max_lon = seed_lon

        candidates_sorted = sorted(
            unassigned,
            key=lambda s: max(abs(float(s["lat"]) - seed_lat), abs(float(s["lon"]) - seed_lon)),
        )
        picked_ids: set[str] = set()
        for cand in candidates_sorted:
            clat, clon = float(cand["lat"]), float(cand["lon"])
            n_min_lat = min(min_lat, clat)
            n_max_lat = max(max_lat, clat)
            n_min_lon = min(min_lon, clon)
            n_max_lon = max(max_lon, clon)
            if (
                (n_max_lat - n_min_lat) <= CLUSTER_MAX_SPAN_DEG + 1e-12
                and (n_max_lon - n_min_lon) <= CLUSTER_MAX_SPAN_DEG + 1e-12
            ):
                members.append(cand)
                picked_ids.add(str(cand["id"]))
                min_lat, max_lat = n_min_lat, n_max_lat
                min_lon, max_lon = n_min_lon, n_max_lon

        unassigned = [s for s in unassigned if str(s["id"]) not in picked_ids]
        clusters.append(
            {
                "cluster_index": len(clusters) + 1,
                "school_count": len(members),
                "swlat": round(min_lat - PAD_LAT_DEG, 6),
                "swlng": round(min_lon - PAD_LON_DEG, 6),
                "nelat": round(max_lat + PAD_LAT_DEG, 6),
                "nelng": round(max_lon + PAD_LON_DEG, 6),
                "schools": members,
            }
        )

    return clusters


def fetch_inat_page(
    swlat: float,
    swlng: float,
    nelat: float,
    nelng: float,
    page: int,
) -> dict[str, Any]:
    """Fetch a single page from iNaturalist API v1 with strict 2.4s pacing and 429/network retries."""
    params = {
        "swlat": f"{swlat:.6f}",
        "swlng": f"{swlng:.6f}",
        "nelat": f"{nelat:.6f}",
        "nelng": f"{nelng:.6f}",
        "verifiable": "true",
        "per_page": str(PER_PAGE),
        "page": str(page),
        "order_by": "id",
        "order": "desc",
    }
    url = f"{INAT_OBS_ENDPOINT}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )

    last_err: Exception | None = None
    for attempt in range(len(RETRY_BACKOFFS) + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                data = json.loads(raw)
            time.sleep(PACE_SECONDS)
            return data
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            code = getattr(exc, "code", "NET")
            if attempt < len(RETRY_BACKOFFS):
                wait_s = RETRY_BACKOFFS[attempt]
                print(
                    f"  [WARN] HTTP/Network issue ({code}) on page {page}; retrying in {wait_s}s...",
                    flush=True,
                )
                time.sleep(wait_s)
            else:
                break

    raise RuntimeError(f"Failed to fetch {url} after retries: {last_err}")


def extract_clean_observation(obs: dict[str, Any]) -> dict[str, Any] | None:
    """
    Validate quality filters and extract ONLY non-PII analytical fields
    plus transient integer observer key (kept strictly in memory, never written).
    """
    if obs.get("obscured") is True:
        return None
    if obs.get("geoprivacy") in ("obscured", "private"):
        return None
    if obs.get("taxon_geoprivacy") in ("obscured", "private"):
        return None

    pos_acc = obs.get("positional_accuracy")
    if pos_acc is not None:
        try:
            if float(pos_acc) > MAX_POSITIONAL_ACCURACY_M:
                return None
        except (TypeError, ValueError):
            pass

    lat: float | None = None
    lon: float | None = None
    geojson = obs.get("geojson")
    if isinstance(geojson, dict):
        coords = geojson.get("coordinates")
        if isinstance(coords, (list, tuple)) and len(coords) >= 2:
            try:
                lon = float(coords[0])
                lat = float(coords[1])
            except (TypeError, ValueError):
                lat = lon = None

    if lat is None or lon is None:
        loc_str = obs.get("location")
        if isinstance(loc_str, str) and "," in loc_str:
            parts = loc_str.split(",")
            try:
                lat = float(parts[0].strip())
                lon = float(parts[1].strip())
            except (TypeError, ValueError):
                lat = lon = None

    if lat is None or lon is None or not (math.isfinite(lat) and math.isfinite(lon)):
        return None

    obs_id = obs.get("id")
    if obs_id is None:
        return None

    taxon = obs.get("taxon") or {}
    sci_name = (taxon.get("name") or "").strip()
    common_name = (
        taxon.get("preferred_common_name")
        or taxon.get("english_common_name")
        or sci_name
        or "Unidentified Taxon"
    ).strip()
    raw_iconic = (taxon.get("iconic_taxon_name") or "").strip()
    iconic_taxon = raw_iconic if raw_iconic in ICONIC_BUCKETS[:-1] else "Other"

    obs_date_raw = obs.get("observed_on") or ""
    if not obs_date_raw and isinstance(obs.get("observed_on_details"), dict):
        obs_date_raw = obs["observed_on_details"].get("date") or ""
    obs_date = str(obs_date_raw).strip()[:10]
    parsed_date: datetime.date | None = None
    if len(obs_date) == 10:
        try:
            parsed_date = datetime.date.fromisoformat(obs_date)
        except ValueError:
            obs_date = ""
            parsed_date = None
    else:
        obs_date = ""

    # Transient observer integer token (in-memory only; NEVER logged or serialized)
    user_obj = obs.get("user")
    observer_uid: int | None = None
    if isinstance(user_obj, dict) and isinstance(user_obj.get("id"), int):
        observer_uid = int(user_obj["id"])

    return {
        "id": int(obs_id),
        "lat": lat,
        "lon": lon,
        "quality_grade": str(obs.get("quality_grade") or ""),
        "sci_name": sci_name,
        "common_name": common_name,
        "iconic_taxon": iconic_taxon,
        "obs_date": obs_date,
        "parsed_date": parsed_date,
        "_transient_uid": observer_uid,
    }


def classify_usage_tier(campus_obs_220m: int, bioblitz_burst_days: int) -> str:
    if campus_obs_220m >= 25 or bioblitz_burst_days >= 1:
        return "Active Classroom / BioBlitz Hub"
    if 5 <= campus_obs_220m < 25:
        return "Emerging Campus Usage"
    if 1 <= campus_obs_220m < 5:
        return "Incidental / Early (1-4 obs)"
    return "Zero Observations (Untapped)"


def harvest_bbox(
    swlat: float,
    swlng: float,
    nelat: float,
    nelng: float,
    max_pages: int,
    dedup_obs: dict[int, dict[str, Any]],
) -> tuple[int, int, int, int]:
    """Harvest up to max_pages for a bounding box; returns (http_calls, raw_cnt, filtered_cnt, total_results)."""
    page = 1
    box_total_results = 0
    http_calls = 0
    raw_cnt = 0
    filtered_cnt = 0

    while page <= max_pages:
        payload = fetch_inat_page(swlat, swlng, nelat, nelng, page)
        http_calls += 1
        results = payload.get("results") or []
        if page == 1:
            box_total_results = int(payload.get("total_results") or 0)

        raw_cnt += len(results)
        for raw_obs in results:
            cleaned = extract_clean_observation(raw_obs)
            if cleaned is None:
                filtered_cnt += 1
                continue
            dedup_obs[cleaned["id"]] = cleaned

        if box_total_results > page * PER_PAGE and page < max_pages and results:
            page += 1
        else:
            break

    return http_calls, raw_cnt, filtered_cnt, box_total_results


def main() -> int:
    if not INPUT_PATH.exists():
        print(f"[ERROR] Missing school directory: {INPUT_PATH}", file=sys.stderr)
        return 1

    with INPUT_PATH.open("r", encoding="utf-8") as fh:
        all_schools: list[dict[str, Any]] = json.load(fh)

    shard2_schools = [s for s in all_schools if is_shard2_school(s)]
    clusters = build_spatial_clusters(shard2_schools)

    print(
        f"[Shard 2 Harvester] Loaded {len(all_schools)} RGV schools -> "
        f"{len(shard2_schools)} Shard 2 schools grouped into {len(clusters)} spatial clusters.",
        flush=True,
    )

    dedup_obs: dict[int, dict[str, Any]] = {}
    total_http_calls = 0
    total_raw_fetched = 0
    total_filtered_out = 0

    for cl in clusters:
        c_idx = cl["cluster_index"]
        swlat, swlng, nelat, nelng = cl["swlat"], cl["swlng"], cl["nelat"], cl["nelng"]
        calls, raws, filts, _ = harvest_bbox(
            swlat, swlng, nelat, nelng, MAX_PAGES_PER_CLUSTER, dedup_obs
        )
        total_http_calls += calls
        total_raw_fetched += raws
        total_filtered_out += filts

        if c_idx % 10 == 0 or c_idx == len(clusters):
            print(
                f"  Cluster {c_idx}/{len(clusters)} complete | "
                f"HTTP calls: {total_http_calls} | Clean deduplicated obs: {len(dedup_obs)}",
                flush=True,
            )

    obs_list = list(dedup_obs.values())
    print(
        f"[Shard 2 Harvester] Harvest complete: {total_http_calls} HTTP calls, "
        f"{total_raw_fetched} raw records scanned, {total_filtered_out} obscured/coarse discarded, "
        f"{len(obs_list)} unique high-accuracy observations retained.",
        flush=True,
    )

    # Precompute minimum distance from each retained observation to ANY school in the 625-school RGV directory
    all_school_coords = [(float(s["lat"]), float(s["lon"])) for s in all_schools]
    obs_min_school_dist: dict[int, float] = {}
    for o in obs_list:
        olat, olon = o["lat"], o["lon"]
        best_d = float("inf")
        for slat, slon in all_school_coords:
            if abs(slat - olat) > 0.006 or abs(slon - olon) > 0.006:
                continue
            d = haversine_m(olat, olon, slat, slon)
            if d < best_d:
                best_d = d
        obs_min_school_dist[o["id"]] = best_d

    # Compute school-level metrics for Shard 2
    enriched_schools: list[dict[str, Any]] = []
    for school in shard2_schools:
        slat = float(school["lat"])
        slon = float(school["lon"])

        campus_hits: list[dict[str, Any]] = []
        strict_nearest_220m = 0
        walkshed_350m = 0

        for o in obs_list:
            if abs(o["lat"] - slat) > 0.004 or abs(o["lon"] - slon) > 0.0045:
                continue
            dist_m = haversine_m(slat, slon, o["lat"], o["lon"])
            if dist_m <= WALKSHED_RADIUS_M:
                walkshed_350m += 1
                if dist_m <= CAMPUS_RADIUS_M:
                    campus_hits.append(o)
                    if dist_m <= obs_min_school_dist[o["id"]] + NEAREST_TIE_TOLERANCE_M:
                        strict_nearest_220m += 1

        campus_obs_220m = len(campus_hits)
        research_grade_obs = sum(1 for o in campus_hits if o["quality_grade"] == "research")

        distinct_species: set[str] = set()
        transient_observer_ids: set[int] = set()
        academic_season_obs = 0
        date_counts: collections.Counter[str] = collections.Counter()
        active_years_set: set[int] = set()
        latest_obs_date = ""

        iconic_counts: dict[str, int] = {k: 0 for k in ICONIC_BUCKETS}
        species_counter: collections.Counter[str] = collections.Counter()
        species_meta: dict[str, tuple[str, str]] = {}

        for o in campus_hits:
            if o["sci_name"]:
                distinct_species.add(o["sci_name"])
                species_counter[o["sci_name"]] += 1
                if o["sci_name"] not in species_meta:
                    species_meta[o["sci_name"]] = (o["common_name"], o["iconic_taxon"])

            if o["_transient_uid"] is not None:
                transient_observer_ids.add(o["_transient_uid"])

            iconic_counts[o["iconic_taxon"]] = iconic_counts.get(o["iconic_taxon"], 0) + 1

            pdate: datetime.date | None = o["parsed_date"]
            if pdate is not None:
                d_str = o["obs_date"]
                date_counts[d_str] += 1
                active_years_set.add(pdate.year)
                if d_str > latest_obs_date:
                    latest_obs_date = d_str
                if pdate.month in ACADEMIC_MONTHS and pdate.weekday() < 5:
                    academic_season_obs += 1

        # Compute anonymous integer observer count & immediately discard transient ID set
        unique_observers = len(transient_observer_ids)
        transient_observer_ids.clear()

        bioblitz_burst_days = sum(1 for cnt in date_counts.values() if cnt >= 5)
        max_single_day_obs = max(date_counts.values()) if date_counts else 0
        active_years = sorted(active_years_set)
        usage_tier = classify_usage_tier(campus_obs_220m, bioblitz_burst_days)

        top_species = [
            {
                "common_name": species_meta[sci][0],
                "scientific_name": sci,
                "iconic_taxon": species_meta[sci][1],
                "count": cnt,
            }
            for sci, cnt in sorted(species_counter.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
        ]

        record = dict(school)
        record.update(
            {
                "shard": "shard2_westhidalgo_starr",
                "campus_obs_220m": campus_obs_220m,
                "strict_nearest_obs_220m": strict_nearest_220m,
                "walkshed_obs_350m": walkshed_350m,
                "research_grade_obs": research_grade_obs,
                "species_count": len(distinct_species),
                "unique_observers": unique_observers,
                "academic_season_obs": academic_season_obs,
                "bioblitz_burst_days": bioblitz_burst_days,
                "max_single_day_obs": max_single_day_obs,
                "active_years": active_years,
                "latest_obs_date": latest_obs_date,
                "usage_tier": usage_tier,
                "iconic_counts": iconic_counts,
                "top_species": top_species,
                "inat_campus_url": (
                    f"https://www.inaturalist.org/observations"
                    f"?lat={school['lat']}&lng={school['lon']}&radius=0.25&verifiable=true"
                ),
            }
        )
        enriched_schools.append(record)

    # Clear transient IDs from observation cache before exiting
    for o in obs_list:
        o.pop("_transient_uid", None)

    # Sort output by campus_obs_220m desc, walkshed_obs_350m desc, species_count desc, name asc
    enriched_schools.sort(
        key=lambda r: (
            -int(r["campus_obs_220m"]),
            -int(r["walkshed_obs_350m"]),
            -int(r["species_count"]),
            str(r["name"]),
        )
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as fh:
        json.dump(enriched_schools, fh, indent=2)
        fh.write("\n")

    tier_summary = collections.Counter(r["usage_tier"] for r in enriched_schools)
    print(f"[Shard 2 Harvester] Saved {len(enriched_schools)} records to {OUTPUT_PATH}", flush=True)
    print(f"[Shard 2 Harvester] Usage Tiers: {dict(tier_summary)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
