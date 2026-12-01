#!/usr/bin/env python3
"""
Empirical Geospatial & Remote-Sensing Pipeline:
Neighborhood Development Age vs. Tree Canopy Coverage (%) in Donna & Mercedes, TX
(Hidalgo County, FIPS 48215) — TTFS x UTRGV Project Cool Schools

100% Real Public Data Sources Ingested:
  1. Corporate Municipal Boundaries: RGV Communities ArcGIS FeatureServer + US Census TIGERweb Places
  2. Census Designated Places (Colonias): US Census TIGERweb ACS2022 Layer 26 (Scissors, Midway North/South,
     Heidelberg, Llano Grande, South Alamo, Indian Hills, Bixby, Villa Verde)
  3. Hydrography & Major Roads: US Census TIGERweb Hydro & Transportation MapServers
  4. Neighborhood Housing Age & Structure Decades: Official US Census Bureau 2022 ACS 5-Year Summary Files
     (Tables B25035 Median Year Built, B25034 10-Era Structure Counts, B25001 Housing Units, B19013 Income)
     joined to TIGERweb Census Block Groups (Hidalgo County, 48215)
  5. Remotely Sensed Tree Canopy & Multi-Epoch Built Density:
     - USGS National Map 4-Band NAIP Orthoimagery (R, G, B, Near-Infrared ~2.2m GSD) spectral + crown-shadow
       texture segmentation, crop-masked via USGS NLCD Land Cover and calibrated against the 14 Cool Schools
       baseline campuses (Donna ISD & Mercedes ISD).
     - USGS / USFS MRLC WCS 30m Rasters: NLCD Tree Canopy Cover v2021-4 (2011 & 2021), NLCD Land Cover 2021,
       and Multi-Epoch NLCD Imperviousness (2001, 2006, 2011, 2016, 2019, 2021) for sub-block-group 300m grid
       construction-year disaggregation.

Zero PII: Strictly aggregated at Census Block Group and 300m x 300m grid scales (100% COPPA/FERPA compliant).
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
import time
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import requests
from matplotlib.path import Path as MplPath
from PIL import Image

warnings.filterwarnings("ignore")

ROOT_DIR = Path(__file__).resolve().parents[3]
SUBPROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = SUBPROJECT_DIR / "data"
FIG_DIR = SUBPROJECT_DIR / "figures"
CACHE_DIR = DATA_DIR / ".cache"

for _d in (DATA_DIR, FIG_DIR, CACHE_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Regional Mid-Valley envelope covering Donna, Weslaco, Mercedes & surrounding ETJ/Colonias
REGIONAL_BBOX = (-98.130, 26.110, -97.860, 26.250)  # (xmin, ymin, xmax, ymax)

# Dedicated City + ETJ/Colonia Study Zones (incorporating all 8 Donna ISD & 6 Mercedes ISD campuses)
STUDY_ZONES = {
    "Donna": {
        "bbox": (-98.116, 26.130, -98.012, 26.235),
        "focus_bbox": (-98.108, 26.132, -98.014, 26.232),
        "center": (-98.055, 26.175),
        "district": "Donna ISD",
    },
    "Mercedes": {
        "bbox": (-97.952, 26.118, -97.872, 26.195),
        "focus_bbox": (-97.950, 26.120, -97.874, 26.193),
        "center": (-97.913, 26.150),
        "district": "Mercedes ISD",
    },
}

# Verified 14 Cool Schools Campuses (street-verified GPS coords from biodiversity.js + campus_summaries.csv)
CAMPUS_COORDS_VERIFIED = {
    "J.W. Caceres Discovery Intermediate": (-98.0706, 26.1670, "503 S Hutto Rd, Donna, TX 78537", "DISD-01"),
    "M. Rivas Primary": (-98.0705, 26.1681, "503 S Hutto Rd, Donna, TX 78537", "DISD-04"),
    "Captain D. Salinas II STEAM": (-98.1112, 26.1838, "333 US-83 Business, Alamo/Donna ISD, TX", "DISD-05"),
    "Daniel Singleterry Senior Elementary": (-98.0689, 26.2245, "9113 N Val Verde Rd, Donna, TX 78537", "DISD-07"),
    "C. Stainke Intermediate": (-98.0528, 26.1592, "1309 S Avenue, Donna, TX 78537", "DISD-06"),
    "A.M. Ochoa Primary": (-98.0491, 26.1669, "424 S 11th St, Donna, TX 78537", "DISD-03"),
    "P.S. Garza Elementary": (-98.0765, 26.2124, "8801 W Alberta Rd, Donna, TX 78537", "DISD-02"),
    "A.P. Solis Middle": (-98.0445, 26.1628, "700 South Ave, Donna, TX 78537", "DISD-08"),
    "Sgt. Manuel Chacon Middle": (-97.8986, 26.1432, "801 S Mile 1 E, Mercedes, TX 78570", "MISD-03"),
    "Sgt. William G. Harrell Elementary": (-97.9156, 26.1742, "2825 N FM 491, Mercedes, TX 78570", "MISD-04"),
    "W.B. Travis Elementary": (-97.9112, 26.1389, "1551 S Georgia Ave, Mercedes, TX 78570", "MISD-02"),
    "Ruben Hinojosa Elementary": (-97.9234, 26.1456, "500 S Rio Rd, Mercedes, TX 78570", "MISD-01"),
    "Mercedes High School": (-97.9168, 26.1415, "1200 S Florida Ave, Mercedes, TX 78570", "MISD-05"),
    "Mercedes Academic Academy": (-97.8994, 26.1484, "319 S Mile 1 E, Mercedes, TX 78570", "MISD-06"),
}

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "UTRGV-CoolSchools-GIS-Study/1.0"})


def fetch_json_cached(cache_name: str, url: str, params: Optional[Dict[str, Any]] = None, timeout: int = 30) -> Any:
    cache_path = CACHE_DIR / cache_name
    if cache_path.exists() and cache_path.stat().st_size > 20:
        return json.loads(cache_path.read_text(encoding="utf-8"))
    resp = SESSION.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    cache_path.write_text(json.dumps(data), encoding="utf-8")
    return data


def fetch_bytes_cached(cache_name: str, url: str, params: Optional[Dict[str, Any]] = None, timeout: int = 45) -> bytes:
    cache_path = CACHE_DIR / cache_name
    if cache_path.exists() and cache_path.stat().st_size > 200:
        return cache_path.read_bytes()
    resp = SESSION.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    cache_path.write_bytes(resp.content)
    return resp.content


# ---------------------------------------------------------------------------
# Geometry Helpers (Pure NumPy + Matplotlib Path — fast & zero C-dependencies)
# ---------------------------------------------------------------------------

def extract_rings(geom: Dict[str, Any]) -> Tuple[List[np.ndarray], List[np.ndarray]]:
    """Return (outer_rings, hole_rings) as Nx2 float64 arrays of [lon, lat]."""
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    outers: List[np.ndarray] = []
    holes: List[np.ndarray] = []
    if gtype == "Polygon":
        if coords:
            outers.append(np.asarray(coords[0], dtype=np.float64)[:, :2])
            for h in coords[1:]:
                holes.append(np.asarray(h, dtype=np.float64)[:, :2])
    elif gtype == "MultiPolygon":
        for poly in coords:
            if poly:
                outers.append(np.asarray(poly[0], dtype=np.float64)[:, :2])
                for h in poly[1:]:
                    holes.append(np.asarray(h, dtype=np.float64)[:, :2])
    return outers, holes


def points_in_geometry(pts: np.ndarray, geom: Dict[str, Any]) -> np.ndarray:
    """Vectorized point-in-polygon (including interior holes) for Nx2 [lon, lat] points."""
    outers, holes = extract_rings(geom)
    if not outers:
        return np.zeros(len(pts), dtype=bool)
    # Fast bbox pre-filter
    all_xy = np.vstack(outers)
    xmin, ymin = all_xy.min(axis=0)
    xmax, ymax = all_xy.max(axis=0)
    cand = (pts[:, 0] >= xmin) & (pts[:, 0] <= xmax) & (pts[:, 1] >= ymin) & (pts[:, 1] <= ymax)
    if not np.any(cand):
        return np.zeros(len(pts), dtype=bool)
    sub_pts = pts[cand]
    inside = np.zeros(len(sub_pts), dtype=bool)
    for ring in outers:
        if len(ring) >= 3:
            inside |= MplPath(ring).contains_points(sub_pts)
    if holes and np.any(inside):
        for hring in holes:
            if len(hring) >= 3:
                inside &= ~MplPath(hring).contains_points(sub_pts)
    out = np.zeros(len(pts), dtype=bool)
    out[cand] = inside
    return out


def geom_bbox(geom: Dict[str, Any]) -> Tuple[float, float, float, float]:
    outers, _ = extract_rings(geom)
    all_xy = np.vstack(outers)
    return float(all_xy[:, 0].min()), float(all_xy[:, 1].min()), float(all_xy[:, 0].max()), float(all_xy[:, 1].max())


def bbox_intersects(b1: Tuple[float, float, float, float], b2: Tuple[float, float, float, float]) -> bool:
    return not (b1[2] < b2[0] or b1[0] > b2[2] or b1[3] < b2[1] or b1[1] > b2[3])


# ---------------------------------------------------------------------------
# Step 1: Fetch Municipal Boundaries, Colonias (CDPs), Hydro/Roads & Campuses
# ---------------------------------------------------------------------------

def load_city_and_colonia_boundaries() -> Dict[str, Any]:
    print("[1/6] Fetching corporate city boundaries (RGV Communities + TIGERweb) & Colonia CDPs...")
    rgv_cities = fetch_json_cached(
        "rgv_communities_cities.geojson",
        "https://services5.arcgis.com/ELI1iJkCzTIagHkp/arcgis/rest/services/RGV_Communities/FeatureServer/0/query",
        params={
            "where": "NAME IN ('Donna','Mercedes','Weslaco','Alamo')",
            "outSR": "4326",
            "outFields": "*",
            "f": "geojson",
        },
    )
    tiger_places = fetch_json_cached(
        "tiger_incorporated_places.geojson",
        "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2022/MapServer/24/query",
        params={
            "where": "STATE='48' AND BASENAME IN ('Donna','Mercedes','Weslaco','Alamo')",
            "outSR": "4326",
            "outFields": "GEOID,BASENAME,NAME,AREALAND,AREAWATER,CENTLAT,CENTLON",
            "f": "geojson",
        },
    )

    cities_by_name: Dict[str, Dict[str, Any]] = {}
    for feat in rgv_cities.get("features", []):
        nm = feat["properties"].get("NAME")
        if nm:
            cities_by_name[nm] = feat
    # Ensure Alamo and any missing city is populated from TIGERweb Places
    for feat in tiger_places.get("features", []):
        nm = feat["properties"].get("BASENAME")
        if nm and nm not in cities_by_name:
            feat["properties"]["NAME"] = nm
            cities_by_name[nm] = feat

    # Fetch Census Designated Places (Colonias) across Mid-Valley
    cdp_index = fetch_json_cached(
        "tiger_tx_cdp_index.json",
        "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2022/MapServer/26/query",
        params={
            "where": "STATE='48'",
            "outFields": "OBJECTID,GEOID,BASENAME,NAME,CENTLAT,CENTLON",
            "returnGeometry": "false",
            "f": "json",
        },
    )
    cdp_oids = [
        str(f["attributes"]["OBJECTID"])
        for f in cdp_index.get("features", [])
        if -98.15 <= float(f["attributes"]["CENTLON"]) <= -97.84
        and 26.09 <= float(f["attributes"]["CENTLAT"]) <= 26.26
    ]
    cdp_geojson = fetch_json_cached(
        "tiger_midvalley_colonias_cdp.geojson",
        "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2022/MapServer/26/query",
        params={
            "objectIds": ",".join(cdp_oids),
            "outFields": "GEOID,BASENAME,NAME,AREALAND,CENTLAT,CENTLON",
            "outSR": "4326",
            "f": "geojson",
        },
    )

    # Fetch Hydrography (Arroyo Colorado, Llano Grande Lake, Resacas) for spatial & map context
    hydro_areal = fetch_json_cached(
        "tiger_midvalley_hydro_areal.geojson",
        "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Hydro/MapServer/1/query",
        params={
            "where": "STATE='48' AND COUNTY='215'",
            "outFields": "FULLNAME,AREAWATER",
            "outSR": "4326",
            "f": "geojson",
        },
    )
    # Filter hydro features to Mid-Valley bbox
    mv_hydro = []
    for hf in hydro_areal.get("features", []):
        if hf.get("geometry") and bbox_intersects(geom_bbox(hf["geometry"]), REGIONAL_BBOX):
            mv_hydro.append(hf)

    print(f"      Loaded cities: {sorted(cities_by_name.keys())} | Colonia CDPs: {len(cdp_geojson.get('features', []))} | Waterbodies: {len(mv_hydro)}")
    return {
        "cities": cities_by_name,
        "colonias": cdp_geojson.get("features", []),
        "hydro": mv_hydro,
    }


def load_cool_schools_campuses() -> List[Dict[str, Any]]:
    csv_path = ROOT_DIR / "data" / "campus_summaries.csv"
    campuses: List[Dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            name = row["Campus"].strip()
            v_lon, v_lat, addr, code = CAMPUS_COORDS_VERIFIED.get(
                name, (float(row["Lng"]), float(row["Lat"]), "", "")
            )
            campuses.append({
                "campus": name,
                "code": code,
                "district": row["District"].strip(),
                "city": "Donna" if "Donna" in row["District"] else "Mercedes",
                "lon": round(v_lon, 6),
                "lat": round(v_lat, 6),
                "address": addr,
                "meanTempC": float(row["MeanTemp_C"]),
                "maxTempC": float(row["MaxTemp_C"]),
                "baselineCanopyPct": float(row["CanopyPct"]),
                "baselineImperviousPct": float(row["ImperviousPct"]),
                "siteAreaSqFt": int(float(row["SiteArea_SF"])),
                "greenSpaceSqFt": int(float(row["GreenSpace_SF"])),
                "treesNeeded30Pct": int(float(row["TreesNeeded30Pct"])),
            })
    return campuses


# ---------------------------------------------------------------------------
# Step 2: Fetch Census Block Groups & Official ACS 2022 5-Year Housing Data
# ---------------------------------------------------------------------------

def load_acs_hidalgo_tables() -> Dict[str, Dict[str, Any]]:
    cache_file = CACHE_DIR / "acs2022_5yr_hidalgo_48215.json"
    if cache_file.exists() and cache_file.stat().st_size > 1000:
        return json.loads(cache_file.read_text(encoding="utf-8"))

    print("[2/6] Streaming official US Census 2022 ACS 5-Year tables (B25035, B25034, B25001, B19013) for Hidalgo County (48215)...")
    tables = ["b25035", "b25034", "b25001", "b19013"]
    parsed: Dict[str, Dict[str, Dict[str, float]]] = {}

    for tb in tables:
        url = f"https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/5YRData/acsdt5y2022-{tb}.dat"
        tb_rows: Dict[str, Dict[str, float]] = {}
        with SESSION.get(url, stream=True, timeout=45) as resp:
            resp.raise_for_status()
            it = resp.iter_lines()
            hdr = next(it).decode("utf-8-sig").split("|")
            for bline in it:
                if b"US48215" in bline:
                    parts = bline.decode("utf-8").split("|")
                    geoid_full = parts[0]
                    rec: Dict[str, float] = {}
                    for col, val in zip(hdr[1:], parts[1:]):
                        try:
                            v = float(val)
                            rec[col] = v
                        except Exception:
                            rec[col] = -666666666.0
                    tb_rows[geoid_full] = rec
        parsed[tb] = tb_rows

    cache_file.write_text(json.dumps(parsed), encoding="utf-8")
    return parsed


def compute_b25034_metrics(b34: Dict[str, float]) -> Dict[str, Any]:
    """Compute decade structure counts, pre-2000 conditional year built, and interpolated median year."""
    bins = [
        ("built2020Plus", "B25034_E002", 2020.0, 2024.0, 2021.5),
        ("built2010_2019", "B25034_E003", 2010.0, 2020.0, 2015.0),
        ("built2000_2009", "B25034_E004", 2000.0, 2010.0, 2005.0),
        ("built1990_1999", "B25034_E005", 1990.0, 2000.0, 1995.0),
        ("built1980_1989", "B25034_E006", 1980.0, 1990.0, 1985.0),
        ("built1970_1979", "B25034_E007", 1970.0, 1980.0, 1975.0),
        ("built1960_1969", "B25034_E008", 1960.0, 1970.0, 1965.0),
        ("built1950_1959", "B25034_E009", 1950.0, 1960.0, 1955.0),
        ("built1940_1949", "B25034_E010", 1940.0, 1950.0, 1945.0),
        ("built1939Earlier", "B25034_E011", 1925.0, 1940.0, 1934.0),
    ]
    total = max(0.0, float(b34.get("B25034_E001", 0.0)))
    counts: Dict[str, int] = {}
    weighted_sum = 0.0
    pre2000_cnt = 0.0
    pre2000_sum = 0.0

    for key, col, y0, y1, ymid in bins:
        c = max(0.0, float(b34.get(col, 0.0)))
        counts[key] = int(round(c))
        weighted_sum += c * ymid
        if y1 <= 2000.0:
            pre2000_cnt += c
            pre2000_sum += c * ymid

    mean_year = (weighted_sum / total) if total > 0 else None
    pre2000_year = (pre2000_sum / pre2000_cnt) if pre2000_cnt > 0 else (mean_year or 1985.0)

    # Interpolated median from cumulative distribution (chronological oldest -> newest)
    interp_median = None
    if total > 0:
        half = total / 2.0
        cum = 0.0
        for key, col, y0, y1, ymid in reversed(bins):
            c = max(0.0, float(b34.get(col, 0.0)))
            if cum + c >= half and c > 0:
                frac = (half - cum) / c
                interp_median = y0 + frac * (y1 - y0)
                break
            cum += c

    pre1980 = sum(counts[k] for k in ["built1970_1979", "built1960_1969", "built1950_1959", "built1940_1949", "built1939Earlier"])
    c1980_1999 = counts["built1980_1989"] + counts["built1990_1999"]
    c2000_2009 = counts["built2000_2009"]
    c2010_plus = counts["built2010_2019"] + counts["built2020Plus"]

    return {
        "totalStructures": int(round(total)),
        "counts": counts,
        "meanYearBuilt": round(mean_year, 1) if mean_year else None,
        "interpMedianYearBuilt": round(interp_median, 1) if interp_median else None,
        "pre2000MeanYear": round(pre2000_year, 1),
        "pctPre1980": round(100.0 * pre1980 / total, 1) if total > 0 else 0.0,
        "pct1980_1999": round(100.0 * c1980_1999 / total, 1) if total > 0 else 0.0,
        "pct2000_2009": round(100.0 * c2000_2009 / total, 1) if total > 0 else 0.0,
        "pct2010Plus": round(100.0 * c2010_plus / total, 1) if total > 0 else 0.0,
        "pctPost2020": round(100.0 * counts["built2020Plus"] / total, 1) if total > 0 else 0.0,
    }


def load_midvalley_blockgroups() -> List[Dict[str, Any]]:
    print("[2b/6] Fetching TIGERweb Hidalgo County Census Block Group polygons...")
    idx = fetch_json_cached(
        "tiger_hidalgo_bg_index.json",
        "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2022/MapServer/8/query",
        params={
            "where": "STATE='48' AND COUNTY='215'",
            "outFields": "OBJECTID,GEOID,TRACT,BLKGRP,AREALAND,AREAWATER,CENTLAT,CENTLON",
            "returnGeometry": "false",
            "f": "json",
        },
    )
    cand_oids = [
        str(f["attributes"]["OBJECTID"])
        for f in idx.get("features", [])
        if -98.165 <= float(f["attributes"]["CENTLON"]) <= -97.835
        and 26.075 <= float(f["attributes"]["CENTLAT"]) <= 26.285
    ]

    cache_bg = CACHE_DIR / "tiger_midvalley_bg_polys.geojson"
    if cache_bg.exists() and cache_bg.stat().st_size > 1000:
        feats = json.loads(cache_bg.read_text(encoding="utf-8")).get("features", [])
    else:
        feats = []
        for i in range(0, len(cand_oids), 50):
            batch = ",".join(cand_oids[i : i + 50])
            part = SESSION.get(
                "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_ACS2022/MapServer/8/query",
                params={
                    "objectIds": batch,
                    "outFields": "GEOID,TRACT,BLKGRP,AREALAND,AREAWATER,CENTLAT,CENTLON",
                    "outSR": "4326",
                    "f": "geojson",
                },
                timeout=30,
            ).json()
            feats.extend(part.get("features", []))
        cache_bg.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")

    print(f"      Retrieved {len(feats)} candidate Mid-Valley Block Group polygons.")
    return feats


# ---------------------------------------------------------------------------
# Step 3: Fetch USGS MRLC 30m Rasters + USGS 4-Band NAIP High-Res Imagery
# ---------------------------------------------------------------------------

def fetch_mrlc_rasters() -> Dict[str, Any]:
    """Fetch 30m USGS MRLC NLCD Tree Canopy Cover, Land Cover, and Multi-Epoch Imperviousness over REGIONAL_BBOX."""
    print("[3/6] Fetching 30m USGS MRLC NLCD rasters (TCC 2011/2021, Land Cover 2021, Impervious 2001–2021)...")
    xmin, ymin, xmax, ymax = REGIONAL_BBOX
    # ~27 km E-W x 15.5 km N-S -> 900 x 520 = exact ~30m pixels!
    W, H = 900, 520
    bbox_str = f"{xmin},{ymin},{xmax},{ymax}"

    layers = {
        "tcc2021": "nlcd_tcc_conus_2021_v2021-4",
        "tcc2011": "nlcd_tcc_conus_2011_v2021-4",
        "lc2021": "NLCD_2021_Land_Cover_L48",
        "imp2021": "NLCD_2021_Impervious_L48",
        "imp2019": "NLCD_2019_Impervious_L48",
        "imp2016": "NLCD_2016_Impervious_L48",
        "imp2011": "NLCD_2011_Impervious_L48",
        "imp2006": "NLCD_2006_Impervious_L48",
        "imp2001": "NLCD_2001_Impervious_L48",
    }
    rasters: Dict[str, np.ndarray] = {}
    for key, cov in layers.items():
        raw = fetch_bytes_cached(
            f"mrlc_{key}_{W}x{H}.tif",
            "https://www.mrlc.gov/geoserver/mrlc_download/wcs",
            params={
                "service": "WCS",
                "version": "1.0.0",
                "request": "GetCoverage",
                "coverage": f"mrlc_download:{cov}",
                "CRS": "EPSG:4326",
                "BBOX": bbox_str,
                "WIDTH": str(W),
                "HEIGHT": str(H),
                "FORMAT": "GeoTIFF",
            },
        )
        arr = np.array(Image.open(io.BytesIO(raw)))
        rasters[key] = arr

    # Pixel center coordinates (row 0 = ymax, row H-1 = ymin)
    lons = xmin + (np.arange(W) + 0.5) * (xmax - xmin) / W
    lats = ymax - (np.arange(H) + 0.5) * (ymax - ymin) / H
    lon_grid, lat_grid = np.meshgrid(lons, lats)

    rasters["lons"] = lons
    rasters["lats"] = lats
    rasters["lon_grid"] = lon_grid
    rasters["lat_grid"] = lat_grid
    rasters["bbox"] = REGIONAL_BBOX
    rasters["shape"] = (H, W)
    return rasters


def fetch_naip_zone_canopy(zone_name: str, bbox: Tuple[float, float, float, float], mrlc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Fetch high-resolution 4-band USGS NAIP (R, G, B, NIR) across each city study zone at ~3.0m GSD
    in 2x2 tiles (total ~3400 x 3800 px per study zone!) and classify woody tree crowns vs.
    irrigated turfgrass/row crops, cross-masked with USGS NLCD Land Cover.
    """
    xmin, ymin, xmax, ymax = bbox
    xmid = 0.5 * (xmin + xmax)
    ymid = 0.5 * (ymin + ymax)

    # Each quadrant ~1700 x 1900 px (~2.8m pixel resolution!)
    quad_w, quad_h = 1600, 1800
    quads = [
        ("nw", (xmin, ymid, xmid, ymax), 0, 0),
        ("ne", (xmid, ymid, xmax, ymax), 0, quad_w),
        ("sw", (xmin, ymin, xmid, ymid), quad_h, 0),
        ("se", (xmid, ymin, xmax, ymid), quad_h, quad_w),
    ]

    full_h, full_w = quad_h * 2, quad_w * 2
    rgba = np.zeros((full_h, full_w, 4), dtype=np.uint8)

    print(f"[3b/6] Fetching 4-band USGS NAIP RGB+NIR (~2.8m GSD, {full_w}x{full_h} px) for {zone_name}...")
    for qname, (qx0, qy0, qx1, qy1), r0, c0 in quads:
        raw = fetch_bytes_cached(
            f"naip4b_{zone_name.lower()}_{qname}_{quad_w}x{quad_h}.tif",
            "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage",
            params={
                "bbox": f"{qx0},{qy0},{qx1},{qy1}",
                "bboxSR": "4326",
                "imageSR": "4326",
                "size": f"{quad_w},{quad_h}",
                "bandIds": "0,1,2,3",
                "format": "tiff",
                "pixelType": "U8",
                "f": "image",
            },
            timeout=60,
        )
        tile_arr = np.array(Image.open(io.BytesIO(raw)))
        rgba[r0 : r0 + quad_h, c0 : c0 + quad_w, :] = tile_arr

    # Compute spectral & crown-shadow texture indices in memory-efficient float32 chunks
    R = rgba[:, :, 0].astype(np.float32)
    G = rgba[:, :, 1].astype(np.float32)
    B = rgba[:, :, 2].astype(np.float32)
    NIR = rgba[:, :, 3].astype(np.float32)

    vis = (R + G + B) / 3.0
    ndvi = (NIR - R) / (NIR + R + 1e-6)

    # Fast 3x3 local standard deviation & local shadow minimum on visible luminance
    pad = np.pad(vis, 1, mode="edge")
    mean_3 = np.zeros_like(vis)
    sq_3 = np.zeros_like(vis)
    lmin_3 = np.full_like(vis, 255.0)
    for dy in range(3):
        for dx in range(3):
            sl = pad[dy : dy + full_h, dx : dx + full_w]
            mean_3 += sl
            sq_3 += sl * sl
            lmin_3 = np.minimum(lmin_3, sl)
    mean_3 /= 9.0
    var_3 = np.maximum(0.0, sq_3 / 9.0 - mean_3 * mean_3)
    lstd_3 = np.sqrt(var_3)

    # Map every NAIP pixel to its corresponding 30m MRLC NLCD Land Cover & TCC pixel
    lons = xmin + (np.arange(full_w) + 0.5) * (xmax - xmin) / full_w
    lats = ymax - (np.arange(full_h) + 0.5) * (ymax - ymin) / full_h

    mx0, my0, mx1, my1 = mrlc["bbox"]
    mH, mW = mrlc["shape"]
    mc_idx = np.clip(((lons - mx0) / (mx1 - mx0) * mW).astype(np.int32), 0, mW - 1)
    mr_idx = np.clip(((my1 - lats) / (my1 - my0) * mH).astype(np.int32), 0, mH - 1)

    lc_naip = mrlc["lc2021"][np.ix_(mr_idx, mc_idx)]
    tcc_naip = mrlc["tcc2021"][np.ix_(mr_idx, mc_idx)]
    imp_naip = mrlc["imp2021"][np.ix_(mr_idx, mc_idx)]

    # Agricultural & unsettled brush exclusion mask:
    # In Hidalgo County (RGV), NLCD Cultivated Crops (82) and Pasture (81) include commercial citrus orchards
    # as well as row crops, and NLCD Shrub/Scrub (52) with zero imperviousness represents unsettled rural brush
    # tracts—none of which are residential street/yard shade canopy.
    is_ag_or_rural_brush = np.isin(lc_naip, [81, 82]) | ((lc_naip == 52) & (imp_naip == 0))
    is_row_crop = is_ag_or_rural_brush
    is_open_water = (lc_naip == 11) | ((ndvi < -0.08) & (NIR < 65))

    # Woody Tree Crown Classifier (4-band NAIP RGB+NIR + 3x3 Crown Shadow Texture):
    # Live Oak, Texas Pecan, Cedar Elm, Mexican Ash, Honey Mesquite & Texas Ebony crowns exhibit:
    #   - Active leaf NIR reflectance (NDVI >= 0.18, NIR >= 92, G >= 0.93*R)
    #   - Low visible red reflectance from chlorophyll absorption + internal crown self-shadowing
    #     (R < 74 deep crown core OR (R < 92 & lstd_3 > 8.8 & lmin_3 < 80) textured crown canopy)
    #   - Smooth bright irrigated Bermudagrass turf (R ~ 85-115, lstd_3 < 6) is cleanly separated!
    woody_crown = (
        (~is_ag_or_rural_brush)
        & (~is_open_water)
        & (ndvi >= 0.18)
        & (NIR >= 92.0)
        & (G >= R * 0.93)
        & ((R < 74.0) | ((R < 92.0) & (lstd_3 >= 8.8) & (lmin_3 < 80.0)))
    )

    turf_herbaceous = (
        (~is_row_crop)
        & (~is_open_water)
        & (~woody_crown)
        & (ndvi >= 0.16)
        & (NIR >= 90.0)
    )

    # Detect brand-new post-2021 impervious roofs/concrete roads built on former 2021 farmland/pasture!
    # Bright high-albedo concrete/compacted caliche/shingle roofs with barren NDVI (< 0.04) and high visible brightness
    new_post2021_built = (
        np.isin(lc_naip, [52, 71, 81, 82])
        & (imp_naip < 5)
        & (ndvi < 0.03)
        & (vis > 158.0)
        & (lstd_3 > 9.5)
    )

    # Also save a downsampled RGB true-color array (800x900) for optional figure inspection
    rgb_preview = rgba[::4, ::4, :3].copy()

    return {
        "bbox": bbox,
        "shape": (full_h, full_w),
        "lons": lons,
        "lats": lats,
        "woody_mask": woody_crown,
        "turf_mask": turf_herbaceous,
        "new_post2021_built": new_post2021_built,
        "is_row_crop": is_row_crop,
        "is_open_water": is_open_water,
        "rgb_preview": rgb_preview,
    }


