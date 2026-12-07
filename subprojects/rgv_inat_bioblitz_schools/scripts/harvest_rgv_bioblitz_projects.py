#!/usr/bin/env python3
"""
Zero-PII iNaturalist RGV BioBlitz & K-12 / University Citizen Science Harvester
===============================================================================
Discovers, filters, and harvests aggregate project statistics for genuine
4-County Rio Grande Valley (Hidalgo, Cameron, Willacy, Starr) BioBlitzes,
City Nature Challenges, K-12 School / Science Club projects, UTRGV / University
courses & collections, Nature Center / Park BioBlitzes, and Regional Ecological /
Freeze / Taxon studies.

STRICT GLOBAL RULE 1 (ZERO-PII COMPLIANCE):
- NEVER reads, prints, or stores `user.login`, `user.name`, `admins`, student
  names, or email addresses.
- Strips `admins`, `user`, `users`, `user_ids`, and `members` immediately in
  memory upon parsing `/v1/projects` JSON responses.
- Immediately discards `results` arrays from `/v1/observations` and
  `/v1/observations/observers`, reading ONLY the integer `total_results`.
- Strips `attribution` from taxon photos and scrubs HTML, emails, URLs,
  instructor names, and `@handles` from project descriptions.
- Paces requests gently at `time.sleep(1.5)` and backs off `time.sleep(8)` on
  HTTP 429.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_BASE = "https://api.inaturalist.org/v1"
USER_AGENT = "UTRGV-TTFS-CoolSchools-RGVBioBlitzResearch/1.0 (Zero-PII Aggregate Harvester)"
REQUEST_DELAY_SEC = 1.5
RETRY_429_SEC = 8.0

# Verified iNaturalist place IDs for the 4 RGV Counties
RGV_COUNTY_PLACE_IDS = {
    817: "Hidalgo County, TX",
    1553: "Cameron County, TX",
    910: "Willacy County, TX",
    2991: "Starr County, TX",
}

# Tight 4-County Rio Grande Valley bounding box (excludes Corpus Christi / North Padre)
RGV_LAT_MIN, RGV_LAT_MAX = 25.80, 26.90
RGV_LON_MIN, RGV_LON_MAX = -99.45, -97.05

PII_PROJECT_KEYS = (
    "admins",
    "user",
    "users",
    "user_id",
    "user_ids",
    "members",
    "project_users",
)

# Personal yard / family trip / birthday / person-named / unbounded shell titles to exclude
PERSONAL_OR_NOISE_TITLE_RE = re.compile(
    r"(\bmy\s+(back\s*yard|yard|garden|house|property|patch)\b|"
    r"[A-Za-z]+'s\s+(back\s*yard|yard|garden|patch|house|property|acre|lot|ranchito|20\d\d\s+family\s+trip|trip)\b|"
    r"\bfamily\s+trip\b|\bbirthday\b|\bbee-o\s+blitz\s+bash\b|\bpersonal\b|"
    r"\bcat\s+house\b|\bcheeky\s+garden\b|\bdavid\s+sarkozi\b|\(duplicate\)|"
    r"\[[A-Z][a-z]+\]|\brio\s+grande\s+valley\s+trip\b|\bventikas\b|"
    r"\butrgv_biologists\b|"
    r"\btest\s+project\b|\bdelete\s+me\b|\btemporary\s+project\b)",
    re.IGNORECASE,
)

# Explicit non-RGV false-positive geographies (Scotland, New Mexico, Central TX, Corpus Christi, etc.)
FALSE_POSITIVE_RE = re.compile(
    r"(\bedinburgh\b|\bscotland\b|\bmidlothian\b|\blothian\b|\bfirth\s+of\s+forth\b|"
    r"\bunited\s+kingdom\b|\buk\b|\bnew\s+mexico\b|\bhidalgo\s+county,\s*nm\b|"
    r"\banimas\b|\bpeloncillo\b|\blordsburg\b|\bbootheel\b|"
    r"\bpennsylvania\b|\bsinnemahoning\b|\bcameron\s+county,\s*pa\b|\bcameron\s+parish\b|"
    r"\bfriesland\b|\bnederland\b|\bnetherlands\b|\bwaddenzee\b|"
    r"\bargentina\b|\bbuenos\s+aires\b|\bcorrientes\b|\buruguay\b|\bsoriano\b|\bcosta\s+rica\b|"
    r"\bcalifornia\b|\bsan\s+diego\b|\bmission\s+trails\b|\bmission\s+viejo\b|"
    r"\bsanta\s+barbara\b|\bsan\s+francisco\b|\bmarin\b|\bfremont\b|"
    r"\boregon\b|\btennessee\b|\bvirginia\b|\bindiana\b|\billinois\b|\bnorth\s+dakota\b|"
    r"\bbrooklyn\b|\bnew\s+york\b|\bflorida\b|\bnorth\s+carolina\b|\bbrunswick\s+county\b|"
    r"\baustralia\b|\bcanada\b|\bcolombia\b|\bchile\b|"
    r"\bround\s+rock\b|\bacc\s+biol\b|\baustin\b|\bphil\s+hardberger\b|\bgcsna\b|"
    r"\blaurel\s+mountain\b|\bguadalupe\s+river\b|\bbracken\b|\bsan\s+marcos\b|\bcosm\b|"
    r"\bseabourne\s+creek\b|\bnorth\s+padre\s+island\b|\bpadre\s+island\s+national\s+seashore\b|"
    r"\b2016\s+national\s+parks\s+bioblitz\s*-\s*padre\s+island\b)",
    re.IGNORECASE,
)

# Strong 4-County RGV textual anchors
STRONG_RGV_TEXT_RE = re.compile(
    r"(\brio\s+grande\s+valley\b|\blrgv\b|\brgv\b|\brgvbf\b|\butrgv\b|\butpa\b|"
    r"\bsouth\s+texas\s+college\b|\bstc\s+environmental\s+biology\b|\bpsja\b|"
    r"\bquinta\s+mazatl[aá]n\b|\bestero\s+llano\b|\bsabal\s+palm\b|"
    r"\blaguna\s+atascosa\b|\bsanta\s+ana\s+national\s+wildlife\b|\bbentsen\b|"
    r"\bsal\s+del\s+rey\b|\bsouth\s+padre\b|\blaguna\s+madre\b|\bboca\s+chica\b|"
    r"\bresaca\s+de\s+la\s+palma\b|\bresaca\s+restoration\b|\btamaulipan\b|\banzalduas\b|"
    r"\bfalcon\s+state\s+park\b|\bnational\s+butterfly\s+center\b|"
    r"\bmcallen\b|\bmchi\b|\bharlingen\b|\bweslaco\b|\bedinburg\b|\bbrownsville\b|"
    r"\blos\s+fresnos\b|\bsan\s+benito\b|\bpharr\b|\braymondville\b|"
    r"\brio\s+grande\s+city\b|\broma,\s*(tx|texas)\b|\blaguna\s+vista\b|\bport\s+isabel\b|"
    r"\bdonna\s+(isd|high|north|tx|texas)\b|\bdonna,\s*(tx|texas)\b|"
    r"\bmercedes\s+(isd|high|tx|texas)\b|\bmercedes,\s*(tx|texas)\b|"
    r"\bmission\s+(cisd|isd|high|seagles|tx|texas)\b|\bmission,\s*(tx|texas)\b|"
    r"\bhidalgo\s+county,\s*(tx|texas)\b|\bcameron\s+county,\s*(tx|texas)\b|"
    r"\bwillacy\s+county\b|\bstarr\s+county\b)",
    re.IGNORECASE,
)


class RateLimitedZeroPIIClient:
    """HTTP client enforcing gentle pacing, 429 retry, and immediate PII stripping."""

    def __init__(self, delay_sec: float = REQUEST_DELAY_SEC) -> None:
        self.delay_sec = delay_sec
        self._last_call_ts = 0.0

    def _pace(self) -> None:
        elapsed = time.monotonic() - self._last_call_ts
        if self._last_call_ts > 0 and elapsed < self.delay_sec:
            time.sleep(self.delay_sec - elapsed)

    def fetch_raw_json(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        query = urllib.parse.urlencode(params, doseq=True)
        url = f"{API_BASE}{path}?{query}" if query else f"{API_BASE}{path}"
        for attempt in range(4):
            self._pace()
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=25) as resp:
                    self._last_call_ts = time.monotonic()
                    raw = resp.read().decode("utf-8")
                    return json.loads(raw)
            except urllib.error.HTTPError as exc:
                self._last_call_ts = time.monotonic()
                if exc.code == 429:
                    time.sleep(RETRY_429_SEC * (attempt + 1))
                    continue
                if exc.code >= 500 and attempt < 3:
                    time.sleep(4.0 * (attempt + 1))
                    continue
                raise
            except (urllib.error.URLError, TimeoutError):
                self._last_call_ts = time.monotonic()
                if attempt < 3:
                    time.sleep(4.0 * (attempt + 1))
                    continue
                raise
        return {}

    def _sanitize_project_item(self, item: dict[str, Any]) -> dict[str, Any]:
        for key in PII_PROJECT_KEYS:
            item.pop(key, None)
        place_ids: set[int] = {
            int(pid)
            for pid in (item.get("place_ids") or [])
            if isinstance(pid, int) or (isinstance(pid, str) and pid.isdigit())
        }
        rules = item.get("project_observation_rules") or []
        has_user_rule = False
        for r in rules:
            if isinstance(r, dict):
                r.pop("user", None)
                if "user" in str(r.get("operator", "")).lower():
                    has_user_rule = True
                if r.get("operand_type") == "Place" and isinstance(r.get("operand_id"), int):
                    place_ids.add(int(r["operand_id"]))
        return {
            "id": item.get("id"),
            "slug": str(item.get("slug") or item.get("id") or ""),
            "title": str(item.get("title") or "").strip(),
            "description_raw_cleaned": clean_description(str(item.get("description") or "")),
            "project_type": str(item.get("project_type") or "collection"),
            "place_ids": sorted(place_ids),
            "latitude": _to_float(item.get("latitude")),
            "longitude": _to_float(item.get("longitude")),
            "has_user_only_rule": has_user_rule,
        }

    def search_projects_sanitized(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        """Query /v1/projects and immediately strip all user/admin/member fields in memory."""
        data = self.fetch_raw_json("/projects", params)
        return [
            self._sanitize_project_item(item)
            for item in data.get("results", [])
            if isinstance(item, dict)
        ]

    def fetch_projects_by_ids_sanitized(self, project_ids: list[int]) -> list[dict[str, Any]]:
        """Fetch specific project IDs via /v1/projects/<ids> with immediate Zero-PII stripping."""
        if not project_ids:
            return []
        joined = ",".join(str(i) for i in project_ids)
        data = self.fetch_raw_json(f"/projects/{joined}", {})
        return [
            self._sanitize_project_item(item)
            for item in data.get("results", [])
            if isinstance(item, dict)
        ]

    def fetch_observation_total(self, project_id: int) -> int:
        """Fetch ONLY integer total_results from /v1/observations; discard results immediately."""
        data = self.fetch_raw_json("/observations", {"project_id": project_id, "per_page": 1})
        data.pop("results", None)
        return int(data.get("total_results") or 0)

    def fetch_anonymous_observer_count(self, project_id: int) -> int:
        """Fetch ONLY integer total_results from /v1/observations/observers; NEVER read results."""
        data = self.fetch_raw_json("/observations/observers", {"project_id": project_id, "per_page": 1})
        data.pop("results", None)
        return int(data.get("total_results") or 0)

    def fetch_species_summary(self, project_id: int) -> tuple[int, list[dict[str, Any]]]:
        """Fetch total_species and top 5 species with attribution stripped from photos."""
        data = self.fetch_raw_json(
            "/observations/species_counts",
            {"project_id": project_id, "per_page": 6},
        )
        total_species = int(data.get("total_results") or 0)
        top_species: list[dict[str, Any]] = []
        for row in (data.get("results") or [])[:5]:
            if not isinstance(row, dict):
                continue
            taxon = row.get("taxon") or {}
            photo = taxon.get("default_photo") or {}
            photo.pop("attribution", None)
            photo.pop("native_username", None)
            photo.pop("native_realname", None)
            photo_url = photo.get("medium_url") or photo.get("square_url") or None
            if isinstance(photo_url, str) and "/people/" in photo_url:
                photo_url = None
            sci_name = str(taxon.get("name") or "Unknown Taxon").strip()
            common_name = str(
                taxon.get("preferred_common_name")
                or taxon.get("english_common_name")
                or sci_name
            ).strip()
            top_species.append(
                {
                    "common_name": common_name,
                    "scientific_name": sci_name,
                    "count": int(row.get("count") or 0),
                    "photo_url": photo_url,
                }
            )
        return total_species, top_species


def _to_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        return round(float(val), 6)
    except (TypeError, ValueError):
        return None


def clean_description(raw_text: str, max_len: int = 300) -> str:
    """Strip HTML, emails, @handles, profile links, phone numbers, and instructor/contact names."""
    if not raw_text:
        return ""
    text = html.unescape(raw_text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^\)]+)\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"www\.\S+", " ", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", " ", text)
    text = re.sub(r"@[A-Za-z0-9_.-]+", " ", text)
    text = re.sub(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b", " ", text)
    # Scrub honorific + personal name patterns (e.g., "with Mr. ...", "Dr. ...", "Contact: ...")
    text = re.sub(
        r"(?i)\b(with\s+(?:mr|mrs|ms|dr|prof)\.?|(?:mr|mrs|ms|dr|prof)\.|"
        r"contact|created\s+by|managed\s+by|organized\s+by|instructor|professor|teacher)\s*:?\s*"
        r"[A-Z][a-z]+(?:'s)?(?:\s+[A-Z][a-z]+(?:'s)?){0,2}",
        " ",
        text,
    )
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        cut = text[:max_len].rsplit(" ", 1)[0].rstrip(".,;:- ")
        text = f"{cut}..."
    return text


def build_discovery_queries() -> list[tuple[str, dict[str, Any]]]:
    """Construct comprehensive RGV discovery queries per research specification."""
    queries: list[tuple[str, dict[str, Any]]] = []

    # 1. Exact 4-County RGV place_id sweeps
    for pid, label in RGV_COUNTY_PLACE_IDS.items():
        queries.append((f"place:{label}", {"place_id": pid, "per_page": 100}))

    # 2. Coordinate radial sweeps centered on Mid-Valley (Donna/Mercedes/Weslaco, radius=120km)
    geo_base = {"lat": 26.18, "lng": -98.05, "radius": 120, "per_page": 100}
    queries.append(("geo:rgv_120km", dict(geo_base)))
    for kw in ("BioBlitz", "High School", "ISD", "Academy", "Pollinator BioBlitz", "School", "UTRGV"):
        q_params = dict(geo_base)
        q_params["q"] = kw
        q_params["per_page"] = 50
        queries.append((f"geo_kw:{kw}", q_params))

    # 3. City Nature Challenge Lower Rio Grande Valley (general + explicit years 2019-2026)
    queries.append(
        (
            "kw:CNC LRGV all",
            {"q": "City Nature Challenge Lower Rio Grande Valley", "per_page": 50},
        )
    )
    for yr in range(2019, 2027):
        queries.append(
            (
                f"kw:CNC LRGV {yr}",
                {"q": f"City Nature Challenge {yr} Lower Rio Grande Valley", "per_page": 20},
            )
        )

    # 4. Regional, municipal, university, school district, refuge, and ecological keywords
    keywords = [
        "Rio Grande Valley",
        "Lower Rio Grande Valley",
        "RGV",
        "UTRGV",
        "STC Biology",
        "PSJA",
        "Harlingen",
        "Brownsville",
        "McAllen",
        "Weslaco",
        "Edinburg",
        "Mission",
        "Donna",
        "Mercedes",
        "South Padre",
        "Quinta Mazatlan",
        "Estero Llano",
        "Sabal Palm",
        "Resaca",
        "Tamaulipan",
        "Starr County",
        "Cameron County",
        "Willacy",
        "Hidalgo County Texas",
        "Pollinator BioBlitz Texas",
        "Laguna Atascosa",
        "Santa Ana Wildlife",
        "Bentsen",
        "Los Fresnos",
    ]
    for kw in keywords:
        queries.append((f"kw:{kw}", {"q": kw, "per_page": 50}))

    return queries


def is_genuine_rgv_project(proj: dict[str, Any]) -> bool:
    """Filter strictly to genuine 4-County RGV / South Texas projects; reject false positives."""
    title = proj.get("title") or ""
    desc = proj.get("description_raw_cleaned") or ""
    slug = proj.get("slug") or ""
    combined = f"{title} {desc} {slug}"

    if PERSONAL_OR_NOISE_TITLE_RE.search(title):
        return False

    if re.search(r"\b(from\s+my\s+yard|in\s+a\s+personal\s+garden|observations\s+made\s+by\s+me)\b", desc, re.IGNORECASE):
        return False

    # Keep ONLY the flagship 2025 TPWD Texas Pollinator BioBlitz as statewide pollinator benchmark
    if re.search(r"texas\s+pollinator\s+bioblitz", title, re.IGNORECASE):
        return title.strip().lower() == "2025 texas pollinator bioblitz"

    if FALSE_POSITIVE_RE.search(combined):
        return False

    lat = proj.get("latitude")
    lon = proj.get("longitude")
    place_ids = set(proj.get("place_ids") or [])

    in_rgv_county_place = bool(place_ids.intersection(RGV_COUNTY_PLACE_IDS.keys()))
    in_rgv_bbox = (
        lat is not None
        and lon is not None
        and RGV_LAT_MIN <= lat <= RGV_LAT_MAX
        and RGV_LON_MIN <= lon <= RGV_LON_MAX
    )
    outside_rgv_coords = (
        lat is not None
        and lon is not None
        and not (25.80 <= lat <= 26.95 and -99.50 <= lon <= -97.00)
    )

    if outside_rgv_coords and not in_rgv_county_place:
        return False

    has_strong_rgv_text = bool(STRONG_RGV_TEXT_RE.search(combined))
    return bool(in_rgv_county_place or in_rgv_bbox or has_strong_rgv_text)


def classify_project(proj: dict[str, Any]) -> str:
    """Assign one of the 5 canonical categories."""
    title = proj.get("title") or ""
    desc = proj.get("description_raw_cleaned") or ""
    combined = f"{title} {desc}"

    if re.search(r"city\s+nature\s+challenge", title, re.IGNORECASE):
        return "City Nature Challenge"

    if re.search(
        r"(\butrgv\b|\butpa\b|\buniversity\s+of\s+texas\s+rio\s+grande\b|"
        r"\bsouth\s+texas\s+college\b|\bstc\s+environmental\s+biology\b|\btexas\s+southmost\b)",
        combined,
        re.IGNORECASE,
    ):
        return "University / UTRGV"

    if re.search(
        r"(\bhigh\s+school|\bmiddle\s+school|\belementary|\bisd\b|\bcisd\b|\bpsja\b|"
        r"\bharlingen\s+south\b|\bmchi\b|\bmission\s+seagles\b|\blos\s+fresnos\s+nature\s+club\b|"
        r"\badvanced\s+biology\s+2021\s+in\s+south\s+padre\b|\bscience\s+club\b|\bap\s+science\b)",
        combined,
        re.IGNORECASE,
    ):
        return "K-12 School / Science Club"

    if re.search(
        r"(\bfreeze\b|\bwinter\s+storm\b|\bmortalit|\blepidoptera\b|\bspiders\b|\barachnids\b|"
        r"\bred-crowned\s+parrot\b|\bgray\s+hawks\b|\bgreen\s+jays?\b|\bmonarchs?\b|"
        r"\bmilkweeds?\b|\bauchenorrhyncha\b|\brobber\s+flies\b|\bbrown\s+pelicans\b|"
        r"\bplants?\s+of\s+the\s+lower\s+rio\s+grande\b|\bbutterflies\s+of\s+the\s+lrgv\b|"
        r"\bbirds\s+of\s+the\s+lrgv\b|\binvasives\s+of\s+the\s+lower\s+rio\s+grande\b|"
        r"\bbees\s+of\s+the\s+rio\s+grande\b|\bmoths\s+of\s+the\s+lower\s+rio\s+grande\b|"
        r"\bmoths\s+of\s+estero\b|\btamaulipan\s+thorn\b|\bbiological\s+interactions\b)",
        title,
        re.IGNORECASE,
    ):
        return "Taxon / Freeze / Ecological Study"

    return "Nature Center / Park BioBlitz"


# Curated priority boosts so the 38-40 selected projects cover all major RGV venues & schools
HIGH_SIGNAL_TITLES_RE = re.compile(
    r"(city\s+nature\s+challenge\s+20(19|20|21|22|23|24|25|26)|"
    r"city\s+of\s+edinburg\s+bioblitz|"
    r"harlingen\s+south|psja|los\s+fresnos\s+nature\s+club|mission\s+seagles|mchi\s+aquadogs|"
    r"edinburg\s+wetlands/\s*municipal\s+ponds|advanced\s+biology\s+2021|"
    r"utrgv|stc\s+environmental\s+biology|"
    r"quinta\s+mazatlan\s+wildlife|estero\s+llano\s+grande\s+state\s+park,\s*tpwd|"
    r"rgvbf\s+bioblitz\s+at\s+estero\s+llano|estero\s+llano\s+grande\s+inaturalist\s+workshop|"
    r"south\s+padre\s+island\s+birding|edinburg\s+scenic\s+wetlands\s+&\s+world\s+birding|"
    r"santa\s+ana\s+national\s+wildlife|bentsen\s*-\s*rio\s+grande\s+valley\s+state\s+park,\s*tpwd|"
    r"resaca\s+de\s+la\s+palma\s+state\s+park|laguna\s+atascosa\s+national\s+wildlife|"
    r"falcon\s+state\s+park|mcallen\s+nature\s+center|lake\s+harlingen|"
    r"wildlife\s+at\s+resaca\s+restoration|refuge\s+wetland\s+pollinators|mega\s+moth\s+mission|"
    r"2025\s+texas\s+pollinator\s+bioblitz|"
    r"rgv\s+2021\s+freeze\s+impact|rgv\s+freeze\s+2021|red-crowned\s+parrot|gray\s+hawks|"
    r"monarchs\s+and\s+native\s+milkweeds|invasives\s+of\s+the\s+lower\s+rio\s+grande|"
    r"plants\s+of\s+the\s+lower\s+rio\s+grande|butterflies\s+of\s+the\s+lrgv|"
    r"bees\s+of\s+the\s+rio\s+grande|moths\s+of\s+the\s+lower\s+rio\s+grande|green\s+jays\s+in\s+mcallen)",
    re.IGNORECASE,
)


def score_project_priority(proj: dict[str, Any], category: str) -> int:
    title = proj.get("title") or ""
    score = 0
    if HIGH_SIGNAL_TITLES_RE.search(title):
        score += 100
    if category in ("K-12 School / Science Club", "University / UTRGV"):
        score += 50
    elif category == "City Nature Challenge":
        score += 45
        if "2018" in title:
            score -= 25  # prioritize 2019-2026 per spec
    elif category == "Nature Center / Park BioBlitz":
        score += 35
    else:
        score += 30
    if "bioblitz" in title.lower():
        score += 15
    if re.search(
        r"(quinta\s+mazatlan\s+wildlife|estero\s+llano\s+grande\s+state\s+park,\s*tpwd|"
        r"resaca\s+de\s+la\s+palma|bentsen\s*-\s*rio\s+grande|santa\s+ana\s+national|"
        r"laguna\s+atascosa|south\s+padre\s+island\s+birding|harlingen\s+south\s+gear\s+up)",
        title,
        re.IGNORECASE,
    ):
        score += 30
    return score


def assert_zero_pii(payload_str: str) -> None:
    """Final safety gate: fail hard if any email, /people/ link, or forbidden key appears."""
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", payload_str):
        raise ValueError("ZERO-PII GATE FAILED: Email pattern detected in output JSON!")
    if "inaturalist.org/people/" in payload_str:
        raise ValueError("ZERO-PII GATE FAILED: iNaturalist /people/ profile URL detected!")
    for forbidden_key in ('"user_login"', '"login"', '"admins"', '"user_id"', '"email"'):
        if forbidden_key in payload_str:
            raise ValueError(f"ZERO-PII GATE FAILED: Forbidden key {forbidden_key} detected!")


def finalize_candidates(raw_projects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id: dict[int, dict[str, Any]] = {}
    for p in raw_projects:
        pid = p.get("id")
        if isinstance(pid, int) and pid not in by_id:
            # Re-apply description scrubber in case loaded from earlier cache
            p["description_raw_cleaned"] = clean_description(p.get("description_raw_cleaned") or "")
            by_id[pid] = p

    genuine: list[dict[str, Any]] = []
    for pid, proj in by_id.items():
        if is_genuine_rgv_project(proj):
            cat = classify_project(proj)
            proj["category"] = cat
            proj["priority_score"] = score_project_priority(proj, cat)
            genuine.append(proj)

    genuine.sort(key=lambda x: (-x["priority_score"], x["id"]))
    return genuine


def discover_candidates(client: RateLimitedZeroPIIClient) -> list[dict[str, Any]]:
    queries = build_discovery_queries()
    collected: list[dict[str, Any]] = []

    print(f"[Discovery] Running {len(queries)} paced iNaturalist project queries (1.5s interval)...")
    for idx, (tag, params) in enumerate(queries, start=1):
        results = client.search_projects_sanitized(params)
        collected.extend(results)
        if idx % 10 == 0 or idx == len(queries):
            print(f"  [{idx}/{len(queries)}] raw project rows fetched: {len(collected)}")

    genuine = finalize_candidates(collected)
    print(f"[Discovery] Filtered to {len(genuine)} genuine RGV / South Texas projects.")
    return genuine


def select_balanced_cohort(candidates: list[dict[str, Any]], fetch_limit: int = 45) -> list[dict[str, Any]]:
    """Select balanced top candidates across all 5 categories for live stats harvesting."""
    quotas = {
        "City Nature Challenge": 9,
        "K-12 School / Science Club": 10,
        "University / UTRGV": 8,
        "Nature Center / Park BioBlitz": 11,
        "Taxon / Freeze / Ecological Study": 8,
    }
    selected: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    counts = {k: 0 for k in quotas}

    for c in candidates:
        cat = c["category"]
        if counts.get(cat, 0) < quotas.get(cat, 8) and len(selected) < fetch_limit:
            selected.append(c)
            seen_ids.add(c["id"])
            counts[cat] = counts.get(cat, 0) + 1

    for c in candidates:
        if len(selected) >= fetch_limit:
            break
        if c["id"] not in seen_ids:
            selected.append(c)
            seen_ids.add(c["id"])

    return selected


def main() -> int:
    parser = argparse.ArgumentParser(description="Harvest Zero-PII RGV BioBlitz & School iNaturalist Projects")
    parser.add_argument(
        "--output",
        default="subprojects/rgv_inat_bioblitz_schools/data/rgv_bioblitz_projects.json",
        help="Output JSON path",
    )
    parser.add_argument(
        "--max-projects",
        type=int,
        default=40,
        help="Maximum verified active projects to retain in final output (target 25-40)",
    )
    parser.add_argument(
        "--discover-cache",
        default="",
        help="Optional path to read/write sanitized zero-PII discovery candidates JSON",
    )
    parser.add_argument(
        "--discover-only",
        action="store_true",
        help="Run only discovery + filtering without 3-endpoint stats harvest",
    )
    args = parser.parse_args()

    client = RateLimitedZeroPIIClient(delay_sec=REQUEST_DELAY_SEC)

    cache_path = pathlib.Path(args.discover_cache) if args.discover_cache else None
    if cache_path and cache_path.exists() and not args.discover_only:
        print(f"[Discovery] Loading & re-filtering sanitized candidates from {cache_path}")
        cached_raw = json.loads(cache_path.read_text(encoding="utf-8"))
        # Supplement with PSJA High Schools' BioBliz (33481) & STC Environmental Biology (214758)
        cached_ids = {c.get("id") for c in cached_raw}
        supplement_ids = [pid for pid in (33481, 214758) if pid not in cached_ids]
        if supplement_ids:
            cached_raw.extend(client.fetch_projects_by_ids_sanitized(supplement_ids))
        candidates = finalize_candidates(cached_raw)
    else:
        candidates = discover_candidates(client)
        if cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_str = json.dumps(candidates, indent=2, ensure_ascii=False)
            assert_zero_pii(cache_str)
            cache_path.write_text(cache_str, encoding="utf-8")

    if args.discover_only:
        by_cat: dict[str, int] = {}
        for c in candidates:
            by_cat[c["category"]] = by_cat.get(c["category"], 0) + 1
        print("[Discovery Summary by Category]", json.dumps(by_cat, indent=2))
        for c in candidates:
            print(f"  - [{c['category']}] id={c['id']} | {c['title']} (score={c['priority_score']})")
        return 0

    # Fetch slightly above max_projects (up to 45) so any 0-observation shells can be pruned cleanly
    cohort = select_balanced_cohort(candidates, fetch_limit=min(args.max_projects + 6, 46))
    print(f"[Harvest] Fetching aggregate stats for {len(cohort)} verified RGV projects (3 paced calls each)...")

    harvested_projects: list[dict[str, Any]] = []
    for idx, proj in enumerate(cohort, start=1):
        pid = int(proj["id"])
        slug = proj.get("slug") or str(pid)
        if "@" in slug:
            slug = str(pid)

        total_obs = client.fetch_observation_total(pid)
        total_species, top_species = client.fetch_species_summary(pid)
        anon_participants = client.fetch_anonymous_observer_count(pid)

        record = {
            "project_id": pid,
            "slug": slug,
            "title": proj["title"],
            "category": proj["category"],
            "project_type": proj.get("project_type") or "collection",
            "description_clean": proj.get("description_raw_cleaned") or "",
            "total_observations": total_obs,
            "total_species": total_species,
            "anonymous_participant_count": anon_participants,
            "top_species": top_species,
            "project_url": f"https://www.inaturalist.org/projects/{slug}",
            "latitude": proj.get("latitude"),
            "longitude": proj.get("longitude"),
            "rgv_county_places": [
                RGV_COUNTY_PLACE_IDS[p]
                for p in (proj.get("place_ids") or [])
                if p in RGV_COUNTY_PLACE_IDS
            ],
        }
        harvested_projects.append(record)
        print(
            f"  [{idx}/{len(cohort)}] {record['title']} -> "
            f"obs={total_obs:,}, spp={total_species:,}, participants={anon_participants:,}"
        )

    # Filter out 0-observation inactive shells and misconfigured >300k unbounded projects
    active = [p for p in harvested_projects if 0 < p["total_observations"] <= 300_000]
    if len(active) >= 28:
        harvested_projects = active

    # Cap to args.max_projects while preserving all active K-12 & UTRGV & CNC projects
    if len(harvested_projects) > args.max_projects:
        protected_cats = {"K-12 School / Science Club", "University / UTRGV", "City Nature Challenge"}
        protected = [p for p in harvested_projects if p["category"] in protected_cats]
        others = sorted(
            [p for p in harvested_projects if p["category"] not in protected_cats],
            key=lambda p: (-p["total_observations"], -p["total_species"]),
        )
        remaining_slots = max(0, args.max_projects - len(protected))
        harvested_projects = protected + others[:remaining_slots]

    harvested_projects.sort(
        key=lambda p: (-p["total_observations"], -p["total_species"], p["project_id"])
    )

    cat_counts: dict[str, int] = {}
    for p in harvested_projects:
        cat_counts[p["category"]] = cat_counts.get(p["category"], 0) + 1

    output_payload = {
        "metadata": {
            "title": "Rio Grande Valley (4-County) iNaturalist BioBlitz, Citizen Science & School Projects Directory",
            "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "region": "4-County Lower Rio Grande Valley, Texas (Hidalgo, Cameron, Willacy, Starr)",
            "zero_pii_compliance": {
                "coppa_ferpa_compliant": True,
                "individual_usernames_stored": False,
                "admins_and_members_stripped_in_memory": True,
                "participant_metric": "Aggregate integer total_results from /v1/observations/observers?per_page=1 only",
            },
            "total_projects": len(harvested_projects),
            "category_counts": cat_counts,
            "aggregate_observations_sum": sum(p["total_observations"] for p in harvested_projects),
            "max_single_project_species": max((p["total_species"] for p in harvested_projects), default=0),
        },
        "projects": harvested_projects,
    }

    out_str = json.dumps(output_payload, indent=2, ensure_ascii=False)
    assert_zero_pii(out_str)

    out_path = pathlib.Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_str + "\n", encoding="utf-8")
    print(f"[Success] Wrote {len(harvested_projects)} Zero-PII RGV projects to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
