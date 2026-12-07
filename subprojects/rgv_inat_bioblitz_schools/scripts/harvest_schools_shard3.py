#!/usr/bin/env python3
"""
Shard 3 (Cameron County) K-12 School iNaturalist Harvester
TTFS x UTRGV Project Cool Schools

GLOBAL RULE 1 (ZERO-PII):
- NEVER writes, logs, or stores user.login, user.name, or individual user.id strings.
- Maps observer identities in ephemeral memory to transient integer counters only,
  emitting strictly anonymous campus-level unique_observers integer counts.
"""

from __future__ import annotations

import datetime
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_PATH = BASE_DIR / "data" / "rgv_all_schools_directory.json"
OUTPUT_PATH = BASE_DIR / "data" / "schools_inat_shard3_cameron.json"

INAT_OBS_ENDPOINT = "https://api.inaturalist.org/v1/observations"
USER_AGENT = "UTRGV-CoolSchools-RGV-BioBlitz-Research/1.0 (Zero-PII Campus Ecology Audit)"

REQUEST_DELAY_SEC = 2.5
RETRY_BACKOFFS_SEC = (8, 16, 25)
MAX_PAGES_PER_BOX = 5
PER_PAGE = 200

ICONIC_TAXA_KEYS = (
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
    """Exact Haversine distance in meters between two WGS84 coordinates."""
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def build_spatial_clusters(schools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Greedily cluster unassigned schools within 0.015 deg (~1.6 km) of a seed school,
    keeping max box span <= 0.026 deg lat/lon, then pad by 0.0034 deg lat and 0.0038 deg lon.
    """
    unassigned = list(schools)
    clusters: list[dict[str, Any]] = []

    while unassigned:
        # Select seed with highest density of unassigned neighbors within 0.015 deg
        seed = max(
            unassigned,
            key=lambda c: sum(
                1
                for o in unassigned
                if abs(o["lat"] - c["lat"]) <= 0.015 and abs(o["lon"] - c["lon"]) <= 0.015
            ),
        )
        unassigned.remove(seed)
        members = [seed]
        min_lat = max_lat = float(seed["lat"])
        min_lon = max_lon = float(seed["lon"])

        # Evaluate unassigned schools ordered by squared degree distance to seed
        candidates = sorted(
            unassigned,
            key=lambda o: (o["lat"] - seed["lat"]) ** 2 + (o["lon"] - seed["lon"]) ** 2,
        )
        remaining: list[dict[str, Any]] = []
        for s in candidates:
            slat = float(s["lat"])
            slon = float(s["lon"])
            if abs(slat - seed["lat"]) <= 0.015 and abs(slon - seed["lon"]) <= 0.015:
                new_min_lat = min(min_lat, slat)
                new_max_lat = max(max_lat, slat)
                new_min_lon = min(min_lon, slon)
                new_max_lon = max(max_lon, slon)
                if (new_max_lat - new_min_lat) <= 0.026 and (new_max_lon - new_min_lon) <= 0.026:
                    members.append(s)
                    min_lat, max_lat = new_min_lat, new_max_lat
                    min_lon, max_lon = new_min_lon, new_max_lon
                    continue
            remaining.append(s)

        unassigned = remaining
        clusters.append(
            {
                "cluster_index": len(clusters) + 1,
                "school_count": len(members),
                "swlat": round(min_lat - 0.0034, 6),
                "swlng": round(min_lon - 0.0038, 6),
                "nelat": round(max_lat + 0.0034, 6),
                "nelng": round(max_lon + 0.0038, 6),
            }
        )

    return clusters


def fetch_json_with_retry(url: str) -> dict[str, Any]:
    """Fetch JSON from iNaturalist v1 API with strict pacing and 429/network backoff."""
    last_err: Exception | None = None
    for attempt in range(len(RETRY_BACKOFFS_SEC) + 1):
        if attempt > 0:
            wait_s = RETRY_BACKOFFS_SEC[attempt - 1]
            print(
                f"  [retry {attempt}/{len(RETRY_BACKOFFS_SEC)}] sleeping {wait_s}s before retry...",
                flush=True,
            )
            time.sleep(wait_s)

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            last_err = e
            print(f"  [HTTP {e.code}] on {url}", flush=True)
            if e.code not in (429, 500, 502, 503, 504) and attempt >= len(RETRY_BACKOFFS_SEC):
                raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
            last_err = e
            print(f"  [Network/Parse error] {type(e).__name__}: {e}", flush=True)

    raise RuntimeError(f"Failed to fetch {url} after retries: {last_err}")


def extract_coords(obs: dict[str, Any]) -> tuple[float, float] | None:
    """Extract (lat, lon) from observation geojson or location string."""
    geojson = obs.get("geojson")
    if isinstance(geojson, dict):
        coords = geojson.get("coordinates")
        if isinstance(coords, list) and len(coords) >= 2:
            try:
                lon = float(coords[0])
                lat = float(coords[1])
                return (lat, lon)
            except (TypeError, ValueError):
                pass

    loc = obs.get("location")
    if isinstance(loc, str) and "," in loc:
        parts = loc.split(",")
        if len(parts) >= 2:
            try:
                return (float(parts[0].strip()), float(parts[1].strip()))
            except (TypeError, ValueError):
                pass
    return None


def passes_quality_filter(obs: dict[str, Any]) -> bool:
    """
    CRITICAL QUALITY FILTER:
    Discard obscured/private or coarse-accuracy (>250m) observations.
    """
    if obs.get("obscured") is True:
        return False
    if obs.get("geoprivacy") in ("obscured", "private"):
        return False
    if obs.get("taxon_geoprivacy") in ("obscured", "private"):
        return False
    pos_acc = obs.get("positional_accuracy")
    if pos_acc is not None:
        try:
            if float(pos_acc) > 250.0:
                return False
        except (TypeError, ValueError):
            pass
    return True


def is_academic_weekday(date_str: str) -> bool:
    """True if observed_on falls in Jan-May or Aug-Dec on Monday-Friday."""
    if not date_str or len(date_str) < 10:
        return False
    try:
        dt = datetime.date.fromisoformat(date_str[:10])
    except ValueError:
        return False
    in_academic_months = (1 <= dt.month <= 5) or (8 <= dt.month <= 12)
    is_weekday = dt.weekday() < 5  # 0=Mon .. 4=Fri
    return in_academic_months and is_weekday


def classify_usage_tier(campus_obs_220m: int, bioblitz_burst_days: int) -> str:
    """Assign school usage tier according to project specification."""
    if campus_obs_220m >= 25 or bioblitz_burst_days >= 1:
        return "Active Classroom / BioBlitz Hub"
    if 5 <= campus_obs_220m < 25:
        return "Emerging Campus Usage"
    if 1 <= campus_obs_220m < 5:
        return "Incidental / Early (1-4 obs)"
    return "Zero Observations (Untapped)"


def main() -> None:
    if not INPUT_PATH.exists():
        print(f"ERROR: Missing input directory file: {INPUT_PATH}", file=sys.stderr)
        sys.exit(1)

    with INPUT_PATH.open("r", encoding="utf-8") as f:
        all_schools: list[dict[str, Any]] = json.load(f)

    shard_schools = [s for s in all_schools if s.get("county") == "Cameron"]
    print(
        f"Loaded {len(all_schools)} total RGV schools; selected {len(shard_schools)} in Cameron County.",
        flush=True,
    )

    clusters = build_spatial_clusters(shard_schools)
    print(f"Constructed {len(clusters)} spatial cluster bounding boxes.", flush=True)

    # Ephemeral Zero-PII mapping: maps upstream integer user.id -> transient session counter.
    # Raw user.id, user.login, and user.name are NEVER stored in obs_by_id or written anywhere.
    _ephemeral_observer_tokens: dict[int, int] = {}
    next_anon_token = 1

    obs_by_id: dict[int, dict[str, Any]] = {}
    total_api_calls = 0
    raw_seen = 0
    filtered_out = 0

    for cluster in clusters:
        c_idx = cluster["cluster_index"]
        page = 1
        while page <= MAX_PAGES_PER_BOX:
            if total_api_calls > 0:
                time.sleep(REQUEST_DELAY_SEC)

            params = urllib.parse.urlencode(
                {
                    "swlat": cluster["swlat"],
                    "swlng": cluster["swlng"],
                    "nelat": cluster["nelat"],
                    "nelng": cluster["nelng"],
                    "verifiable": "true",
                    "per_page": PER_PAGE,
                    "page": page,
                }
            )
            url = f"{INAT_OBS_ENDPOINT}?{params}"
            payload = fetch_json_with_retry(url)
            total_api_calls += 1

            total_results = int(payload.get("total_results") or 0)
            results = payload.get("results") or []
            raw_seen += len(results)

            kept_this_page = 0
            for obs in results:
                obs_id = obs.get("id")
                if obs_id is None or obs_id in obs_by_id:
                    continue

                if not passes_quality_filter(obs):
                    filtered_out += 1
                    continue

                coords = extract_coords(obs)
                if coords is None:
                    filtered_out += 1
                    continue

                # Zero-PII: convert observer id immediately to transient local token
                user_obj = obs.get("user")
                anon_token: int | None = None
                if isinstance(user_obj, dict) and user_obj.get("id") is not None:
                    raw_uid = int(user_obj["id"])
                    anon_token = _ephemeral_observer_tokens.get(raw_uid)
                    if anon_token is None:
                        anon_token = next_anon_token
                        _ephemeral_observer_tokens[raw_uid] = anon_token
                        next_anon_token += 1

                taxon = obs.get("taxon") if isinstance(obs.get("taxon"), dict) else {}
                observed_on = obs.get("observed_on") or ""
                if isinstance(observed_on, str) and len(observed_on) >= 10:
                    observed_on = observed_on[:10]
                else:
                    observed_on = ""

                obs_by_id[int(obs_id)] = {
                    "lat": coords[0],
                    "lon": coords[1],
                    "quality_grade": obs.get("quality_grade") or "",
                    "observed_on": observed_on,
                    "taxon_name": taxon.get("name") or "",
                    "common_name": taxon.get("preferred_common_name") or taxon.get("name") or "",
                    "iconic_taxon": taxon.get("iconic_taxon_name") or "Other",
                    "anon_observer_token": anon_token,
                }
                kept_this_page += 1

            if page == 1 or total_results > PER_PAGE:
                print(
                    f"Cluster {c_idx:02d}/{len(clusters)} ({cluster['school_count']} schools) "
                    f"p.{page}: total={total_results}, got={len(results)}, "
                    f"new_pinpoint={kept_this_page}, dedup_pool={len(obs_by_id)}",
                    flush=True,
                )

            if total_results <= page * PER_PAGE or len(results) == 0:
                break
            page += 1

    # Clear ephemeral mapping immediately so raw IDs no longer exist even in local dict keys
    _ephemeral_observer_tokens.clear()

    print(
        f"\nCompleted harvesting in {total_api_calls} API calls. "
        f"Deduplicated pinpoint observations: {len(obs_by_id)} (discarded obscured/coarse: {filtered_out}).",
        flush=True,
    )

    # Pre-extract all 625 school coordinates for fast nearest-school checks
    all_school_coords = [(float(s["lat"]), float(s["lon"])) for s in all_schools]
    obs_list = list(obs_by_id.values())

    # Precompute min distance across ALL 625 RGV schools for observations near any school
    obs_min_dist_625: list[float] = []
    for o in obs_list:
        olat = o["lat"]
        olon = o["lon"]
        min_d = float("inf")
        for slat, slon in all_school_coords:
            # Quick degree prefilter (~550m) before exact Haversine
            if abs(olat - slat) <= 0.0055 and abs(olon - slon) <= 0.0060:
                d = haversine_m(olat, olon, slat, slon)
                if d < min_d:
                    min_d = d
        obs_min_dist_625.append(min_d)

    enriched_schools: list[dict[str, Any]] = []
    for s in shard_schools:
        slat = float(s["lat"])
        slon = float(s["lon"])

        campus_obs: list[dict[str, Any]] = []
        strict_nearest_220m = 0
        walkshed_350m = 0

        for idx, o in enumerate(obs_list):
            # Degree bounding prefilter (~450m) before exact Haversine
            if abs(o["lat"] - slat) > 0.0042 or abs(o["lon"] - slon) > 0.0046:
                continue
            dist_m = haversine_m(slat, slon, o["lat"], o["lon"])
            if dist_m <= 350.0:
                walkshed_350m += 1
                if dist_m <= 220.0:
                    campus_obs.append(o)
                    if dist_m <= obs_min_dist_625[idx] + 60.0:
                        strict_nearest_220m += 1

        campus_count = len(campus_obs)
        research_grade = sum(1 for o in campus_obs if o["quality_grade"] == "research")

        species_set = {o["taxon_name"] for o in campus_obs if o["taxon_name"]}
        observer_tokens = {
            o["anon_observer_token"]
            for o in campus_obs
            if o["anon_observer_token"] is not None
        }

        academic_obs = sum(1 for o in campus_obs if is_academic_weekday(o["observed_on"]))

        date_counts: Counter[str] = Counter(
            o["observed_on"] for o in campus_obs if o["observed_on"]
        )
        bioblitz_burst_days = sum(1 for c in date_counts.values() if c >= 5)
        max_single_day_obs = max(date_counts.values(), default=0)

        active_years = sorted({int(d[:4]) for d in date_counts.keys() if len(d) >= 4 and d[:4].isdigit()})
        latest_obs_date = max(date_counts.keys(), default="")

        iconic_counts: dict[str, int] = {k: 0 for k in ICONIC_TAXA_KEYS}
        species_counter: Counter[str] = Counter()
        species_meta: dict[str, tuple[str, str]] = {}

        for o in campus_obs:
            ic = o["iconic_taxon"]
            if ic in iconic_counts and ic != "Other":
                iconic_counts[ic] += 1
            else:
                iconic_counts["Other"] += 1

            sci = o["taxon_name"]
            if sci:
                species_counter[sci] += 1
                if sci not in species_meta:
                    iconic_label = ic if ic in iconic_counts else "Other"
                    species_meta[sci] = (o["common_name"] or sci, iconic_label)

        top_species = [
            {
                "common_name": species_meta[sci][0],
                "scientific_name": sci,
                "iconic_taxon": species_meta[sci][1],
                "count": cnt,
            }
            for sci, cnt in sorted(species_counter.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
        ]

        usage_tier = classify_usage_tier(campus_count, bioblitz_burst_days)

        record = dict(s)
        record.update(
            {
                "shard": "shard3_cameron",
                "campus_obs_220m": campus_count,
                "strict_nearest_obs_220m": strict_nearest_220m,
                "walkshed_obs_350m": walkshed_350m,
                "research_grade_obs": research_grade,
                "species_count": len(species_set),
                "unique_observers": len(observer_tokens),
                "academic_season_obs": academic_obs,
                "bioblitz_burst_days": bioblitz_burst_days,
                "max_single_day_obs": max_single_day_obs,
                "active_years": active_years,
                "latest_obs_date": latest_obs_date,
                "usage_tier": usage_tier,
                "iconic_counts": iconic_counts,
                "top_species": top_species,
                "inat_campus_url": (
                    f"https://www.inaturalist.org/observations?lat={s['lat']}&lng={s['lon']}"
                    f"&radius=0.25&verifiable=true"
                ),
            }
        )
        enriched_schools.append(record)

    for o in obs_list:
        o.pop("anon_observer_token", None)

    enriched_schools.sort(
        key=lambda r: (
            -r["campus_obs_220m"],
            -r["walkshed_obs_350m"],
            -r["species_count"],
            r["name"],
        )
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(enriched_schools, f, indent=2)

    tier_summary = Counter(r["usage_tier"] for r in enriched_schools)
    print("\nSaved enriched Cameron County dataset:", OUTPUT_PATH, flush=True)
    print("Usage tier breakdown:", dict(tier_summary), flush=True)


if __name__ == "__main__":
    main()