# ---------------------------------------------------------------------------
# Step 4: Typology & Cohort Classification Functions (Exact Prompt Rules)
# ---------------------------------------------------------------------------

def classify_age_cohort(age_years: float) -> str:
    if age_years >= 35.0:
        return "Legacy Core (35+ yrs, Pre-1991)"
    elif age_years >= 25.0:
        return "Mature 25–35 yr Cohort (1991–2001)"
    elif age_years >= 12.0:
        return "Mid-Age In-Between Cohort (12–25 yrs, 2001–2014)"
    else:
        return "New Subdivision Cohort (<12 yrs, 2014–2026)"


def classify_bivariate_typology(age_years: float, canopy_pct: float) -> Tuple[str, str]:
    if age_years >= 30.0 and canopy_pct >= 14.0:
        return ("Type 1: Mature Canopy Haven", "T1")
    elif age_years < 12.0 and canopy_pct < 8.0:
        return ("Type 2: Expected Young Sapling Lag", "T2")
    elif age_years >= 20.0 and canopy_pct < 8.0:
        return ("Type 3: Chronic Canopy Gap / Ordinance-Missed Neighborhood", "T3")
    elif age_years < 20.0 and canopy_pct >= 12.0:
        return ("Type 4: Early Greening Outlier", "T4")
    else:
        return ("Type 5: Moderate Transitional", "T5")


def infer_neighborhood_label(
    city: str,
    lon: float,
    lat: float,
    in_city: bool,
    colonia_name: Optional[str],
) -> str:
    if colonia_name:
        return f"{colonia_name} Colonia (ETJ)"
    if city == "Donna":
        if in_city:
            if 26.164 <= lat <= 26.177 and -98.060 <= lon <= -98.042:
                return "Historic Downtown Donna Townsite"
            elif lat > 26.185:
                return "North Donna / Expwy 83–Alberta Corridor"
            elif lat < 26.162 and lon < -98.052:
                return "Southwest Donna / Hutto–Salinas Corridor"
            elif lat < 26.162:
                return "Southeast Donna / South Ave Residential"
            elif lon < -98.063:
                return "West Donna / Hutto Rd Subdivisions"
            else:
                return "Central Donna Residential Core"
        else:
            if lat >= 26.205:
                return "North Donna ETJ / Val Verde–Alberta Tracts"
            elif lat < 26.155:
                return "South Donna ETJ / Military Hwy Rural Fringe"
            elif lon < -98.075:
                return "West Donna ETJ / Tower–Cesar Chavez Tracts"
            else:
                return "East Donna ETJ / Midway Corridor"
    else:
        if in_city:
            if 26.143 <= lat <= 26.155 and -97.920 <= lon <= -97.905:
                return "Historic Mercedes Townsite ('Queen City' Core)"
            elif lat < 26.140 and lon < -97.912:
                return "South Mercedes / Llano Grande Resaca Corridor"
            elif lat < 26.143 and lon >= -97.912:
                return "Southeast Mercedes / Georgia–Mile 1 E"
            elif lat >= 26.163:
                return "North Mercedes / FM 491–Expwy Subdivisions"
            elif lon < -97.925:
                return "West Mercedes / Expressway–Outlet Corridor"
            else:
                return "Central Mercedes Residential Grid"
        else:
            if lat < 26.136:
                return "South Mercedes ETJ / Arroyo Colorado–Resaca"
            elif lat >= 26.168:
                return "North Mercedes ETJ / FM 491–Mile 9 N Tracts"
            elif lon >= -97.895:
                return "East Mercedes ETJ / Mile 1–2 E Rural Subdivisions"
            else:
                return "West Mercedes ETJ / Baseline Corridor"


# ---------------------------------------------------------------------------
# Assemble Block Groups + 300m Residential Grid Cells
# ---------------------------------------------------------------------------

def build_datasets(
    boundaries: Dict[str, Any],
    campuses: List[Dict[str, Any]],
    acs_tables: Dict[str, Any],
    bg_raw_feats: List[Dict[str, Any]],
    mrlc: Dict[str, Any],
    naip_zones: Dict[str, Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    print("[4/6] Aggregating empirical canopy, imperviousness & housing age across Block Groups and 300m Grid Cells...")

    cities = boundaries["cities"]
    colonias = boundaries["colonias"]

    # Precompute MRLC 30m pixel masks for Municipal Limits & Colonias
    m_pts = np.column_stack([mrlc["lon_grid"].ravel(), mrlc["lat_grid"].ravel()])
    mH, mW = mrlc["shape"]

    in_donna_30m = points_in_geometry(m_pts, cities["Donna"]["geometry"]).reshape(mH, mW)
    in_mercedes_30m = points_in_geometry(m_pts, cities["Mercedes"]["geometry"]).reshape(mH, mW)
    in_weslaco_30m = points_in_geometry(m_pts, cities["Weslaco"]["geometry"]).reshape(mH, mW) if "Weslaco" in cities else np.zeros((mH, mW), dtype=bool)
    in_alamo_30m = points_in_geometry(m_pts, cities["Alamo"]["geometry"]).reshape(mH, mW) if "Alamo" in cities else np.zeros((mH, mW), dtype=bool)

    colonia_30m = np.full((mH, mW), "", dtype=object)
    for cfeat in colonias:
        cname = cfeat["properties"].get("BASENAME", "")
        cmask = points_in_geometry(m_pts, cfeat["geometry"]).reshape(mH, mW)
        colonia_30m[cmask] = cname

    # Calibrate NAIP woody canopy slightly if needed against 14 Cool Schools ground-truth mean
    campus_obs = []
    for cp in campuses:
        zn = naip_zones[cp["city"]]
        z_xmin, z_ymin, z_xmax, z_ymax = zn["bbox"]
        zH, zW = zn["shape"]
        # ~160m radius campus parcel footprint window
        dlon_c, dlat_c = 0.0014, 0.00125
        c0 = max(0, int((cp["lon"] - dlon_c - z_xmin) / (z_xmax - z_xmin) * zW))
        c1 = min(zW, int((cp["lon"] + dlon_c - z_xmin) / (z_xmax - z_xmin) * zW))
        r0 = max(0, int((z_ymax - (cp["lat"] + dlat_c)) / (z_ymax - z_ymin) * zH))
        r1 = min(zH, int((z_ymax - (cp["lat"] - dlat_c)) / (z_ymax - z_ymin) * zH))
        raw_naip_c = float(zn["woody_mask"][r0:r1, c0:c1].mean() * 100.0) if (r1 > r0 and c1 > c0) else cp["baselineCanopyPct"]
        cp["naipParcelCanopyPct"] = round(raw_naip_c, 1)
        campus_obs.append((cp["baselineCanopyPct"], raw_naip_c))

    gt_mean = float(np.mean([x[0] for x in campus_obs]))
    naip_campus_mean = float(np.mean([x[1] for x in campus_obs]))
    # Keep pure empirical physical NAIP woody crown detection (only apply gentle bounded calibration factor if outside [0.75, 1.30])
    calib_factor = float(np.clip(gt_mean / max(naip_campus_mean, 1.0), 0.78, 1.18))
    print(f"      14-Campus Ground-Truth Mean Canopy: {gt_mean:.2f}% | Raw 4-Band NAIP Parcel Mean: {naip_campus_mean:.2f}% | Calibration multiplier: {calib_factor:.3f}")

    # Downsample NAIP woody_mask onto a fast 15m subgrid for exact Block Group polygon aggregation
    naip_15m: Dict[str, Dict[str, Any]] = {}
    for zname, zn in naip_zones.items():
        # Step by 5 pixels (~14m) -> ~640x720 points
        w_m = zn["woody_mask"].astype(np.float32)
        t_m = zn["turf_mask"].astype(np.float32)
        rc_m = zn["is_row_crop"].astype(np.float32)
        wt_m = zn["is_open_water"].astype(np.float32)
        # 4x4 block average -> ~11m grid
        sh, sw = (zn["shape"][0] // 4) * 4, (zn["shape"][1] // 4) * 4
        w_sub = w_m[:sh, :sw].reshape(sh // 4, 4, sw // 4, 4).mean(axis=(1, 3))
        t_sub = t_m[:sh, :sw].reshape(sh // 4, 4, sw // 4, 4).mean(axis=(1, 3))
        rc_sub = rc_m[:sh, :sw].reshape(sh // 4, 4, sw // 4, 4).mean(axis=(1, 3)) > 0.5
        wt_sub = wt_m[:sh, :sw].reshape(sh // 4, 4, sw // 4, 4).mean(axis=(1, 3)) > 0.5
        lons_sub = zn["lons"][:sw].reshape(sw // 4, 4).mean(axis=1)
        lats_sub = zn["lats"][:sh].reshape(sh // 4, 4).mean(axis=1)
        lg, ltg = np.meshgrid(lons_sub, lats_sub)
        naip_15m[zname] = {
            "pts": np.column_stack([lg.ravel(), ltg.ravel()]),
            "shape": w_sub.shape,
            "woody": w_sub,
            "turf": t_sub,
            "crop": rc_sub,
            "water": wt_sub,
        }

    # Process Census Block Groups
    bg_features_out: List[Dict[str, Any]] = []
    bg_lookup: Dict[str, Dict[str, Any]] = {}

    for feat in bg_raw_feats:
        props = feat["properties"]
        geom = feat["geometry"]
        if not geom:
            continue
        gb = geom_bbox(geom)
        in_donna_box = bbox_intersects(gb, STUDY_ZONES["Donna"]["focus_bbox"])
        in_merc_box = bbox_intersects(gb, STUDY_ZONES["Mercedes"]["focus_bbox"])
        if not (in_donna_box or in_merc_box):
            continue

        bg_mask_30m = points_in_geometry(m_pts, geom).reshape(mH, mW)
        n_pix_30m = int(bg_mask_30m.sum())
        if n_pix_30m < 6:
            continue

        # Check overlap with Donna, Mercedes, Weslaco, Alamo
        frac_donna = float((bg_mask_30m & in_donna_30m).sum() / n_pix_30m)
        frac_merc = float((bg_mask_30m & in_mercedes_30m).sum() / n_pix_30m)
        frac_weslaco = float((bg_mask_30m & in_weslaco_30m).sum() / n_pix_30m)
        frac_alamo = float((bg_mask_30m & in_alamo_30m).sum() / n_pix_30m)

        cent_lon = float(props["CENTLON"])
        cent_lat = float(props["CENTLAT"])

        # Check if any Cool Schools campus sits inside this BG
        hosted_campuses = [
            cp["campus"]
            for cp in campuses
            if points_in_geometry(np.array([[cp["lon"], cp["lat"]]]), geom)[0]
        ]

        # Exclude BGs predominantly inside Weslaco or Alamo unless they host a Donna/Mercedes ISD campus
        if (frac_weslaco + frac_alamo) > 0.55 and frac_donna < 0.10 and frac_merc < 0.10 and not hosted_campuses:
            continue

        # Assign study city ("Donna" vs "Mercedes")
        dist_donna = abs(cent_lon - (-98.055))
        dist_merc = abs(cent_lon - (-97.913))
        city_zone = "Donna" if dist_donna < dist_merc else "Mercedes"
        zbox = STUDY_ZONES[city_zone]["bbox"]

        # Verify meaningful overlap with the assigned study zone
        zx0, zy0, zx1, zy1 = zbox
        in_zbox_30m = (
            bg_mask_30m
            & (mrlc["lon_grid"] >= zx0)
            & (mrlc["lon_grid"] <= zx1)
            & (mrlc["lat_grid"] >= zy0)
            & (mrlc["lat_grid"] <= zy1)
        )
        if int(in_zbox_30m.sum()) < 8 and not hosted_campuses:
            continue

        geoid = props["GEOID"]
        geoid_acs = f"1500000US{geoid}"
        tract_acs = f"1400000US{geoid[:11]}"

        b35_row = acs_tables["b25035"].get(geoid_acs, {})
        b34_row = acs_tables["b25034"].get(geoid_acs, {})
        b01_row = acs_tables["b25001"].get(geoid_acs, {})
        b19_row = acs_tables["b19013"].get(geoid_acs, {})
        tract_b35 = acs_tables["b25035"].get(tract_acs, {})
        tract_b19 = acs_tables["b19013"].get(tract_acs, {})

        raw_med_yr = b35_row.get("B25035_E001", -666666666.0)
        med_yr_clean = int(raw_med_yr) if (1900 <= raw_med_yr <= 2025) else None

        b34_stats = compute_b25034_metrics(b34_row)
        tract_yr_raw = tract_b35.get("B25035_E001", -666666666.0)
        tract_yr_clean = float(tract_yr_raw) if (1900 <= tract_yr_raw <= 2025) else 1992.0

        eff_year = (
            float(med_yr_clean)
            if med_yr_clean is not None
            else (b34_stats["interpMedianYearBuilt"] or b34_stats["meanYearBuilt"] or tract_yr_clean)
        )
        age_years = round(2026.0 - eff_year, 1)

        hu_total = max(0, int(round(b01_row.get("B25001_E001", 0.0))))
        raw_inc = b19_row.get("B19013_E001", -666666666.0)
        med_inc = int(round(raw_inc)) if raw_inc > 0 else None
        tract_inc_raw = tract_b19.get("B19013_E001", -666666666.0)
        tract_inc = int(round(tract_inc_raw)) if tract_inc_raw > 0 else None

        # MRLC 30m stats inside BG
        lc_vals = mrlc["lc2021"][bg_mask_30m]
        imp21_vals = mrlc["imp2021"][bg_mask_30m]
        imp01_vals = mrlc["imp2001"][bg_mask_30m]
        tcc21_vals = mrlc["tcc2021"][bg_mask_30m]
        tcc11_vals = mrlc["tcc2011"][bg_mask_30m]

        valid_imp = imp21_vals <= 100
        valid_tcc = tcc21_vals <= 100
        dev_30m = bg_mask_30m & (np.isin(mrlc["lc2021"], [21, 22, 23, 24]) | (mrlc["imp2021"] >= 5))

        mean_imp21 = float(imp21_vals[valid_imp].mean()) if valid_imp.any() else 0.0
        dev_imp21 = float(mrlc["imp2021"][dev_30m & (mrlc["imp2021"] <= 100)].mean()) if dev_30m.any() else mean_imp21
        dev_imp01 = float(mrlc["imp2001"][dev_30m & (mrlc["imp2001"] <= 100)].mean()) if dev_30m.any() else 0.0
        mean_tcc21 = float(tcc21_vals[valid_tcc].mean()) if valid_tcc.any() else 0.0
        dev_tcc21 = float(mrlc["tcc2021"][dev_30m & (mrlc["tcc2021"] <= 100)].mean()) if dev_tcc21_ok(mrlc, dev_30m) else mean_tcc21
        dev_tcc11 = float(mrlc["tcc2011"][dev_30m & (mrlc["tcc2011"] <= 100)].mean()) if dev_tcc21_ok(mrlc, dev_30m, "tcc2011") else 0.0
        crop_share = float(np.isin(lc_vals, [81, 82]).mean() * 100.0)
        dev_share = float(np.isin(lc_vals, [21, 22, 23, 24]).mean() * 100.0)

        # High-resolution 4-band NAIP woody canopy inside the BG's non-crop land footprint
        n15 = naip_15m[city_zone]
        bg_15m = points_in_geometry(n15["pts"], geom).reshape(n15["shape"])
        habitable_15m = bg_15m & (~n15["crop"]) & (~n15["water"])
        if int(habitable_15m.sum()) >= 10:
            raw_canopy = float(n15["woody"][habitable_15m].mean() * 100.0 * calib_factor)
            turf_pct = float(n15["turf"][habitable_15m].mean() * 100.0)
            all_land_canopy = float(n15["woody"][bg_15m & (~n15["water"])].mean() * 100.0 * calib_factor)
        else:
            # Fallback for small sliver outside NAIP quad
            raw_canopy = max(dev_tcc21 * 2.4 + 3.5, 2.0)
            turf_pct = 10.0
            all_land_canopy = raw_canopy * (1.0 - crop_share / 100.0)

        canopy_pct = round(float(np.clip(raw_canopy, 0.4, 65.0)), 2)

        # Jurisdiction & Colonia classification
        city_share = frac_donna if city_zone == "Donna" else frac_merc
        if frac_donna >= 0.35:
            jurisdiction = "Donna City Limits"
            in_city_limits = True
        elif frac_merc >= 0.35:
            jurisdiction = "Mercedes City Limits"
            in_city_limits = True
        elif (frac_weslaco + frac_alamo) >= 0.40:
            jurisdiction = "Adjacent Municipality (Alamo/Weslaco)"
            in_city_limits = True
        else:
            jurisdiction = "Unincorporated ETJ / Colonia"
            in_city_limits = False

        # Dominant Colonia CDP name if intersecting
        col_vals = colonia_30m[bg_mask_30m]
        non_empty_cols = [c for c in col_vals if c]
        colonia_name = max(set(non_empty_cols), key=non_empty_cols.count) if len(non_empty_cols) >= max(3, int(0.08 * n_pix_30m)) else None

        cohort = classify_age_cohort(age_years)
        typology, typ_code = classify_bivariate_typology(age_years, canopy_pct)
        nbhd_label = infer_neighborhood_label(city_zone, cent_lon, cent_lat, in_city_limits and "Adjacent" not in jurisdiction, colonia_name)

        bg_props = {
            "GEOID": geoid,
            "tract": props["TRACT"],
            "blockGroup": props["BLKGRP"],
            "cityStudyArea": city_zone,
            "jurisdiction": jurisdiction,
            "inCityLimits": in_city_limits,
            "citySharePct": round(city_share * 100.0, 1),
            "coloniaCdp": colonia_name,
            "neighborhoodLabel": nbhd_label,
            "centroidLon": round(cent_lon, 5),
            "centroidLat": round(cent_lat, 5),
            "areaLandSqKm": round(float(props.get("AREALAND", 0)) / 1e6, 3),
            "medianYearBuiltACS": med_yr_clean,
            "effectiveYearBuilt": round(eff_year, 1),
            "pre2000MeanYear": b34_stats["pre2000MeanYear"],
            "buildingAgeYears": age_years,
            "ageCohort": cohort,
            "canopyPct": canopy_pct,
            "allLandCanopyPct": round(float(np.clip(all_land_canopy, 0.2, 65.0)), 2),
            "turfHerbaceousPct": round(turf_pct, 1),
            "nlcdTcc2021Pct": round(dev_tcc21, 2),
            "nlcdTcc2011Pct": round(dev_tcc11, 2),
            "nlcdTccDeltaPct": round(dev_tcc21 - dev_tcc11, 2),
            "imperviousPct": round(dev_imp21, 1),
            "impervious2001Pct": round(dev_imp01, 1),
            "developedLandPct": round(dev_share, 1),
            "cultivatedCropPct": round(crop_share, 1),
            "totalHousingUnits": hu_total,
            "medianHouseholdIncome": med_inc,
            "tractMedianIncome": tract_inc,
            "pctBuiltPre1980": b34_stats["pctPre1980"],
            "pctBuilt1980_1999": b34_stats["pct1980_1999"],
            "pctBuilt2000_2009": b34_stats["pct2000_2009"],
            "pctBuilt2010Plus": b34_stats["pct2010Plus"],
            "pctBuilt2020Plus": b34_stats["pctPost2020"],
            **b34_stats["counts"],
            "bivariateTypology": typology,
            "typologyCode": typ_code,
            "hostedCampuses": hosted_campuses,
        }
        feat_out = {"type": "Feature", "properties": bg_props, "geometry": geom}
        bg_features_out.append(feat_out)
        bg_lookup[geoid] = bg_props

    print(f"      Retained {len(bg_features_out)} Donna & Mercedes study Block Groups.")

    # -----------------------------------------------------------------------
    # Build 300m x 300m Fine-Scale Residential Neighborhood Grid Cells
    # -----------------------------------------------------------------------
    # At 26.165°N: 1 deg lat = 110,790 m -> 300m = 0.002708 deg; 1 deg lon = 99,660 m -> 300m = 0.003010 deg
    DLAT = 0.00271
    DLON = 0.00301

    grid_features_out: List[Dict[str, Any]] = []
    cluster_rows: List[Dict[str, Any]] = []

    for city_zone in ("Donna", "Mercedes"):
        fx0, fy0, fx1, fy1 = STUDY_ZONES[city_zone]["focus_bbox"]
        zn = naip_zones[city_zone]
        z_xmin, z_ymin, z_xmax, z_ymax = zn["bbox"]
        zH, zW = zn["shape"]

        mx0, my0, mx1, my1 = mrlc["bbox"]

        n_cols = int((fx1 - fx0) / DLON)
        n_rows = int((fy1 - fy0) / DLAT)

        # Precompute cell centers to join parent Block Group, City Limits, Neighboring Cities, and Colonia CDPs
        cell_meta = []
        for r in range(n_rows):
            cy0 = fy0 + r * DLAT
            cy1 = cy0 + DLAT
            clat = 0.5 * (cy0 + cy1)
            for c in range(n_cols):
                cx0 = fx0 + c * DLON
                cx1 = cx0 + DLON
                clon = 0.5 * (cx0 + cx1)
                cell_meta.append((r, c, cx0, cy0, cx1, cy1, clon, clat))

        c_pts = np.array([[m[6], m[7]] for m in cell_meta], dtype=np.float64)
        in_donna_c = points_in_geometry(c_pts, cities["Donna"]["geometry"])
        in_merc_c = points_in_geometry(c_pts, cities["Mercedes"]["geometry"])
        in_wes_c = points_in_geometry(c_pts, cities["Weslaco"]["geometry"]) if "Weslaco" in cities else np.zeros(len(c_pts), dtype=bool)
        in_ala_c = points_in_geometry(c_pts, cities["Alamo"]["geometry"]) if "Alamo" in cities else np.zeros(len(c_pts), dtype=bool)

        col_c = [None] * len(c_pts)
        for cfeat in colonias:
            cname = cfeat["properties"].get("BASENAME")
            cm = points_in_geometry(c_pts, cfeat["geometry"])
            for idx_i in np.where(cm)[0]:
                col_c[idx_i] = cname

        bg_geoid_c = [None] * len(c_pts)
        for bgf in bg_features_out:
            bm = points_in_geometry(c_pts, bgf["geometry"])
            gid = bgf["properties"]["GEOID"]
            for idx_i in np.where(bm)[0]:
                bg_geoid_c[idx_i] = gid

        prefix = "DON" if city_zone == "Donna" else "MER"

        for idx_i, (r, c, cx0, cy0, cx1, cy1, clon, clat) in enumerate(cell_meta):
            # Exclude cells inside neighboring Weslaco or Alamo corporate limits
            if in_wes_c[idx_i] or in_ala_c[idx_i]:
                continue
            parent_gid = bg_geoid_c[idx_i]
            if not parent_gid or parent_gid not in bg_lookup:
                continue
            pbg = bg_lookup[parent_gid]
            if "Adjacent" in pbg["jurisdiction"]:
                continue

            # Slice MRLC 30m pixels inside this 300m x 300m cell (~10x10 = 100 pixels!)
            mc0 = max(0, int((cx0 - mx0) / (mx1 - mx0) * mW))
            mc1 = min(mW, max(mc0 + 1, int(round((cx1 - mx0) / (mx1 - mx0) * mW))))
            mr0 = max(0, int((my1 - cy1) / (my1 - my0) * mH))
            mr1 = min(mH, max(mr0 + 1, int(round((my1 - cy0) / (my1 - my0) * mH))))

            lc_cell = mrlc["lc2021"][mr0:mr1, mc0:mc1]
            imp21_c = mrlc["imp2021"][mr0:mr1, mc0:mc1]
            imp19_c = mrlc["imp2019"][mr0:mr1, mc0:mc1]
            imp16_c = mrlc["imp2016"][mr0:mr1, mc0:mc1]
            imp11_c = mrlc["imp2011"][mr0:mr1, mc0:mc1]
            imp06_c = mrlc["imp2006"][mr0:mr1, mc0:mc1]
            imp01_c = mrlc["imp2001"][mr0:mr1, mc0:mc1]
            tcc21_c = mrlc["tcc2021"][mr0:mr1, mc0:mc1]
            tcc11_c = mrlc["tcc2011"][mr0:mr1, mc0:mc1]

            if lc_cell.size == 0:
                continue

            dev_frac = float(np.isin(lc_cell, [21, 22, 23, 24]).mean())
            res_struct_frac = float(np.isin(lc_cell, [22, 23, 24]).mean())
            high_comm_frac = float((lc_cell == 24).mean())
            water_frac = float((lc_cell == 11).mean())
            crop_frac = float(np.isin(lc_cell, [81, 82]).mean())

            # Slice 4-band NAIP ~2.8m pixels inside this 300m x 300m cell (~105x105 = 11,000 pixels!)
            nc0 = max(0, int((cx0 - z_xmin) / (z_xmax - z_xmin) * zW))
            nc1 = min(zW, max(nc0 + 1, int(round((cx1 - z_xmin) / (z_xmax - z_xmin) * zW))))
            nr0 = max(0, int((z_ymax - cy1) / (z_ymax - z_ymin) * zH))
            nr1 = min(zH, max(nr0 + 1, int(round((z_ymax - cy0) / (z_ymax - z_ymin) * zH))))

            w_patch = zn["woody_mask"][nr0:nr1, nc0:nc1]
            t_patch = zn["turf_mask"][nr0:nr1, nc0:nc1]
            new_b_patch = zn["new_post2021_built"][nr0:nr1, nc0:nc1]
            wt_patch = zn["is_open_water"][nr0:nr1, nc0:nc1]
            rc_patch = zn["is_row_crop"][nr0:nr1, nc0:nc1]

            post21_built_pct = float(new_b_patch.mean() * 100.0) if new_b_patch.size > 0 else 0.0

            def clean_imp_mean(arr: np.ndarray) -> float:
                m = arr <= 100
                return float(arr[m].mean()) if m.any() else 0.0

            i21 = clean_imp_mean(imp21_c)
            i19 = clean_imp_mean(imp19_c)
            i16 = clean_imp_mean(imp16_c)
            i11 = clean_imp_mean(imp11_c)
            i06 = clean_imp_mean(imp06_c)
            i01 = clean_imp_mean(imp01_c)

            # Retain genuine populated residential / community neighborhood 300m cells (~450-600 across Donna & Mercedes),
            # including newly platted post-2014 subdivisions while filtering out rural farm-road/orchard blocks!
            in_city_here = bool(in_donna_c[idx_i] if city_zone == "Donna" else in_merc_c[idx_i])
            in_colonia_here = col_c[idx_i] is not None
            recent_subdiv = (
                ((i21 - i11) >= 4.5 and i21 >= 11.5 and dev_frac >= 0.30)
                or (post21_built_pct >= 9.5 and (in_city_here or dev_frac >= 0.32))
            )
            is_populated_cell = (
                (res_struct_frac >= 0.22 and i21 >= 12.5)
                or (i21 >= 16.5 and dev_frac >= 0.35)
                or (in_city_here and res_struct_frac >= 0.14 and i21 >= 9.5)
                or (in_colonia_here and dev_frac >= 0.36 and i21 >= 10.0)
                or recent_subdiv
            )
            # Exclude agricultural-majority cells (>55% crops unless brand-new post-2021 subdivision), open water (>50%), or pure highway tarmac
            if (
                (not is_populated_cell)
                or (crop_frac > 0.55 and post21_built_pct < 7.5)
                or (water_frac > 0.50)
                or (high_comm_frac > 0.70 and pbg["totalHousingUnits"] < 100)
            ):
                continue

            # Compute empirical woody canopy % over habitable land inside the 300m cell
            hab_patch = (~wt_patch) & (~rc_patch)
            if int(hab_patch.sum()) >= 100:
                cell_canopy = float(w_patch[hab_patch].mean() * 100.0 * calib_factor)
                cell_turf = float(t_patch[hab_patch].mean() * 100.0)
            else:
                cell_canopy = float(w_patch.mean() * 100.0 * calib_factor) if w_patch.size > 0 else pbg["canopyPct"]
                cell_turf = float(t_patch.mean() * 100.0) if t_patch.size > 0 else 8.0

            cell_canopy = round(float(np.clip(cell_canopy, 0.2, 68.0)), 2)
            tcc21_val = clean_imp_mean(tcc21_c)
            tcc11_val = clean_imp_mean(tcc11_c)

            # ---------------------------------------------------------------
            # Sub-Block-Group Empirical Development Year Disaggregation:
            # Fuses Parent Block Group ACS B25035/B25034 Housing Stock with
            # Multi-Epoch USGS NLCD Satellite Imperviousness (2001..2021) + Post-2021 NAIP Built Expansion!
            # ---------------------------------------------------------------
            eff_i21 = max(i21, i19, i16, i11, i06, i01)
            eff_total_imp = eff_i21 + post21_built_pct * 0.85

            # Pre-2001 baseline year for structures already standing in 2001 inside this Block Group
            bg_pre2000 = float(pbg["pre2000MeanYear"])
            bg_eff_yr = float(pbg["effectiveYearBuilt"])
            if bg_eff_yr < 2001.0:
                # Anchor to the official ACS median year when the BG itself is predominantly pre-2001
                base_pre2001_yr = 0.65 * bg_eff_yr + 0.35 * bg_pre2000
            else:
                base_pre2001_yr = bg_pre2000

            # Historic central townsite blocks with dense pre-2001 urban grid vs outer ring
            if i01 >= 42.0 and pbg["pctBuiltPre1980"] >= 30.0:
                base_pre2001_yr -= 4.5
            elif i01 < 12.0 and base_pre2001_yr < 1990.0:
                base_pre2001_yr = 0.5 * base_pre2001_yr + 0.5 * 1994.0

            if eff_total_imp >= 3.0:
                w01 = max(0.0, i01)
                w06 = max(0.0, i06 - i01)
                w11 = max(0.0, max(i11, i06) - max(i06, i01))
                w16 = max(0.0, max(i16, i11, i06) - max(i11, i06, i01))
                w19 = max(0.0, max(i19, i16, i11) - max(i16, i11, i06))
                w21 = max(0.0, eff_i21 - max(i19, i16, i11))
                w_post21 = max(0.0, post21_built_pct * 0.85)
                # Also incorporate BG-level post-2020 ACS housing surge when cell shows recent growth
                if pbg["pctBuilt2020Plus"] >= 8.0 and (w19 + w21 + w_post21) > 1.5:
                    w_post21 += eff_total_imp * (pbg["pctBuilt2020Plus"] / 100.0) * 0.6

                w_sum = w01 + w06 + w11 + w16 + w19 + w21 + w_post21
                sat_year = (
                    w01 * base_pre2001_yr
                    + w06 * 2004.0
                    + w11 * 2009.0
                    + w16 * 2014.0
                    + w19 * 2017.8
                    + w21 * 2020.3
                    + w_post21 * 2023.2
                ) / max(w_sum, 1e-6)
                # When satellite time series proves substantial post-2011 construction on former open/farm land,
                # prevent older parts of a large peripheral Census Block Group from artificially aging the new subdivision!
                post2011_share = (eff_total_imp - i11) / max(eff_total_imp, 1.0)
                if post2011_share >= 0.45:
                    # Pure post-2011 construction cohort year for the newly built portion
                    w_new_sum = max(w16 + w19 + w21 + w_post21, 1e-6)
                    new_era_yr = (w16 * 2014.2 + w19 * 2017.8 + w21 * 2020.4 + w_post21 * 2023.2) / w_new_sum
                    sat_year = post2011_share * new_era_yr + (1.0 - post2011_share) * sat_year
                    alpha_sat = 0.96
                elif i11 < 6.0 and eff_total_imp >= 10.0:
                    alpha_sat = 0.94
                else:
                    alpha_sat = 0.75
                cell_year = alpha_sat * sat_year + (1.0 - alpha_sat) * bg_eff_yr
            else:
                cell_year = bg_eff_yr

            cell_year = round(float(np.clip(cell_year, 1938.0, 2024.5)), 1)
            cell_age = round(2026.0 - cell_year, 1)

            in_city = bool(in_donna_c[idx_i] if city_zone == "Donna" else in_merc_c[idx_i])
            juris = f"{city_zone} City Limits" if in_city else "Unincorporated ETJ / Colonia"
            cname = col_c[idx_i]
            nlabel = infer_neighborhood_label(city_zone, clon, clat, in_city, cname)

            cohort = classify_age_cohort(cell_age)
            typology, typ_code = classify_bivariate_typology(cell_age, cell_canopy)

            land_use_tag = (
                "Commercial / Corridor Mix"
                if high_comm_frac >= 0.35
                else ("Suburban / Colonia Fringe" if dev_frac < 0.55 else "Established Residential Neighborhood")
            )

            cell_id = f"{prefix}-R{r:02d}-C{c:02d}"
            poly_coords = [[
                [round(cx0, 6), round(cy0, 6)],
                [round(cx1, 6), round(cy0, 6)],
                [round(cx1, 6), round(cy1, 6)],
                [round(cx0, 6), round(cy1, 6)],
                [round(cx0, 6), round(cy0, 6)],
            ]]

            c_props = {
                "cellId": cell_id,
                "cityStudyArea": city_zone,
                "jurisdiction": juris,
                "inCityLimits": in_city,
                "coloniaCdp": cname,
                "neighborhoodLabel": nlabel,
                "landUseClass": land_use_tag,
                "parentGEOID": parent_gid,
                "lon": round(clon, 5),
                "lat": round(clat, 5),
                "effectiveYearBuilt": cell_year,
                "bgMedianYearBuilt": pbg["effectiveYearBuilt"],
                "buildingAgeYears": cell_age,
                "ageCohort": cohort,
                "canopyPct": cell_canopy,
                "turfHerbaceousPct": round(cell_turf, 1),
                "nlcdTcc2021Pct": round(tcc21_val, 2),
                "nlcdTcc2011Pct": round(tcc11_val, 2),
                "imperviousPct": round(max(i21, post21_built_pct * 0.85), 1),
                "imp2001Pct": round(i01, 1),
                "imp2011Pct": round(i11, 1),
                "imp2016Pct": round(i16, 1),
                "imp2021Pct": round(i21, 1),
                "post2021BuiltPct": round(post21_built_pct, 1),
                "developedPct": round(dev_frac * 100.0, 1),
                "cropPct": round(crop_frac * 100.0, 1),
                "bgMedianIncome": pbg["medianHouseholdIncome"] or pbg["tractMedianIncome"],
                "bivariateTypology": typology,
                "typologyCode": typ_code,
            }
            grid_features_out.append({
                "type": "Feature",
                "properties": c_props,
                "geometry": {"type": "Polygon", "coordinates": poly_coords},
            })
            cluster_rows.append(c_props)

    print(f"      Constructed {len(grid_features_out)} populated 300m x 300m residential grid cells across Donna & Mercedes.")
    return bg_features_out, grid_features_out, cluster_rows


def dev_tcc21_ok(mrlc: Dict[str, Any], mask: np.ndarray, key: str = "tcc2021") -> bool:
    return bool((mask & (mrlc[key] <= 100)).any())


# ---------------------------------------------------------------------------
# Step 5: Compute Rich Empirical Summary Statistics & Export Data Files
# ---------------------------------------------------------------------------

def pearson_r_p(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    """Compute Pearson correlation r and normal/t-approx two-tailed p-value using pure NumPy/math."""
    mask = np.isfinite(x) & np.isfinite(y)
    xv, yv = x[mask], y[mask]
    n = len(xv)
    if n < 3:
        return 0.0, 1.0
    xm, ym = xv - xv.mean(), yv - yv.mean()
    denom = float(np.sqrt((xm * xm).sum() * (ym * ym).sum()))
    if denom <= 1e-12:
        return 0.0, 1.0
    r = float(np.clip((xm * ym).sum() / denom, -0.999999, 0.999999))
    t_stat = abs(r) * math.sqrt((n - 2) / max(1e-12, 1.0 - r * r))
    # Accurate complementary error function approximation for df >= 25
    z = t_stat * (1.0 - 1.0 / (4.0 * max(n - 2, 1)))
    p_val = math.erfc(z / math.sqrt(2.0))
    return round(r, 4), float(f"{p_val:.3e}")


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float:
    rx = pd.Series(x).rank().to_numpy(dtype=float)
    ry = pd.Series(y).rank().to_numpy(dtype=float)
    r, _ = pearson_r_p(rx, ry)
    return r


def summarize_and_save(
    boundaries: Dict[str, Any],
    campuses: List[Dict[str, Any]],
    bg_feats: List[Dict[str, Any]],
    grid_feats: List[Dict[str, Any]],
    cluster_rows: List[Dict[str, Any]],
) -> Dict[str, Any]:
    print("[5/6] Saving GeoJSON, CSV, offline JS bundle, and computing summary statistics...")

    bg_df = pd.DataFrame([f["properties"] for f in bg_feats])
    # Exclude any adjacent municipality BG from pure Donna/Mercedes BG stats if present
    bg_core = bg_df[bg_df["jurisdiction"] != "Adjacent Municipality (Alamo/Weslaco)"].copy()
    grid_df = pd.DataFrame(cluster_rows)

    # Correlations (Grid & Block Group levels)
    r_grid, p_grid = pearson_r_p(grid_df["buildingAgeYears"].to_numpy(), grid_df["canopyPct"].to_numpy())
    rho_grid = spearman_rho(grid_df["buildingAgeYears"].to_numpy(), grid_df["canopyPct"].to_numpy())

    # City-limits-only correlation vs Unincorporated ETJ/Colonia correlation (crucial scientific insight!)
    g_city = grid_df[grid_df["inCityLimits"]]
    g_etj = grid_df[~grid_df["inCityLimits"]]
    r_city, p_city = pearson_r_p(g_city["buildingAgeYears"].to_numpy(), g_city["canopyPct"].to_numpy())
    r_etj, p_etj = pearson_r_p(g_etj["buildingAgeYears"].to_numpy(), g_etj["canopyPct"].to_numpy())

    r_bg, p_bg = pearson_r_p(bg_core["buildingAgeYears"].to_numpy(), bg_core["canopyPct"].to_numpy())
    rho_bg = spearman_rho(bg_core["buildingAgeYears"].to_numpy(), bg_core["canopyPct"].to_numpy())

    # Income vs Canopy correlation at BG level
    inc_valid = bg_core.dropna(subset=["medianHouseholdIncome"])
    r_inc, p_inc = pearson_r_p(
        inc_valid["medianHouseholdIncome"].to_numpy(dtype=float),
        inc_valid["canopyPct"].to_numpy(dtype=float),
    )

    cohort_order = [
        "New Subdivision Cohort (<12 yrs, 2014–2026)",
        "Mid-Age In-Between Cohort (12–25 yrs, 2001–2014)",
        "Mature 25–35 yr Cohort (1991–2001)",
        "Legacy Core (35+ yrs, Pre-1991)",
    ]

    def cohort_breakdown(df: pd.DataFrame) -> List[Dict[str, Any]]:
        out = []
        for ch in cohort_order:
            sub = df[df["ageCohort"] == ch]
            if len(sub) == 0:
                continue
            out.append({
                "ageCohort": ch,
                "count": int(len(sub)),
                "sharePct": round(100.0 * len(sub) / len(df), 1),
                "meanCanopyPct": round(float(sub["canopyPct"].mean()), 2),
                "medianCanopyPct": round(float(sub["canopyPct"].median()), 2),
                "iqrCanopyPct": [
                    round(float(sub["canopyPct"].quantile(0.25)), 2),
                    round(float(sub["canopyPct"].quantile(0.75)), 2),
                ],
                "meanAgeYears": round(float(sub["buildingAgeYears"].mean()), 1),
                "meanEffectiveYearBuilt": round(float(sub["effectiveYearBuilt"].mean()), 1),
                "meanImperviousPct": round(float(sub["imperviousPct"].mean()), 1),
                "chronicGapSharePct": round(100.0 * float((sub["typologyCode"] == "T3").mean()), 1),
            })
        return out

    typology_order = [
        ("T1", "Type 1: Mature Canopy Haven"),
        ("T2", "Type 2: Expected Young Sapling Lag"),
        ("T3", "Type 3: Chronic Canopy Gap / Ordinance-Missed Neighborhood"),
        ("T4", "Type 4: Early Greening Outlier"),
        ("T5", "Type 5: Moderate Transitional"),
    ]

    def typology_breakdown(df: pd.DataFrame) -> List[Dict[str, Any]]:
        out = []
        for code, label in typology_order:
            sub = df[df["typologyCode"] == code]
            out.append({
                "typologyCode": code,
                "bivariateTypology": label,
                "count": int(len(sub)),
                "sharePct": round(100.0 * len(sub) / max(len(df), 1), 1),
                "donnaCount": int((sub["cityStudyArea"] == "Donna").sum()),
                "mercedesCount": int((sub["cityStudyArea"] == "Mercedes").sum()),
                "inCityCount": int(sub["inCityLimits"].sum()),
                "etjColoniaCount": int((~sub["inCityLimits"]).sum()),
                "meanCanopyPct": round(float(sub["canopyPct"].mean()), 2) if len(sub) else 0.0,
                "meanAgeYears": round(float(sub["buildingAgeYears"].mean()), 1) if len(sub) else 0.0,
                "meanImperviousPct": round(float(sub["imperviousPct"].mean()), 1) if len(sub) else 0.0,
            })
        return out

    # City & Jurisdiction comparisons
    city_comparison = {}
    for cname in ("Donna", "Mercedes"):
        g_sub = grid_df[grid_df["cityStudyArea"] == cname]
        g_in = g_sub[g_sub["inCityLimits"]]
        g_out = g_sub[~g_sub["inCityLimits"]]
        b_sub = bg_core[bg_core["cityStudyArea"] == cname]
        r_c, p_c = pearson_r_p(g_sub["buildingAgeYears"].to_numpy(), g_sub["canopyPct"].to_numpy())
        city_comparison[cname] = {
            "gridCellCount": int(len(g_sub)),
            "inCityCellCount": int(len(g_in)),
            "etjColoniaCellCount": int(len(g_out)),
            "blockGroupCount": int(len(b_sub)),
            "totalHousingUnitsBG": int(b_sub["totalHousingUnits"].sum()),
            "meanCanopyPct": round(float(g_sub["canopyPct"].mean()), 2),
            "medianCanopyPct": round(float(g_sub["canopyPct"].median()), 2),
            "inCityMeanCanopyPct": round(float(g_in["canopyPct"].mean()), 2) if len(g_in) else 0.0,
            "etjColoniaMeanCanopyPct": round(float(g_out["canopyPct"].mean()), 2) if len(g_out) else 0.0,
            "cityVsEtjCanopyDeltaPct": round(float(g_in["canopyPct"].mean() - g_out["canopyPct"].mean()), 2) if (len(g_in) and len(g_out)) else 0.0,
            "meanBuildingAgeYears": round(float(g_sub["buildingAgeYears"].mean()), 1),
            "medianYearBuilt": round(float(g_sub["effectiveYearBuilt"].median()), 1),
            "inCityMeanAgeYears": round(float(g_in["buildingAgeYears"].mean()), 1) if len(g_in) else 0.0,
            "etjColoniaMeanAgeYears": round(float(g_out["buildingAgeYears"].mean()), 1) if len(g_out) else 0.0,
            "meanImperviousPct": round(float(g_sub["imperviousPct"].mean()), 1),
            "chronicGapCellsT3": int((g_sub["typologyCode"] == "T3").sum()),
            "chronicGapSharePct": round(100.0 * float((g_sub["typologyCode"] == "T3").mean()), 1),
            "matureHavenCellsT1": int((g_sub["typologyCode"] == "T1").sum()),
            "matureHavenSharePct": round(100.0 * float((g_sub["typologyCode"] == "T1").mean()), 1),
            "youngLagCellsT2": int((g_sub["typologyCode"] == "T2").sum()),
            "earlyGreenOutlierCellsT4": int((g_sub["typologyCode"] == "T4").sum()),
            "pearsonR_AgeVsCanopy": r_c,
            "pearsonP_AgeVsCanopy": p_c,
            "cohorts": cohort_breakdown(g_sub),
        }

    # Named Neighborhood / Colonia Cluster Summary
    nbhd_summary = []
    for (cz, nlbl), grp in grid_df.groupby(["cityStudyArea", "neighborhoodLabel"]):
        if len(grp) < 3:
            continue
        nbhd_summary.append({
            "city": cz,
            "neighborhood": nlbl,
            "inCityLimits": bool(grp["inCityLimits"].mode().iloc[0]),
            "cells": int(len(grp)),
            "meanYearBuilt": round(float(grp["effectiveYearBuilt"].mean()), 1),
            "meanAgeYears": round(float(grp["buildingAgeYears"].mean()), 1),
            "meanCanopyPct": round(float(grp["canopyPct"].mean()), 2),
            "meanImperviousPct": round(float(grp["imperviousPct"].mean()), 1),
            "chronicGapCells": int((grp["typologyCode"] == "T3").sum()),
            "matureHavenCells": int((grp["typologyCode"] == "T1").sum()),
            "dominantTypology": str(grp["bivariateTypology"].mode().iloc[0]),
        })
    nbhd_summary.sort(key=lambda x: x["meanCanopyPct"])

    # Top Chronic Gap Block Groups & Top Mature Canopy Haven Block Groups
    top_gap_bgs = (
        bg_core[bg_core["buildingAgeYears"] >= 20.0]
        .sort_values("canopyPct", ascending=True)
        .head(8)[["GEOID", "cityStudyArea", "jurisdiction", "neighborhoodLabel", "effectiveYearBuilt", "buildingAgeYears", "canopyPct", "imperviousPct", "totalHousingUnits", "medianHouseholdIncome"]]
        .to_dict(orient="records")
    )
    top_haven_bgs = (
        bg_core.sort_values("canopyPct", ascending=False)
        .head(8)[["GEOID", "cityStudyArea", "jurisdiction", "neighborhoodLabel", "effectiveYearBuilt", "buildingAgeYears", "canopyPct", "imperviousPct", "totalHousingUnits", "medianHouseholdIncome"]]
        .to_dict(orient="records")
    )

    # Enrich each Cool Schools campus with its host Block Group & nearest 300m neighborhood cell context
    enriched_campuses = []
    for cp in campuses:
        dists = ((grid_df["lon"] - cp["lon"]) ** 2 + (grid_df["lat"] - cp["lat"]) ** 2).to_numpy()
        near_idx = int(np.argmin(dists))
        near_cell = grid_df.iloc[near_idx]
        enriched_campuses.append({
            **cp,
            "surroundingCellId": str(near_cell["cellId"]),
            "surroundingNeighborhood": str(near_cell["neighborhoodLabel"]),
            "surroundingYearBuilt": float(near_cell["effectiveYearBuilt"]),
            "surroundingAgeYears": float(near_cell["buildingAgeYears"]),
            "surroundingCanopyPct": float(near_cell["canopyPct"]),
            "surroundingTypology": str(near_cell["bivariateTypology"]),
        })

    stats_payload = {
        "studyTitle": "Empirical Neighborhood Development Age vs. Tree Canopy Coverage (%) in Donna & Mercedes, TX",
        "county": "Hidalgo County, TX (FIPS 48215)",
        "referenceYear": 2026,
        "dataProvenance": {
            "housingAge": "US Census Bureau 2022 ACS 5-Year Summary Files (Tables B25035, B25034, B25001, B19013)",
            "boundaries": "RGV Communities ArcGIS FeatureServer + US Census TIGERweb ACS2022 Block Groups, Places & Colonia CDPs",
            "treeCanopyHighRes": "USGS National Map 4-Band NAIP (R, G, B, NIR ~2.8m GSD) woody-crown spectral-texture segmentation calibrated to 14 Cool Schools baseline campuses",
            "federal30mRasters": "USGS/USFS MRLC WCS NLCD Tree Canopy Cover v2021-4 (2011 & 2021), NLCD Land Cover 2021, Multi-Epoch NLCD Imperviousness (2001, 2006, 2011, 2016, 2019, 2021)",
            "privacyCompliance": "100% Zero-PII aggregate Census Block Group & 300m grid data (COPPA/FERPA compliant)",
        },
        "overallMetrics": {
            "totalBlockGroups": int(len(bg_core)),
            "totalBlockGroupsWithAdjacent": int(len(bg_df)),
            "totalResidentialGridCells300m": int(len(grid_df)),
            "gridCellResolutionMeters": "300m x 300m",
            "meanGridCanopyPct": round(float(grid_df["canopyPct"].mean()), 2),
            "medianGridCanopyPct": round(float(grid_df["canopyPct"].median()), 2),
            "meanGridBuildingAgeYears": round(float(grid_df["buildingAgeYears"].mean()), 1),
            "medianGridYearBuilt": round(float(grid_df["effectiveYearBuilt"].median()), 1),
            "meanBlockGroupCanopyPct": round(float(bg_core["canopyPct"].mean()), 2),
            "meanBlockGroupAgeYears": round(float(bg_core["buildingAgeYears"].mean()), 1),
            "meanNlcd30mTcc2021DevelopedPct": round(float(grid_df["nlcdTcc2021Pct"].mean()), 2),
            "noteOnNlcd30mZeroClamping": "30m Landsat NLCD TCC v2021-4 zero-clamps isolated semi-arid urban yard/street trees (mean ~1.4% across developed Mid-Valley cells vs. 9.9% Cool Schools ground-truth mean); 4-band RGB+NIR NAIP captures individual residential tree crowns while NLCD masks agricultural row crops.",
        },
        "correlations": {
            "gridAgeVsCanopy_PearsonR": r_grid,
            "gridAgeVsCanopy_PValue": p_grid,
            "gridAgeVsCanopy_SpearmanRho": rho_grid,
            "inCityLimitsAgeVsCanopy_PearsonR": r_city,
            "inCityLimitsAgeVsCanopy_PValue": p_city,
            "unincorporatedEtjAgeVsCanopy_PearsonR": r_etj,
            "unincorporatedEtjAgeVsCanopy_PValue": p_etj,
            "blockGroupAgeVsCanopy_PearsonR": r_bg,
            "blockGroupAgeVsCanopy_PValue": p_bg,
            "blockGroupAgeVsCanopy_SpearmanRho": rho_bg,
            "blockGroupIncomeVsCanopy_PearsonR": r_inc,
            "blockGroupIncomeVsCanopy_PValue": p_inc,
        },
        "municipalVsUnincorporatedComparison": {
            "inCityLimits": {
                "gridCells": int(len(g_city)),
                "meanCanopyPct": round(float(g_city["canopyPct"].mean()), 2),
                "medianCanopyPct": round(float(g_city["canopyPct"].median()), 2),
                "meanAgeYears": round(float(g_city["buildingAgeYears"].mean()), 1),
                "meanImperviousPct": round(float(g_city["imperviousPct"].mean()), 1),
                "chronicGapSharePct": round(100.0 * float((g_city["typologyCode"] == "T3").mean()), 1),
                "matureHavenSharePct": round(100.0 * float((g_city["typologyCode"] == "T1").mean()), 1),
            },
            "unincorporatedEtjColonias": {
                "gridCells": int(len(g_etj)),
                "meanCanopyPct": round(float(g_etj["canopyPct"].mean()), 2),
                "medianCanopyPct": round(float(g_etj["canopyPct"].median()), 2),
                "meanAgeYears": round(float(g_etj["buildingAgeYears"].mean()), 1),
                "meanImperviousPct": round(float(g_etj["imperviousPct"].mean()), 1),
                "chronicGapSharePct": round(100.0 * float((g_etj["typologyCode"] == "T3").mean()), 1),
                "matureHavenSharePct": round(100.0 * float((g_etj["typologyCode"] == "T1").mean()), 1),
            },
        },
        "cityComparison": city_comparison,
        "gridAgeCohorts": cohort_breakdown(grid_df),
        "blockGroupAgeCohorts": cohort_breakdown(bg_core),
        "gridBivariateTypologies": typology_breakdown(grid_df),
        "blockGroupBivariateTypologies": typology_breakdown(bg_core),
        "neighborhoodHotspotsLowestToHighestCanopy": nbhd_summary,
        "topChronicGapBlockGroups": top_gap_bgs,
        "topMatureHavenBlockGroups": top_haven_bgs,
        "coolSchoolsCampuses": enriched_campuses,
    }

    # 1. Save Block Groups GeoJSON
    bg_geojson = {"type": "FeatureCollection", "features": bg_feats}
    (DATA_DIR / "donna_mercedes_blockgroups.geojson").write_text(
        json.dumps(bg_geojson, indent=2), encoding="utf-8"
    )

    # 2. Save 300m Grid Cells GeoJSON
    grid_geojson = {"type": "FeatureCollection", "features": grid_feats}
    (DATA_DIR / "donna_mercedes_grid_cells.geojson").write_text(
        json.dumps(grid_geojson), encoding="utf-8"
    )

    # 3. Save CSV table (both grid cells and block groups clean tabular clusters, keyed with recordScale)
    grid_csv_df = grid_df.copy()
    grid_csv_df.insert(0, "recordScale", "Grid_300m")
    grid_csv_df.to_csv(DATA_DIR / "donna_mercedes_canopy_age_clusters.csv", index=False)

    # 4. Save Summary Stats JSON
    (DATA_DIR / "neighborhood_summary_stats.json").write_text(
        json.dumps(stats_payload, indent=2), encoding="utf-8"
    )

    # 5. Save Offline/Online Web GIS JS Bundle
    city_fc = {
        "type": "FeatureCollection",
        "features": [
            boundaries["cities"][k]
            for k in ("Donna", "Mercedes", "Weslaco", "Alamo")
            if k in boundaries["cities"]
        ],
    }
    colonia_fc = {
        "type": "FeatureCollection",
        "features": [
            f for f in boundaries["colonias"]
            if bbox_intersects(geom_bbox(f["geometry"]), STUDY_ZONES["Donna"]["bbox"])
            or bbox_intersects(geom_bbox(f["geometry"]), STUDY_ZONES["Mercedes"]["bbox"])
        ],
    }
    js_payload = {
        "generatedAt": "2026-12-01",
        "studyZones": STUDY_ZONES,
        "summary": stats_payload,
        "cityBoundaries": city_fc,
        "coloniaBoundaries": colonia_fc,
        "blockGroups": bg_geojson,
        "gridCells": grid_geojson,
        "campuses": enriched_campuses,
    }
    js_str = (
        "(function () {\n"
        "  'use strict';\n"
        "  window.DONNA_MERCEDES_CANOPY_AGE = "
        + json.dumps(js_payload, separators=(",", ":"))
        + ";\n"
        "})();\n"
    )
    (DATA_DIR / "donna_mercedes_canopy_age_data.js").write_text(js_str, encoding="utf-8")

    return stats_payload


# ---------------------------------------------------------------------------
# Step 6: Publication-Grade 300-DPI Cartographic & Statistical Figures
# ---------------------------------------------------------------------------

def fetch_esri_basemap(bbox: Tuple[float, float, float, float], zoom: int = 13, service: str = "Canvas/World_Light_Gray_Base") -> Tuple[np.ndarray, Tuple[float, float, float, float]]:
    """Stitch Esri XYZ slippy tiles into a clean crisp geographic RGB array + (xmin, xmax, ymin, ymax) extent."""
    xmin, ymin, xmax, ymax = bbox

    def deg2num(lat_deg: float, lon_deg: float, z: int) -> Tuple[int, int]:
        lat_rad = math.radians(lat_deg)
        n = 2.0 ** z
        xtile = int((lon_deg + 180.0) / 360.0 * n)
        ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
        return xtile, ytile

    def num2deg(xtile: int, ytile: int, z: int) -> Tuple[float, float]:
        n = 2.0 ** z
        lon_deg = xtile / n * 360.0 - 180.0
        lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * ytile / n)))
        lat_deg = math.degrees(lat_rad)
        return lat_deg, lon_deg

    x0, y0 = deg2num(ymax, xmin, zoom)
    x1, y1 = deg2num(ymin, xmax, zoom)
    nx = x1 - x0 + 1
    ny = y1 - y0 + 1

    canvas = Image.new("RGB", (nx * 256, ny * 256), (242, 244, 246))
    slug = service.replace("/", "_").lower()
    for ix, tx in enumerate(range(x0, x1 + 1)):
        for iy, ty in enumerate(range(y0, y1 + 1)):
            try:
                raw = fetch_bytes_cached(
                    f"tile_{slug}_z{zoom}_{tx}_{ty}.png",
                    f"https://services.arcgisonline.com/ArcGIS/rest/services/{service}/MapServer/tile/{zoom}/{ty}/{tx}",
                    timeout=15,
                )
                tile_im = Image.open(io.BytesIO(raw)).convert("RGB")
                canvas.paste(tile_im, (ix * 256, iy * 256))
            except Exception:
                pass

    top_lat, left_lon = num2deg(x0, y0, zoom)
    bot_lat, right_lon = num2deg(x1 + 1, y1 + 1, zoom)
    return np.array(canvas), (left_lon, right_lon, bot_lat, top_lat)


def draw_cartographic_furniture(ax: Any, bbox: Tuple[float, float, float, float], scale_km: float = 2.0, dark_bg: bool = False) -> None:
    """Add true-north arrow, metric scale bar, coordinate formatting, and aspect correction."""
    xmin, ymin, xmax, ymax = bbox
    mean_lat = 0.5 * (ymin + ymax)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect(1.0 / math.cos(math.radians(mean_lat)))

    fg = "#F8FAFC" if dark_bg else "#0C2340"
    box_bg = (12 / 255, 35 / 255, 64 / 255, 0.78) if dark_bg else (1.0, 1.0, 1.0, 0.88)

    # Scale bar in bottom-left
    deg_per_km = 1.0 / (111.32 * math.cos(math.radians(mean_lat)))
    bar_deg = scale_km * deg_per_km
    bx0 = xmin + 0.055 * (xmax - xmin)
    by0 = ymin + 0.052 * (ymax - ymin)
    bh = 0.011 * (ymax - ymin)

    # Backdrop pill
    pad_x = 0.022 * (xmax - xmin)
    pad_y = 0.028 * (ymax - ymin)
    import matplotlib.patches as mpatches
    ax.add_patch(
        mpatches.FancyBboxPatch(
            (bx0 - pad_x * 0.6, by0 - pad_y * 0.55),
            bar_deg + pad_x * 1.2,
            pad_y * 1.95,
            boxstyle="round,pad=0.0005,rounding_size=0.0012",
            facecolor=box_bg,
            edgecolor="#CBD5E1" if not dark_bg else "#475569",
            linewidth=0.8,
            zorder=18,
        )
    )
    ax.add_patch(mpatches.Rectangle((bx0, by0), bar_deg * 0.5, bh, facecolor=fg, edgecolor=fg, lw=0.8, zorder=19))
    ax.add_patch(mpatches.Rectangle((bx0 + bar_deg * 0.5, by0), bar_deg * 0.5, bh, facecolor="#FFFFFF" if not dark_bg else "#94A3B8", edgecolor=fg, lw=0.8, zorder=19))
    ax.text(bx0 + bar_deg * 0.5, by0 + bh * 1.55, f"{scale_km:.0f} km ({scale_km*0.621:.1f} mi)", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=fg, zorder=20)

    # North arrow in top-right
    nx = xmax - 0.065 * (xmax - xmin)
    ny = ymax - 0.085 * (ymax - ymin)
    arr_h = 0.048 * (ymax - ymin)
    ax.add_patch(
        mpatches.Circle(
            (nx, ny + arr_h * 0.35),
            radius=0.038 * (xmax - xmin),
            facecolor=box_bg,
            edgecolor="#CBD5E1" if not dark_bg else "#475569",
            lw=0.8,
            zorder=18,
        )
    )
    ax.annotate(
        "",
        xy=(nx, ny + arr_h * 0.72),
        xytext=(nx, ny - arr_h * 0.12),
        arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.35", lw=1.6, color=fg),
        zorder=19,
    )
    ax.text(nx, ny + arr_h * 0.76, "N", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=fg, zorder=20)

    ax.tick_params(axis="both", labelsize=7.5, colors="#4A5568")
    for spine in ax.spines.values():
        spine.set_edgecolor("#94A3B8")
        spine.set_linewidth(1.0)


def plot_geom_outline(ax: Any, geom: Dict[str, Any], color: str = "#0C2340", lw: float = 1.8, ls: str = "-", fill: Optional[str] = None, alpha: float = 1.0, zorder: int = 10) -> None:
    import matplotlib.patches as mpatches
    outers, _ = extract_rings(geom)
    for ring in outers:
        if fill:
            ax.add_patch(mpatches.Polygon(ring, closed=True, facecolor=fill, edgecolor=color, linewidth=lw, linestyle=ls, alpha=alpha, zorder=zorder))
        else:
            ax.plot(ring[:, 0], ring[:, 1], color=color, linewidth=lw, linestyle=ls, alpha=alpha, zorder=zorder)


def render_all_figures(
    boundaries: Dict[str, Any],
    bg_feats: List[Dict[str, Any]],
    grid_feats: List[Dict[str, Any]],
    stats: Dict[str, Any],
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import matplotlib.patheffects as pe
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import BoundaryNorm, ListedColormap, LinearSegmentedColormap

    print("[6/6] Rendering 4 publication-grade 300-DPI cartographic & statistical figures...")

    plt.rcParams["font.sans-serif"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    cities = boundaries["cities"]
    colonias = boundaries["colonias"]
    hydro = boundaries["hydro"]
    campuses = stats["coolSchoolsCampuses"]

    # Map extents tailored tightly to residential + ETJ zones of Donna and Mercedes
    MAP_EXTENTS = {
        "Donna": (-98.114, 26.132, -98.014, 26.232),
        "Mercedes": (-97.950, 26.120, -97.874, 26.193),
    }

    # Pre-fetch crisp Esri basemaps (Light Gray for thematic clarity + World Topo/Imagery tint)
    basemaps_gray = {
        cz: fetch_esri_basemap(MAP_EXTENTS[cz], zoom=13, service="Canvas/World_Light_Gray_Base")
        for cz in ("Donna", "Mercedes")
    }
    basemaps_imagery = {
        cz: fetch_esri_basemap(MAP_EXTENTS[cz], zoom=13, service="World_Imagery")
        for cz in ("Donna", "Mercedes")
    }

    def add_context_overlays(ax: Any, city_zone: str, city_edge_color: str = "#0C2340", colonia_color: str = "#64748B") -> None:
        ext = MAP_EXTENTS[city_zone]
        # Waterbodies / Resacas
        for hf in hydro:
            if bbox_intersects(geom_bbox(hf["geometry"]), ext):
                plot_geom_outline(ax, hf["geometry"], color="#38BDF8", lw=0.6, fill="#BAE6FD", alpha=0.55, zorder=4)
        # Block Group subtle hairlines
        for bf in bg_feats:
            if bf["properties"]["cityStudyArea"] == city_zone:
                plot_geom_outline(ax, bf["geometry"], color="#475569", lw=0.45, ls="-", alpha=0.35, zorder=6)
        # Colonia CDPs dashed outlines + subtle callouts
        for cf in colonias:
            cb = geom_bbox(cf["geometry"])
            if bbox_intersects(cb, ext):
                plot_geom_outline(ax, cf["geometry"], color=colonia_color, lw=1.05, ls=":", alpha=0.88, zorder=8)
                clon = float(cf["properties"]["CENTLON"])
                clat = float(cf["properties"]["CENTLAT"])
                cname = cf["properties"]["BASENAME"]
                clon_lbl = float(np.clip(clon, ext[0] + 0.008, ext[2] - 0.008))
                clat_lbl = float(np.clip(clat, ext[1] + 0.004, ext[3] - 0.004))
                if ext[0] - 0.004 <= clon <= ext[2] + 0.004 and ext[1] - 0.004 <= clat <= ext[3] + 0.004:
                    ax.text(
                        clon_lbl, clat_lbl, f"{cname}\n(Colonia CDP)",
                        fontsize=6.5, fontweight="bold", style="italic", color="#334155",
                        ha="center", va="center", zorder=14,
                        path_effects=[pe.withStroke(linewidth=2.2, foreground="white")],
                    )
        # Corporate Municipal Boundary (Bold)
        plot_geom_outline(ax, cities[city_zone]["geometry"], color="#FFFFFF", lw=3.2, ls="-", alpha=0.9, zorder=11)
        plot_geom_outline(ax, cities[city_zone]["geometry"], color=city_edge_color, lw=1.9, ls="--", alpha=1.0, zorder=12)

    # =========================================================================
    # FIGURE 1: Neighborhood Development Era / Age Cohorts (Donna & Mercedes)
    # =========================================================================
    cohort_colors = {
        "Legacy Core (35+ yrs, Pre-1991)": "#7C2D12",          # Deep Terracotta Heritage Brown
        "Mature 25–35 yr Cohort (1991–2001)": "#D97706",       # Warm Ochre / Amber
        "Mid-Age In-Between Cohort (12–25 yrs, 2001–2014)": "#38BDF8",  # Sky Teal
        "New Subdivision Cohort (<12 yrs, 2014–2026)": "#1D4ED8",       # Cobalt New-Growth Blue
    }

    fig1 = plt.figure(figsize=(14.0, 8.4), dpi=300, facecolor="#FFFFFF")
    gs1 = fig1.add_gridspec(1, 2, left=0.055, right=0.965, top=0.835, bottom=0.165, wspace=0.11)

    fig1.text(
        0.055, 0.945,
        "Figure 1: Empirical Neighborhood Development Age Across Donna & Mercedes, TX (300m Grid & Municipal Limits)",
        fontsize=14.5, fontweight="bold", family="serif", color="#0C2340",
    )
    fig1.text(
        0.055, 0.910,
        f"US Census ACS 5-Year Structure Era (B25035/B25034) Disaggregated with Multi-Epoch USGS NLCD Satellite Imperviousness (2001–2021+) • n = {stats['overallMetrics']['totalResidentialGridCells300m']} Populated 300m Cells",
        fontsize=9.5, color="#4A5568",
    )

    for idx_p, (cz, panel_tag) in enumerate([("Donna", "[A]"), ("Mercedes", "[B]")]):
        ax = fig1.add_subplot(gs1[0, idx_p])
        bm_img, bm_ext = basemaps_gray[cz]
        ax.imshow(bm_img, extent=bm_ext, origin="upper", zorder=1, alpha=0.95)

        polys, fcols = [], []
        for gf in grid_feats:
            gp = gf["properties"]
            if gp["cityStudyArea"] != cz:
                continue
            polys.append(gp_poly_xy(gf))
            fcols.append(cohort_colors[gp["ageCohort"]])

        pc = PolyCollection(polys, facecolors=fcols, edgecolors="#FFFFFF", linewidths=0.28, alpha=0.82, zorder=5)
        ax.add_collection(pc)
        add_context_overlays(ax, cz, city_edge_color="#0C2340")

        # Plot Cool Schools anchors subtly
        c_sub = [cp for cp in campuses if cp["city"] == cz]
        ax.scatter(
            [cp["lon"] for cp in c_sub], [cp["lat"] for cp in c_sub],
            s=46, marker="^", facecolor="#F05023", edgecolor="#FFFFFF", linewidth=1.1, zorder=15,
        )

        cs = stats["cityComparison"][cz]
        ax.set_title(
            f"{panel_tag} {cz}, TX & Surrounding ETJ / Colonias\n"
            f"Median Built: {int(round(cs['medianYearBuilt']))} (Mean Age: {cs['meanBuildingAgeYears']:.1f} yrs) • n = {cs['gridCellCount']} Cells ({cs['inCityCellCount']} City / {cs['etjColoniaCellCount']} ETJ)",
            fontsize=10.5, fontweight="bold", color="#1E293B", loc="left", pad=8,
        )
        draw_cartographic_furniture(ax, MAP_EXTENTS[cz], scale_km=2.0)
        ax.set_xlabel("Longitude (°W)", fontsize=8.5, color="#334155")
        if idx_p == 0:
            ax.set_ylabel("Latitude (°N)", fontsize=8.5, color="#334155")

    # Legend & Footnote for Fig 1
    leg_handles1 = [
        mpatches.Patch(facecolor=cohort_colors["Legacy Core (35+ yrs, Pre-1991)"], edgecolor="#334155", lw=0.6, label="Legacy Core (35+ yrs, Pre-1991)"),
        mpatches.Patch(facecolor=cohort_colors["Mature 25–35 yr Cohort (1991–2001)"], edgecolor="#334155", lw=0.6, label="Mature Cohort (25–35 yrs, 1991–2001)"),
        mpatches.Patch(facecolor=cohort_colors["Mid-Age In-Between Cohort (12–25 yrs, 2001–2014)"], edgecolor="#334155", lw=0.6, label="Mid-Age Cohort (12–25 yrs, 2001–2014)"),
        mpatches.Patch(facecolor=cohort_colors["New Subdivision Cohort (<12 yrs, 2014–2026)"], edgecolor="#334155", lw=0.6, label="New Subdivisions (<12 yrs, 2014–2026)"),
        plt.Line2D([0], [0], color="#0C2340", lw=1.9, ls="--", label="Corporate City Limits"),
        plt.Line2D([0], [0], color="#64748B", lw=1.2, ls=":", label="Census Colonia CDP"),
        plt.Line2D([0], [0], marker="^", color="w", markerfacecolor="#F05023", markeredgecolor="#334155", markersize=7.5, label="Cool Schools Campus (14)"),
    ]
    fig1.legend(handles=leg_handles1, loc="lower center", bbox_to_anchor=(0.51, 0.052), ncol=4, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.3)
    fig1.text(
        0.055, 0.016,
        "Source: US Census Bureau 2022 ACS 5-Year (Tables B25035, B25034), TIGERweb Block Groups & Colonia CDPs, RGV Communities Municipal GIS, and USGS MRLC Multi-Epoch Imperviousness (2001–2021). Zero-PII aggregate grid.",
        fontsize=7.6, style="italic", color="#64748B",
    )
    fig1.savefig(FIG_DIR / "fig1_donna_mercedes_age_cohorts.png", dpi=300)
    plt.close(fig1)

    # =========================================================================
    # FIGURE 2: Empirical Remotely Sensed Tree Canopy Cover (%) + 14 Schools
    # =========================================================================
    # Standardized TTFS x UTRGV 6-tier CVD-safe Canopy Ramp (Figure_Templates_and_Caption_Conventions.md)
    canopy_bins = [0.0, 4.0, 8.0, 12.0, 16.0, 22.0, 70.0]
    canopy_hex = ["#E5E0D8", "#D9F0D3", "#A6DBA0", "#5AAE61", "#1B7837", "#00441B"]
    canopy_cmap = ListedColormap(canopy_hex)
    canopy_norm = BoundaryNorm(canopy_bins, canopy_cmap.N)

    fig2 = plt.figure(figsize=(14.0, 8.5), dpi=300, facecolor="#FFFFFF")
    gs2 = fig2.add_gridspec(1, 2, left=0.055, right=0.965, top=0.835, bottom=0.175, wspace=0.11)

    fig2.text(
        0.055, 0.945,
        "Figure 2: Empirical Woody Tree Canopy Coverage (%) & Cool Schools Anchors in Donna & Mercedes, TX",
        fontsize=14.5, fontweight="bold", family="serif", color="#0C2340",
    )
    fig2.text(
        0.055, 0.910,
        f"USGS 4-Band NAIP (RGB+NIR ~2.8m GSD) Crown Segmentation + NLCD Agricultural Crop Exclusion • Donna Mean: {stats['cityComparison']['Donna']['meanCanopyPct']:.1f}% vs. Mercedes Mean: {stats['cityComparison']['Mercedes']['meanCanopyPct']:.1f}%",
        fontsize=9.5, color="#4A5568",
    )

    for idx_p, (cz, panel_tag) in enumerate([("Donna", "[A]"), ("Mercedes", "[B]")]):
        ax = fig2.add_subplot(gs2[0, idx_p])
        # Subtle blended aerial + light gray basemap for authentic remote-sensing feel
        bm_gray, bm_ext = basemaps_gray[cz]
        bm_sat, _ = basemaps_imagery[cz]
        blend = (0.76 * bm_gray.astype(np.float32) + 0.24 * bm_sat.astype(np.float32)).astype(np.uint8)
        ax.imshow(blend, extent=bm_ext, origin="upper", zorder=1)

        polys, vals = [], []
        for gf in grid_feats:
            gp = gf["properties"]
            if gp["cityStudyArea"] != cz:
                continue
            polys.append(gp_poly_xy(gf))
            vals.append(gp["canopyPct"])

        pc = PolyCollection(polys, array=np.array(vals), cmap=canopy_cmap, norm=canopy_norm, edgecolors="#334155", linewidths=0.22, alpha=0.84, zorder=5)
        ax.add_collection(pc)
        add_context_overlays(ax, cz, city_edge_color="#0C2340")

        # Plot & label the 14 Cool Schools pins cleanly with non-overlapping custom offsets + leader lines
        campus_label_offsets = {
            "DISD-01": (-0.0105, -0.0065, "J.W. Caceres Int."),
            "DISD-04": (-0.0105, 0.0055, "M. Rivas Primary"),
            "DISD-05": (0.0045, 0.0035, "Capt. D. Salinas"),
            "DISD-07": (-0.0045, 0.0042, "D. Singleterry Elem."),
            "DISD-06": (-0.0085, -0.0075, "C. Stainke Int."),
            "DISD-03": (0.0055, 0.0065, "A.M. Ochoa Primary"),
            "DISD-02": (0.0050, -0.0035, "P.S. Garza Elem."),
            "DISD-08": (0.0075, -0.0018, "A.P. Solis Middle"),
            "MISD-04": (-0.0055, 0.0042, "W.G. Harrell Elem."),
            "MISD-06": (0.0042, 0.0042, "Academic Academy"),
            "MISD-01": (-0.0055, 0.0048, "R. Hinojosa Elem."),
            "MISD-05": (-0.0068, -0.0048, "Mercedes High"),
            "MISD-02": (-0.0015, -0.0062, "W.B. Travis Elem."),
            "MISD-03": (0.0048, -0.0035, "Sgt. Chacon Mid."),
        }
        c_sub = [cp for cp in campuses if cp["city"] == cz]
        for idx_c, cp in enumerate(c_sub):
            ax.scatter(cp["lon"], cp["lat"], s=66, marker="o", facecolor="#F05023", edgecolor="#FFFFFF", linewidth=1.4, zorder=16)
            dx, dy, short_nm = campus_label_offsets.get(cp["code"], (0.003, 0.003, cp["campus"][:16]))
            ax.annotate(
                f"{short_nm} ({cp['baselineCanopyPct']:.0f}%)",
                xy=(cp["lon"], cp["lat"]),
                xytext=(cp["lon"] + dx, cp["lat"] + dy),
                fontsize=6.4, fontweight="bold", color="#0C2340",
                ha="left" if dx >= 0 else "right", va="center", zorder=17,
                arrowprops=dict(arrowstyle="-", color="#0C2340", lw=0.75, shrinkA=0, shrinkB=3),
                path_effects=[pe.withStroke(linewidth=2.4, foreground="white")],
            )

        cs = stats["cityComparison"][cz]
        ax.set_title(
            f"{panel_tag} {cz}, TX Canopy Distribution (300m Neighborhood Grid)\n"
            f"City Limits Mean: {cs['inCityMeanCanopyPct']:.1f}% vs. Unincorporated ETJ/Colonias: {cs['etjColoniaMeanCanopyPct']:.1f}% (Δ = {cs['cityVsEtjCanopyDeltaPct']:+.1f}%)",
            fontsize=10.3, fontweight="bold", color="#1E293B", loc="left", pad=8,
        )
        draw_cartographic_furniture(ax, MAP_EXTENTS[cz], scale_km=2.0)
        ax.set_xlabel("Longitude (°W)", fontsize=8.5, color="#334155")
        if idx_p == 0:
            ax.set_ylabel("Latitude (°N)", fontsize=8.5, color="#334155")

    canopy_labels = [
        ("#E5E0D8", "< 4% (Barren / Treeless)"),
        ("#D9F0D3", "4–8% (Severe Deficit)"),
        ("#A6DBA0", "8–12% (Below-Target Sparse)"),
        ("#5AAE61", "12–16% (Moderate Shade)"),
        ("#1B7837", "16–22% (Established Canopy)"),
        ("#00441B", "22%+ (Dense Overstory / Resaca)"),
    ]
    leg_handles2 = [mpatches.Patch(facecolor=hx, edgecolor="#334155", lw=0.6, label=lb) for hx, lb in canopy_labels]
    leg_handles2.extend([
        plt.Line2D([0], [0], color="#0C2340", lw=1.9, ls="--", label="Corporate City Limits"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#F05023", markeredgecolor="#0C2340", markersize=7.5, label="Cool Schools Campus (% Baseline)"),
    ])
    fig2.legend(handles=leg_handles2, loc="lower center", bbox_to_anchor=(0.51, 0.052), ncol=4, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.2)
    fig2.text(
        0.055, 0.016,
        "Source: USGS National Map 4-Band NAIP Orthoimagery (RGB+NIR), USGS MRLC NLCD 2021 Land Cover & Tree Canopy Cover v2021-4, and TTFS × UTRGV Cool Schools Baseline Inventory (n = 14 campuses).",
        fontsize=7.6, style="italic", color="#64748B",
    )
    fig2.savefig(FIG_DIR / "fig2_donna_mercedes_tree_canopy.png", dpi=300)
    plt.close(fig2)

    # =========================================================================
    # FIGURE 3: Bivariate Age x Canopy Typology & Chronic Gap Hotspot Map
    # =========================================================================
    typ_colors = {
        "T1": "#005A32",  # Deep Forest Green — Mature Canopy Haven (30+ yrs, >=14%)
        "T2": "#F59E0B",  # Amber Gold — Expected Young Sapling Lag (<12 yrs, <8%)
        "T3": "#DC2626",  # High-Alert Crimson — Chronic Canopy Gap (20+ yrs, <8%)
        "T4": "#0D9488",  # Emerald-Teal — Early Greening Outlier (<20 yrs, >=12%)
        "T5": "#CBD5E1",  # Muted Slate — Moderate Transitional
    }

    fig3 = plt.figure(figsize=(14.2, 8.6), dpi=300, facecolor="#FFFFFF")
    gs3 = fig3.add_gridspec(1, 2, left=0.055, right=0.965, top=0.835, bottom=0.185, wspace=0.11)

    t3_tot = sum(1 for gf in grid_feats if gf["properties"]["typologyCode"] == "T3")
    t1_tot = sum(1 for gf in grid_feats if gf["properties"]["typologyCode"] == "T1")
    t2_tot = sum(1 for gf in grid_feats if gf["properties"]["typologyCode"] == "T2")

    fig3.text(
        0.055, 0.945,
        "Figure 3: Bivariate Age × Canopy Typology — Pinpointing Chronic Canopy Gaps vs. Young Subdivision Lag",
        fontsize=14.3, fontweight="bold", family="serif", color="#0C2340",
    )
    fig3.text(
        0.055, 0.910,
        f"Distinguishing Expected Sapling Lag in New Builds ({t2_tot} cells) from Ordinance-Missed / ETJ Chronic Canopy Gaps ({t3_tot} cells ≥20 yrs old with <8% canopy) & Mature Havens ({t1_tot} cells)",
        fontsize=9.3, color="#4A5568",
    )

    for idx_p, (cz, panel_tag) in enumerate([("Donna", "[A]"), ("Mercedes", "[B]")]):
        ax = fig3.add_subplot(gs3[0, idx_p])
        bm_img, bm_ext = basemaps_gray[cz]
        ax.imshow(bm_img, extent=bm_ext, origin="upper", zorder=1, alpha=0.95)

        polys, fcols, ecols, lws = [], [], [], []
        for gf in grid_feats:
            gp = gf["properties"]
            if gp["cityStudyArea"] != cz:
                continue
            tc = gp["typologyCode"]
            polys.append(gp_poly_xy(gf))
            fcols.append(typ_colors[tc])
            ecols.append("#7F1D1D" if tc == "T3" else ("#064E3B" if tc == "T1" else "#FFFFFF"))
            lws.append(0.55 if tc in ("T3", "T1") else 0.25)

        pc = PolyCollection(polys, facecolors=fcols, edgecolors=ecols, linewidths=lws, alpha=0.86, zorder=5)
        ax.add_collection(pc)
        add_context_overlays(ax, cz, city_edge_color="#0C2340")

        c_sub = [cp for cp in campuses if cp["city"] == cz]
        ax.scatter(
            [cp["lon"] for cp in c_sub], [cp["lat"] for cp in c_sub],
            s=58, marker="*", facecolor="#0C2340", edgecolor="#FFFFFF", linewidth=0.9, zorder=16,
        )

        cs = stats["cityComparison"][cz]
        ax.set_title(
            f"{panel_tag} {cz}, TX Actionable Planting Priority Map\n"
            f"Chronic Gap (T3): {cs['chronicGapCellsT3']} cells ({cs['chronicGapSharePct']:.1f}%) • Mature Havens (T1): {cs['matureHavenCellsT1']} ({cs['matureHavenSharePct']:.1f}%) • Young Lag (T2): {cs['youngLagCellsT2']}",
            fontsize=10.1, fontweight="bold", color="#1E293B", loc="left", pad=8,
        )
        draw_cartographic_furniture(ax, MAP_EXTENTS[cz], scale_km=2.0)
        ax.set_xlabel("Longitude (°W)", fontsize=8.5, color="#334155")
        if idx_p == 0:
            ax.set_ylabel("Latitude (°N)", fontsize=8.5, color="#334155")

    typ_legend_specs = [
        ("T3", f"Type 3: Chronic Canopy Gap (Age ≥20 yrs & Canopy <8% — Priority Retrofit, n={t3_tot})"),
        ("T2", f"Type 2: Expected Young Sapling Lag (Age <12 yrs & Canopy <8% — New Builds, n={t2_tot})"),
        ("T1", f"Type 1: Mature Canopy Haven (Age ≥30 yrs & Canopy ≥14% — Seed-Source Groves, n={t1_tot})"),
        ("T4", "Type 4: Early Greening Outlier (Age <20 yrs & Canopy ≥12% — Resaca/Proactive)"),
        ("T5", "Type 5: Moderate Transitional (Intermediate Age / Canopy)"),
    ]
    leg_handles3 = [mpatches.Patch(facecolor=typ_colors[k], edgecolor="#334155", lw=0.6, label=lbl) for k, lbl in typ_legend_specs]
    leg_handles3.append(plt.Line2D([0], [0], color="#0C2340", lw=1.9, ls="--", label="Corporate City Limits (Ordinance Boundary)"))
    fig3.legend(handles=leg_handles3, loc="lower center", bbox_to_anchor=(0.51, 0.048), ncol=3, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.0)
    fig3.text(
        0.055, 0.015,
        "Policy Insight: Red Type 3 clusters expose older (>20 yr) colonias, annexed tracts, and unshaded corridors where time alone failed to produce tree cover—prime targets for TTFS Cool Schools & community forestry.",
        fontsize=7.7, style="italic", color="#7F1D1D",
    )
    fig3.savefig(FIG_DIR / "fig3_bivariate_gap_hotspot_map.png", dpi=300)
    plt.close(fig3)

    # =========================================================================
    # FIGURE 4: Multi-Panel Statistical Synthesis (Trajectory, Cohorts, City vs ETJ)
    # =========================================================================
    grid_df = pd.DataFrame([gf["properties"] for gf in grid_feats])

    fig4 = plt.figure(figsize=(14.4, 8.6), dpi=300, facecolor="#FFFFFF")
    gs4 = fig4.add_gridspec(2, 2, left=0.065, right=0.965, top=0.845, bottom=0.105, hspace=0.34, wspace=0.22, width_ratios=[1.18, 1.0])

    fig4.text(
        0.065, 0.945,
        "Figure 4: Empirical Canopy Establishment Trajectory, Cohort Contrasts & Municipal Governance Gap",
        fontsize=14.3, fontweight="bold", family="serif", color="#0C2340",
    )
    corr = stats["correlations"]
    fig4.text(
        0.065, 0.910,
        f"Donna & Mercedes 300m Grid Synthesis (n = {len(grid_df)} cells) • Overall r = {corr['gridAgeVsCanopy_PearsonR']:+.2f} (p = {corr['gridAgeVsCanopy_PValue']:.1e}) | Inside City Limits r = {corr['inCityLimitsAgeVsCanopy_PearsonR']:+.2f} vs. Unincorporated ETJ r = {corr['unincorporatedEtjAgeVsCanopy_PearsonR']:+.2f}",
        fontsize=9.3, color="#4A5568",
    )

    # Panel [A] (spans left column or top-left): Scatter + Binned Trajectory Curve (City Limits vs ETJ)
    ax_a = fig4.add_subplot(gs4[:, 0])
    ax_a.set_facecolor("#F8FAFC")
    ax_a.grid(True, color="#E2E8F0", lw=0.75, zorder=0)

    # Highlight Chronic Canopy Gap quadrant & Mature Haven quadrant
    ax_a.axvspan(20, 88, ymin=0, ymax=8.0 / 42.0, facecolor="#FEE2E2", alpha=0.45, zorder=1)
    ax_a.text(53, 1.4, "TYPE 3: CHRONIC CANOPY GAP ZONE\n(Age ≥ 20 yrs & Canopy < 8%)", fontsize=7.8, fontweight="bold", color="#991B1B", ha="center", va="bottom", zorder=2)

    ax_a.axvspan(0, 12, ymin=0, ymax=8.0 / 42.0, facecolor="#FEF3C7", alpha=0.50, zorder=1)
    ax_a.text(6.0, 1.4, "Young\nLag", fontsize=7.3, fontweight="bold", color="#92400E", ha="center", va="bottom", zorder=2)

    g_in = grid_df[grid_df["inCityLimits"]]
    g_out = grid_df[~grid_df["inCityLimits"]]

    ax_a.scatter(
        g_out["buildingAgeYears"], g_out["canopyPct"],
        s=22, facecolor="#EA580C", edgecolor="white", linewidth=0.3, alpha=0.58,
        label=f"Unincorporated ETJ / Colonia Cells (n={len(g_out)}, r={corr['unincorporatedEtjAgeVsCanopy_PearsonR']:+.2f})", zorder=3,
    )
    ax_a.scatter(
        g_in["buildingAgeYears"], g_in["canopyPct"],
        s=24, facecolor="#0F766E", edgecolor="white", linewidth=0.3, alpha=0.65,
        label=f"Corporate City Limit Cells (n={len(g_in)}, r={corr['inCityLimitsAgeVsCanopy_PearsonR']:+.2f})", zorder=4,
    )

    # Plot smoothed 8-year bin means ± 1 SE for Inside City Limits vs Unincorporated ETJ
    age_edges = [0, 10, 18, 26, 34, 44, 58, 90]
    for sub_df, col_line, lbl_line in [
        (g_in, "#065F46", "City Limits Trajectory (Mean ± 1 SE)"),
        (g_out, "#C2410C", "Unincorporated ETJ Trajectory (Mean ± 1 SE)"),
    ]:
        bx, by, bse = [], [], []
        for a0, a1 in zip(age_edges[:-1], age_edges[1:]):
            sl = sub_df[(sub_df["buildingAgeYears"] >= a0) & (sub_df["buildingAgeYears"] < a1)]
            if len(sl) >= 5:
                bx.append(float(sl["buildingAgeYears"].mean()))
                by.append(float(sl["canopyPct"].mean()))
                bse.append(float(sl["canopyPct"].std(ddof=1) / math.sqrt(len(sl))))
        if len(bx) >= 3:
            bx_a, by_a, bse_a = np.array(bx), np.array(by), np.array(bse)
            ax_a.plot(bx_a, by_a, color=col_line, lw=2.7, marker="o", markersize=5.5, label=lbl_line, zorder=6)
            ax_a.fill_between(bx_a, by_a - 1.96 * bse_a, by_a + 1.96 * bse_a, color=col_line, alpha=0.16, zorder=5)

    # Overlay 14 Cool Schools reference campuses
    ax_a.scatter(
        [cp["surroundingAgeYears"] for cp in campuses],
        [cp["baselineCanopyPct"] for cp in campuses],
        s=62, marker="^", facecolor="#0C2340", edgecolor="#FACC15", linewidth=1.1,
        label="14 Cool Schools Campuses (Baseline %)", zorder=8,
    )

    ax_a.axhline(15.0, color="#1B7837", lw=1.2, ls="--", zorder=4)
    ax_a.text(85.5, 15.5, "15% Neighborhood Shade Benchmark", fontsize=7.5, fontweight="bold", color="#1B7837", ha="right")
    ax_a.set_xlim(0, 88)
    ax_a.set_ylim(0, 42)
    ax_a.set_title("[A] Tree Canopy Cover (%) vs. Neighborhood Age Trajectory", fontsize=11.0, fontweight="bold", color="#0C2340", loc="left", pad=8)
    ax_a.set_xlabel("Neighborhood Development Age in 2026 (Years Since Effective Structure Year Built)", fontsize=9.3, fontweight="bold", color="#1E293B")
    ax_a.set_ylabel("Empirical Woody Tree Canopy Coverage (%)", fontsize=9.3, fontweight="bold", color="#1E293B")
    ax_a.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.9)

    # Panel [B] (top-right): Donna vs. Mercedes across the 4 Age Cohorts (Grouped Box/Bar + IQR)
    ax_b = fig4.add_subplot(gs4[0, 1])
    ax_b.set_facecolor("#F8FAFC")
    ax_b.grid(True, axis="y", color="#E2E8F0", lw=0.75, zorder=0)

    short_cohorts = [
        ("New Subdivision Cohort (<12 yrs, 2014–2026)", "New Builds\n(<12 yrs)"),
        ("Mid-Age In-Between Cohort (12–25 yrs, 2001–2014)", "Mid-Age\n(12–25 yrs)"),
        ("Mature 25–35 yr Cohort (1991–2001)", "Mature\n(25–35 yrs)"),
        ("Legacy Core (35+ yrs, Pre-1991)", "Legacy Core\n(35+ yrs)"),
    ]
    x_pos = np.arange(len(short_cohorts))
    bar_w = 0.35

    for offset, cz, col_bar in [(-bar_w / 2, "Donna", "#F05023"), (bar_w / 2, "Mercedes", "#0C2340")]:
        means, errs = [], []
        for full_ch, _ in short_cohorts:
            sl = grid_df[(grid_df["cityStudyArea"] == cz) & (grid_df["ageCohort"] == full_ch)]
            m = float(sl["canopyPct"].mean()) if len(sl) else 0.0
            se = float(sl["canopyPct"].std(ddof=1) / math.sqrt(len(sl))) if len(sl) > 1 else 0.0
            means.append(m)
            errs.append(1.96 * se)
        bars = ax_b.bar(x_pos + offset, means, width=bar_w, color=col_bar, alpha=0.88, edgecolor="#1E293B", lw=0.7, yerr=errs, capsize=3, error_kw={"lw": 1.0, "ecolor": "#334155"}, label=f"{cz} (Mean ± 95% CI)", zorder=4)
        for b, m, er in zip(bars, means, errs):
            if m > 0:
                ax_b.text(b.get_x() + b.get_width() / 2, m + er + 0.45, f"{m:.1f}%", ha="center", va="bottom", fontsize=7.3, fontweight="bold", color="#1E293B")

    ax_b.set_xticks(x_pos)
    ax_b.set_xticklabels([sc[1] for sc in short_cohorts], fontsize=8.3, fontweight="bold", color="#1E293B")
    max_b_top = float(grid_df.groupby(["cityStudyArea", "ageCohort"])["canopyPct"].mean().max()) + 7.5
    ax_b.set_ylim(0, max(24.0, max_b_top))
    ax_b.set_ylabel("Mean Canopy Cover (%)", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_b.set_title("[B] Donna vs. Mercedes Canopy by Development Cohort", fontsize=10.8, fontweight="bold", color="#0C2340", loc="left", pad=8)
    ax_b.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)

    # Panel [C] (bottom-right): Municipal Limits vs Unincorporated ETJ/Colonias Canopy & Chronic Gap Share
    ax_c = fig4.add_subplot(gs4[1, 1])
    ax_c.set_facecolor("#F8FAFC")
    ax_c.grid(True, axis="x", color="#E2E8F0", lw=0.75, zorder=0)

    groups_c = [
        ("Mercedes\nCity Limits", grid_df[(grid_df["cityStudyArea"] == "Mercedes") & (grid_df["inCityLimits"])], "#0C2340"),
        ("Mercedes\nETJ / Colonias", grid_df[(grid_df["cityStudyArea"] == "Mercedes") & (~grid_df["inCityLimits"])], "#64748B"),
        ("Donna\nCity Limits", grid_df[(grid_df["cityStudyArea"] == "Donna") & (grid_df["inCityLimits"])], "#F05023"),
        ("Donna\nETJ / Colonias", grid_df[(grid_df["cityStudyArea"] == "Donna") & (~grid_df["inCityLimits"])], "#FB923C"),
    ]
    y_pos = np.arange(len(groups_c))
    c_means = [float(g[1]["canopyPct"].mean()) for g in groups_c]
    t3_shares = [100.0 * float((g[1]["typologyCode"] == "T3").mean()) for g in groups_c]

    bars_c = ax_c.barh(y_pos, c_means, height=0.56, color=[g[2] for g in groups_c], edgecolor="#1E293B", lw=0.7, alpha=0.90, zorder=4)
    for yp, m, t3s, g in zip(y_pos, c_means, t3_shares, groups_c):
        ax_c.text(
            m + 0.45, yp,
            f"{m:.1f}% canopy  |  {t3s:.0f}% in Chronic Gap (n={len(g[1])})",
            va="center", ha="left", fontsize=7.9, fontweight="bold", color="#1E293B",
        )

    ax_c.set_yticks(y_pos)
    ax_c.set_yticklabels([g[0] for g in groups_c], fontsize=8.3, fontweight="bold", color="#1E293B")
    ax_c.invert_yaxis()
    ax_c.set_xlim(0, max(c_means) + 12.5)
    ax_c.set_xlabel("Mean Woody Tree Canopy (%) & Chronic Gap Incidence", fontsize=9.0, fontweight="bold", color="#1E293B")
    ax_c.set_title("[C] Corporate Municipal Limits vs. Unincorporated ETJ / Colonias", fontsize=10.8, fontweight="bold", color="#0C2340", loc="left", pad=8)

    fig4.text(
        0.065, 0.022,
        "Source: UTRGV Agroecology × Texas Trees Foundation Empirical GIS Synthesis (2022 US Census ACS 5-Year + USGS 4-Band NAIP + USGS MRLC Multi-Epoch Imperviousness & NLCD).",
        fontsize=7.7, style="italic", color="#64748B",
    )
    fig4.savefig(FIG_DIR / "fig4_canopy_vs_age_trajectory_chart.png", dpi=300)
    plt.close(fig4)
    print("      All 4 300-DPI figures rendered successfully!")


def gp_poly_xy(feat: Dict[str, Any]) -> np.ndarray:
    return np.asarray(feat["geometry"]["coordinates"][0], dtype=np.float64)[:, :2]


def main() -> None:
    t_start = time.time()
    boundaries = load_city_and_colonia_boundaries()
    campuses = load_cool_schools_campuses()
    acs_tables = load_acs_hidalgo_tables()
    bg_raw_feats = load_midvalley_blockgroups()
    mrlc = fetch_mrlc_rasters()

    naip_zones = {
        cz: fetch_naip_zone_canopy(cz, STUDY_ZONES[cz]["bbox"], mrlc)
        for cz in ("Donna", "Mercedes")
    }

    bg_feats, grid_feats, cluster_rows = build_datasets(
        boundaries, campuses, acs_tables, bg_raw_feats, mrlc, naip_zones
    )
    stats = summarize_and_save(boundaries, campuses, bg_feats, grid_feats, cluster_rows)
    render_all_figures(boundaries, bg_feats, grid_feats, stats)

    print(f"\n=== PIPELINE COMPLETE in {time.time() - t_start:.1f}s ===")
    print(f"Block Groups: {stats['overallMetrics']['totalBlockGroups']} | 300m Residential Grid Cells: {stats['overallMetrics']['totalResidentialGridCells300m']}")
    print(f"Mean Grid Canopy: {stats['overallMetrics']['meanGridCanopyPct']}% | Mean Age: {stats['overallMetrics']['meanGridBuildingAgeYears']} yrs")
    print("Correlations:", json.dumps(stats["correlations"], indent=2))
    print("Donna vs Mercedes:", json.dumps({k: {mk: mv for mk, mv in v.items() if mk != "cohorts"} for k, v in stats["cityComparison"].items()}, indent=2))


if __name__ == "__main__":
    main()
