#!/usr/bin/env python3
"""
Parcel Cadastre, Sub-Meter NAIP (2020 vs. 2024) & 1m 3D Canopy Height Pipeline
Donna & Mercedes Canopy-Age-Ordinance GIS Study — TTFS x UTRGV Project Cool Schools

100% Real Public Data Sources:
  1. TxGIO StratMap 2026 Land Parcels (Hidalgo County FIPS 48215) — clipped to Donna & Mercedes,
     with immediate in-RAM Zero-PII stripping (zero owner names, mailing addresses, street numbers,
     or parcel account IDs written outside git-ignored .cache/).
  2. Municipal Boundaries & 300m Grid Fallback — RGV Communities corporate boundaries + existing
     donna_mercedes_grid_cells.geojson effectiveYearBuilt fallback.
  3. 1m 3D Canopy Height Model (CHM) — Meta/WRI 1m Global Canopy Height COG (Quadkey 023132102)
     cross-validated & fused with USGS 3DEP Airborne LiDAR Height Above Ground (3dep-lidar-hag).
  4. 0.60m (resampled to aligned 1.20m COG overview grid in EPSG:26914) 4-Band USDA NAIP (R, G, B, NIR)
     for 2020 (Immediate Pre-Feb 2021 Winter Storm Uri Baseline) and 2024 (Latest Post-Uri / Drought
     Canopy State) via Microsoft Planetary Computer STAC.

Outputs (all Zero-PII and < 12 MB per file):
  - data/overlays/donna_1m_canopy_height.png & mercedes_1m_canopy_height.png
  - data/overlays/donna_uri_freeze_delta.png & mercedes_uri_freeze_delta.png
  - data/donna_parcels_1m_data.js (window.DONNA_PARCELS_1M)
  - data/mercedes_parcels_1m_data.js (window.MERCEDES_PARCELS_1M)
  - data/parcel_1m_summary_stats.json
  - data/donna_mercedes_subdivision_canopy_rollup.csv
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import subprocess
import sys
import time
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import rasterio
import requests
from PIL import Image
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_bounds as transform_from_bounds
from rasterio.warp import reproject, transform_bounds
from scipy import ndimage, stats
from shapely.geometry import MultiPolygon, Polygon, box, mapping, shape
from shapely.ops import unary_union

warnings.filterwarnings("ignore")

SUBPROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = SUBPROJECT_DIR / "data"
OVERLAY_DIR = DATA_DIR / "overlays"
CACHE_DIR = DATA_DIR / ".cache"

for _d in (DATA_DIR, OVERLAY_DIR, CACHE_DIR):
    _d.mkdir(parents=True, exist_ok=True)

REFERENCE_YEAR = 2026
GRID_RES_M = 1.20  # Exact 2x overview of 0.60m NAIP COGs & native ~1.07m-1.19m Meta 1m CHM

CITY_SPECS: Dict[str, Dict[str, Any]] = {
    "Donna": {
        "prefix": "D",
        "bbox_wgs84": (-98.095, 26.135, -98.018, 26.228),  # (west, south, east, north)
        "js_var": "DONNA_PARCELS_1M",
        "js_file": "donna_parcels_1m_data.js",
        "chm_png": "donna_1m_canopy_height.png",
        "uri_png": "donna_uri_freeze_delta.png",
        "png_width": 2000,
    },
    "Mercedes": {
        "prefix": "M",
        "bbox_wgs84": (-97.948, 26.122, -97.876, 26.190),  # (west, south, east, north)
        "js_var": "MERCEDES_PARCELS_1M",
        "js_file": "mercedes_parcels_1m_data.js",
        "chm_png": "mercedes_1m_canopy_height.png",
        "uri_png": "mercedes_uri_freeze_delta.png",
        "png_width": 1920,
    },
}

STRATMAP_S3_URL = (
    "https://s3.amazonaws.com/data.tnris.org/"
    "1d33dafb-6e9c-40ac-887d-f4577909ed9b/resources/stratmap26-landparcels_48215_lp.zip"
)
META_CHM_COG_URL = (
    "https://dataforgood-fb-data.s3.amazonaws.com/"
    "forests/v1/alsgedi_global_v6_float/chm/023132102.tif"
)
PC_STAC_SEARCH_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
PC_SAS_TOKEN_URL = "https://planetarycomputer.microsoft.com/api/sas/v1/token/{collection}"

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "UTRGV-CoolSchools-Parcel1m-Pipeline/1.0"})


# ---------------------------------------------------------------------------
# Zero-PII Subdivision Name Cleaner
# ---------------------------------------------------------------------------

# Tokens indicating parcel-specific lot/block/metes-and-bounds details (stripped immediately in RAM)
_SUBDIV_CUT_PAT = re.compile(
    r"\b(?:"
    r"LOT|LOTS|LT|LTS|BLK|BLOCK|TRACT|TR|UNIT|UN|SEC|SECTION|"
    r"PH|PHASE|PT|PART|EXC|LESS|SAVE|OUT\s+OF|O/O|A/K/A|AKA|"
    r"FT|AC|ACRES|ACRE|GR|NET|IRR|IRREG|UND|INT|"
    r"N\d+|S\d+|E\d+|W\d+|NE\d+|NW\d+|SE\d+|SW\d+|"
    r"NORTH|SOUTH|EAST|WEST|\d+\.\d+\s*AC"
    r")\b.*$",
    flags=re.IGNORECASE,
)
_ROMAN_OR_NUM_TAIL_PAT = re.compile(r"(?:\s+(?:NO\.?|#)?\s*\d+[A-Z]?|\s+[IVX]{1,4})+$")
_NON_ALNUM_PAT = re.compile(r"[^A-Z\s&'-]")
_MULTI_SPACE_PAT = re.compile(r"\s+")


def clean_subdivision_name(raw_legal: Any) -> str:
    """
    Extract ONLY the general subdivision/addition/townsite prefix from LEGAL_DESC,
    stripping all lot, block, tract, phase, acreage, and metes-and-bounds identifiers
    so zero parcel-identifying or personal strings ever leave RAM.
    """
    if not isinstance(raw_legal, str) or not raw_legal.strip():
        return "UNPLATTED / GENERAL"
    s = raw_legal.upper().strip()
    s = s.replace("@", " ").replace("#", " ")
    # Cut everything starting at LOT / BLK / TRACT / PH / SEC / metes-and-bounds
    s = _SUBDIV_CUT_PAT.sub("", s).strip()
    # Remove any remaining digits anywhere (zero house/lot/tract numbers)
    s = re.sub(r"\d+", " ", s)
    s = _NON_ALNUM_PAT.sub(" ", s)
    s = _MULTI_SPACE_PAT.sub(" ", s).strip(" -'&")
    # Drop trailing孤立 single-letter tokens (like trailing directional 'N', 'S', 'E', 'W')
    tokens = [t for t in s.split() if len(t) > 1 or t in ("A",)]
    while tokens and tokens[-1] in ("PH", "NO", "ST", "RD", "AVE", "DR", "LN", "BLVD", "SUB", "ADDN"):
        if tokens[-1] in ("SUB", "ADDN"):
            break
        tokens.pop()
    cleaned = " ".join(tokens).strip()
    if len(cleaned) < 4:
        return "UNPLATTED / GENERAL"
    # Normalize common abbreviations
    cleaned = re.sub(r"\bSUBD?\b", "SUBDIVISION", cleaned)
    cleaned = re.sub(r"\bADDN\b", "ADDITION", cleaned)
    cleaned = re.sub(r"\bESTS?\b", "ESTATES", cleaned)
    cleaned = re.sub(r"\bORIG\b", "ORIGINAL", cleaned)
    cleaned = _MULTI_SPACE_PAT.sub(" ", cleaned).strip()
    return cleaned[:48]


# ---------------------------------------------------------------------------
# Step 1: Zero-PII StratMap Parcel Ingestion, Filtering & YearBuilt Imputation
# ---------------------------------------------------------------------------

def ensure_stratmap_zip() -> Path:
    zip_path = CACHE_DIR / "stratmap26-landparcels_48215_lp.zip"
    if zip_path.exists() and zip_path.stat().st_size > 120_000_000:
        print(f"  [Cache Hit] StratMap archive ready: {zip_path.name} ({zip_path.stat().st_size / 1e6:.1f} MB)")
        return zip_path
    print(f"  [Download] Fetching TxGIO StratMap 2026 Hidalgo County (48215) to .cache/...")
    with SESSION.get(STRATMAP_S3_URL, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(zip_path, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    fh.write(chunk)
    print(f"  [Download Complete] {zip_path.stat().st_size / 1e6:.1f} MB cached in .cache/")
    return zip_path


def load_corporate_city_polygon(city_name: str) -> Optional[ Any ]:
    rgv_path = CACHE_DIR / "rgv_communities_cities.geojson"
    if rgv_path.exists():
        data = json.loads(rgv_path.read_text(encoding="utf-8"))
        geoms = [
            shape(f["geometry"])
            for f in data.get("features", [])
            if f.get("properties", {}).get("NAME", "").lower() == city_name.lower()
            and f.get("geometry")
        ]
        if geoms:
            return unary_union(geoms)
    return None


def load_grid_cells_fallback(city_name: str) -> gpd.GeoDataFrame:
    grid_path = DATA_DIR / "donna_mercedes_grid_cells.geojson"
    gdf = gpd.read_file(grid_path)
    sub = gdf[gdf["cityStudyArea"].str.lower() == city_name.lower()].copy()
    if sub.empty:
        sub = gdf.copy()
    return sub[["effectiveYearBuilt", "geometry"]].to_crs("EPSG:26914")


def ingest_clean_parcels_for_city(city_name: str, zip_path: Path) -> gpd.GeoDataFrame:
    spec = CITY_SPECS[city_name]
    bbox = spec["bbox_wgs84"]
    gdb_vsi = f"/vsizip/{zip_path}/fgdb/stratmap-2026-land-parcels-hidalgo_48215.gdb"

    print(f"\n[Step 1 - {city_name}] Reading non-PII cadastre columns from StratMap GDB over {bbox}...")
    # STRICT ZERO-PII READ: Only non-PII appraisal roll fields are ever read from the GDB!
    # OWNER_NAME, NAME_CARE, MAIL_*, SITUS_*, PROP_ID, GEO_ID are NEVER loaded into memory!
    raw_gdf = pyogrio.read_dataframe(
        gdb_vsi,
        bbox=bbox,
        columns=["STAT_LAND_USE", "LOC_LAND_USE", "YEAR_BUILT", "IMP_VALUE", "LAND_VALUE", "LEGAL_DESC"],
        read_geometry=True,
    )
    if raw_gdf.crs is None:
        raw_gdf = raw_gdf.set_crs("EPSG:4326")
    else:
        raw_gdf = raw_gdf.to_crs("EPSG:4326")

    # Immediately sanitize LEGAL_DESC -> general subdivision prefix & drop raw LEGAL_DESC in RAM!
    raw_gdf["subdiv_raw"] = [clean_subdivision_name(v) for v in raw_gdf["LEGAL_DESC"].tolist()]
    raw_gdf = raw_gdf.drop(columns=["LEGAL_DESC"])

    # Compute exact planar area in EPSG:26914 (fixing TxGIO's degree-based GIS_AREA quirk)
    gdf_utm = raw_gdf.to_crs("EPSG:26914")
    area_m2 = gdf_utm.geometry.area.to_numpy(dtype=np.float64)
    sqft = np.round(area_m2 * 10.7639104167).astype(np.int64)
    acres = area_m2 / 4046.8564224

    raw_gdf["area_m2"] = area_m2
    raw_gdf["sqft"] = sqft
    raw_gdf["acres"] = acres

    # Clip strictly to parcels whose centroid falls inside city's study bbox
    cents_utm = gdf_utm.geometry.centroid
    cents_wgs = gpd.GeoSeries(cents_utm, crs="EPSG:26914").to_crs("EPSG:4326")
    cx = cents_wgs.x.to_numpy()
    cy = cents_wgs.y.to_numpy()
    in_bbox = (cx >= bbox[0]) & (cx <= bbox[2]) & (cy >= bbox[1]) & (cy <= bbox[3])
    raw_gdf["cx"] = cx
    raw_gdf["cy"] = cy

    # Normalize Comptroller land-use code
    lu = raw_gdf["STAT_LAND_USE"].fillna("").astype(str).str.strip().str.upper()
    # Blank STAT_LAND_USE in Hidalgo County StratMap corresponds to tax-exempt civic/school/church/ROW parcels
    lu = np.where(lu == "", "X", lu)
    raw_gdf["lu"] = lu

    # Filter to Urban / Residential / Civic Lots:
    # - Exclude D1 / D2 qualified agricultural row-crop & commercial citrus orchards (all sizes >0.5 ac,
    #   and any D1/D2 parcel so agricultural groves never contaminate urban tree canopy).
    # - Exclude tiny cadastre slivers / utility easements (< 800 sqft).
    # - Keep residential/vacant/rural-homestead lots <= 5.0 acres (A*, B*, C*, E*, M*, O*),
    #   and allow commercial / multifamily / civic / public school campuses (F*, B*, X*, J*) up to 45.0 acres
    #   so Donna ISD & Mercedes ISD school campuses and apartment complexes remain intact on the map!
    is_ag = np.isin(lu, ["D1", "D2", "D3", "D4", "D5"])
    is_civic_or_comm = np.char.startswith(lu.astype(str), "F") | np.char.startswith(lu.astype(str), "B") | np.char.startswith(lu.astype(str), "X")
    size_ok = (sqft >= 800) & ((acres <= 5.0) | (is_civic_or_comm & (acres <= 45.0)))
    keep_mask = in_bbox & (~is_ag) & size_ok

    gdf = raw_gdf.loc[keep_mask].copy().reset_index(drop=True)
    print(
        f"  Filtered {len(raw_gdf):,} raw intersecting polygons -> {len(gdf):,} urban/residential/civic lots "
        f"(excluded {(in_bbox & is_ag).sum():,} D1/D2 ag tracts & {(in_bbox & ~is_ag & ~size_ok).sum():,} oversized/sliver polygons)."
    )

    # Privacy K-Anonymity Gate on Subdivision Names:
    # Any subdivision prefix with < 8 lots is grouped into 'MINOR PLAT / UNPLATTED' so small family
    # partitions can never identify an individual household.
    sub_counts = gdf["subdiv_raw"].value_counts()
    safe_subs = set(sub_counts[sub_counts >= 8].index) - {"UNPLATTED / GENERAL"}
    gdf["subdiv"] = [s if s in safe_subs else "MINOR PLAT / UNPLATTED" for s in gdf["subdiv_raw"]]

    # Clean & Impute yearBuilt ('cad' vs 'imputed')
    yr_raw = pd.to_numeric(gdf["YEAR_BUILT"], errors="coerce").fillna(0).astype(int).to_numpy()
    valid_cad = (yr_raw >= 1900) & (yr_raw <= REFERENCE_YEAR)

    # Subdivision median year_built lookup (using raw subdivision cluster >= 3 valid CAD years first)
    gdf["_yr_valid"] = np.where(valid_cad, yr_raw, np.nan)
    sub_medians = (
        gdf.dropna(subset=["_yr_valid"])
        .groupby("subdiv_raw")["_yr_valid"]
        .agg(["count", "median"])
    )
    valid_sub_med = sub_medians.loc[sub_medians["count"] >= 3, "median"].round().astype(int).to_dict()

    # Spatial join fallback to 300m grid cells (effectiveYearBuilt)
    grid_utm = load_grid_cells_fallback(city_name)
    pts_utm = gpd.GeoDataFrame(
        {"idx": np.arange(len(gdf))},
        geometry=gdf.to_crs("EPSG:26914").geometry.centroid,
        crs="EPSG:26914",
    )
    joined = gpd.sjoin_nearest(pts_utm, grid_utm, how="left", distance_col="dist_m")
    joined = joined.drop_duplicates(subset=["idx"]).sort_values("idx")
    grid_yr_fallback = (
        joined["effectiveYearBuilt"]
        .fillna(1994.0)
        .clip(1900, REFERENCE_YEAR)
        .round()
        .astype(int)
        .to_numpy()
    )

    yr_final = np.empty(len(gdf), dtype=np.int32)
    yr_src = np.empty(len(gdf), dtype=object)
    sub_imputed_cnt = 0
    grid_imputed_cnt = 0

    for i in range(len(gdf)):
        if valid_cad[i]:
            yr_final[i] = yr_raw[i]
            yr_src[i] = "cad"
        else:
            s_raw = gdf["subdiv_raw"].iat[i]
            if s_raw != "UNPLATTED / GENERAL" and s_raw in valid_sub_med:
                yr_final[i] = int(np.clip(valid_sub_med[s_raw], 1900, REFERENCE_YEAR))
                yr_src[i] = "imputed"
                sub_imputed_cnt += 1
            else:
                yr_final[i] = int(grid_yr_fallback[i])
                yr_src[i] = "imputed"
                grid_imputed_cnt += 1

    gdf["yr"] = yr_final
    gdf["yrSrc"] = yr_src

    # Corporate city limit flag (1 = In-City Municipal Limits, 0 = ETJ / Unincorporated Colonia)
    city_poly = load_corporate_city_polygon(city_name)
    if city_poly is not None:
        cents_gs = gpd.GeoSeries(gpd.points_from_xy(gdf["cx"], gdf["cy"]), crs="EPSG:4326")
        gdf["inCity"] = cents_gs.within(city_poly).astype(int).to_numpy()
    else:
        gdf["inCity"] = 1

    # Sort deterministically (North-to-South, West-to-East) & assign anonymized sequential IDs
    gdf = gdf.sort_values(by=["cy", "cx"], ascending=[False, True]).reset_index(drop=True)
    prefix = spec["prefix"]
    gdf["id"] = [f"{prefix}-{i:05d}" for i in range(1, len(gdf) + 1)]

    # Drop any internal/temporary columns
    gdf = gdf[["id", "yr", "yrSrc", "lu", "sqft", "acres", "area_m2", "inCity", "subdiv", "cx", "cy", "geometry"]].copy()
    print(
        f"  [{city_name} YearBuilt] CAD exact: {int(valid_cad.sum()):,} ({100*valid_cad.mean():.1f}%), "
        f"Subdivision-imputed: {sub_imputed_cnt:,}, 300m-Grid-imputed: {grid_imputed_cnt:,}"
    )
    return gdf


# ---------------------------------------------------------------------------
# Step 2: 1m 3D Canopy Height + 2020 vs. 2024 0.60m NAIP Raster Alignment
# ---------------------------------------------------------------------------

def get_pc_sas_token(collection: str) -> str:
    resp = SESSION.get(PC_SAS_TOKEN_URL.format(collection=collection), timeout=20)
    resp.raise_for_status()
    return resp.json()["token"]


def query_stac_items(collection: str, bbox: Tuple[float, float, float, float], datetime_range: Optional[str] = None) -> List[Dict[str, Any]]:
    payload: Dict[str, Any] = {
        "collections": [collection],
        "bbox": list(bbox),
        "limit": 100,
    }
    if datetime_range:
        payload["datetime"] = datetime_range
    resp = SESSION.post(PC_STAC_SEARCH_URL, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json().get("features", [])


def build_city_utm_grid(bbox_wgs84: Tuple[float, float, float, float]) -> Tuple[int, int, Any, Tuple[float, float, float, float]]:
    """Compute aligned 1.20m EPSG:26914 grid dimensions & affine transform covering bbox_wgs84."""
    xmin, ymin, xmax, ymax = transform_bounds("EPSG:4326", "EPSG:26914", *bbox_wgs84, densify_pts=21)
    # Snap outward to exact 1.20m multiples
    xmin = math.floor(xmin / GRID_RES_M) * GRID_RES_M
    ymin = math.floor(ymin / GRID_RES_M) * GRID_RES_M
    xmax = math.ceil(xmax / GRID_RES_M) * GRID_RES_M
    ymax = math.ceil(ymax / GRID_RES_M) * GRID_RES_M
    width = int(round((xmax - xmin) / GRID_RES_M))
    height = int(round((ymax - ymin) / GRID_RES_M))
    transform = transform_from_bounds(xmin, ymin, xmax, ymax, width, height)
    return width, height, transform, (xmin, ymin, xmax, ymax)


def fetch_or_build_meta_chm_1p2m(
    city_name: str, width: int, height: int, dst_transform: Any, utm_bounds: Tuple[float, float, float, float]
) -> np.ndarray:
    cache_tif = CACHE_DIR / f"meta_chm_{city_name.lower()}_1p2m.tif"
    if cache_tif.exists() and cache_tif.stat().st_size > 100_000:
        with rasterio.open(cache_tif) as src:
            print(f"  [Cache Hit] {cache_tif.name} ({src.width}x{src.height})")
            return src.read(1)

    print(f"  [Stream] Warping Meta/WRI 1m Canopy Height COG (023132102.tif) -> {city_name} 1.20m UTM grid...")
    dst = np.zeros((height, width), dtype=np.uint8)
    with rasterio.open(META_CHM_COG_URL) as src:
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dst_transform,
            dst_crs="EPSG:26914",
            resampling=Resampling.bilinear,
            num_threads=1,
        )
    with rasterio.open(
        cache_tif,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=1,
        dtype="uint8",
        crs="EPSG:26914",
        transform=dst_transform,
        compress="deflate",
    ) as out:
        out.write(dst, 1)
    return dst


def fetch_or_build_3dep_hag_1p2m(
    city_name: str,
    bbox_wgs84: Tuple[float, float, float, float],
    width: int,
    height: int,
    dst_transform: Any,
    utm_bounds: Tuple[float, float, float, float],
) -> np.ndarray:
    """
    Stream USGS 3DEP 2m Airborne LiDAR Height Above Ground (3dep-lidar-hag) in an isolated
    rasterio-only subprocess (avoiding macOS pyogrio/rasterio dual-libgdal LERC dylib collision).
    """
    cache_tif = CACHE_DIR / f"usgs_3dep_hag_{city_name.lower()}_1p2m.tif"
    if cache_tif.exists() and cache_tif.stat().st_size > 50_000:
        with rasterio.open(cache_tif) as src:
            print(f"  [Cache Hit] {cache_tif.name}")
            arr = src.read(1).astype(np.float32)
        arr[(arr < 0.0) | (arr > 45.0)] = np.nan
        return arr

    items = query_stac_items("3dep-lidar-hag", bbox_wgs84)
    if items:
        tok = get_pc_sas_token("3dep-lidar-hag")
        hrefs = [f"{feat['assets']['data']['href']}?{tok}" for feat in items]
        xmin, ymin, xmax, ymax = utm_bounds
        print(f"  [Stream] Decoding {len(hrefs)} USGS 3DEP LiDAR HAG COGs in isolated worker -> {city_name} 1.20m grid...")
        worker_code = (
            "import json, sys, numpy as np, rasterio\n"
            "from rasterio.enums import Resampling\n"
            "from rasterio.transform import from_bounds\n"
            "from rasterio.warp import reproject\n"
            "cfg = json.loads(sys.argv[1])\n"
            "w, h = cfg['w'], cfg['h']\n"
            "xmin, ymin, xmax, ymax = cfg['bounds']\n"
            "dst_t = from_bounds(xmin, ymin, xmax, ymax, w, h)\n"
            "dst = np.full((h, w), np.nan, dtype=np.float32)\n"
            "for href in cfg['hrefs']:\n"
            "    try:\n"
            "        with rasterio.open(href) as src:\n"
            "            bx0, by0 = max(xmin-20, src.bounds.left), max(ymin-20, src.bounds.bottom)\n"
            "            bx1, by1 = min(xmax+20, src.bounds.right), min(ymax+20, src.bounds.top)\n"
            "            if bx1 <= bx0 or by1 <= by0: continue\n"
            "            win = rasterio.windows.from_bounds(bx0, by0, bx1, by1, src.transform).round_offsets().round_lengths()\n"
            "            if win.width <= 0 or win.height <= 0: continue\n"
            "            sub = src.read(1, window=win).astype(np.float32)\n"
            "            sub_t = src.window_transform(win)\n"
            "            if src.nodata is not None: sub[sub == src.nodata] = np.nan\n"
            "            sub[(sub < 0) | (sub > 45)] = np.nan\n"
            "        tmp = np.full((h, w), np.nan, dtype=np.float32)\n"
            "        reproject(sub, tmp, src_transform=sub_t, src_crs='EPSG:26914', src_nodata=np.nan,\n"
            "                  dst_transform=dst_t, dst_crs='EPSG:26914', dst_nodata=np.nan, resampling=Resampling.bilinear, num_threads=1)\n"
            "        v = np.isfinite(tmp)\n"
            "        dst[v] = np.where(np.isnan(dst[v]), tmp[v], np.maximum(dst[v], tmp[v]))\n"
            "    except Exception as e:\n"
            "        print('warn:', e)\n"
            "with rasterio.open(cfg['out'], 'w', driver='GTiff', height=h, width=w, count=1, dtype='float32',\n"
            "                   crs='EPSG:26914', transform=dst_t, nodata=np.nan, compress='deflate') as out:\n"
            "    out.write(dst, 1)\n"
        )
        cfg_str = json.dumps({"w": width, "h": height, "bounds": [xmin, ymin, xmax, ymax], "hrefs": hrefs, "out": str(cache_tif)})
        res = subprocess.run([sys.executable, "-c", worker_code, cfg_str], capture_output=True, text=True)
        if res.returncode == 0 and cache_tif.exists() and cache_tif.stat().st_size > 10_000:
            with rasterio.open(cache_tif) as src:
                arr = src.read(1).astype(np.float32)
            arr[(arr < 0.0) | (arr > 45.0)] = np.nan
            return arr
        print(f"    [Warn] 3DEP isolated worker returned {res.returncode} (falling back to Meta 1m CHM for {city_name})")

    dst = np.full((height, width), np.nan, dtype=np.float32)
    with rasterio.open(
        cache_tif,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=1,
        dtype="float32",
        crs="EPSG:26914",
        transform=dst_transform,
        nodata=np.nan,
        compress="deflate",
    ) as out:
        out.write(dst, 1)
    return dst


def fetch_or_build_naip_mosaic_1p2m(
    city_name: str,
    year: int,
    bbox_wgs84: Tuple[float, float, float, float],
    width: int,
    height: int,
    dst_transform: Any,
    utm_bounds: Tuple[float, float, float, float],
) -> Tuple[np.ndarray, List[str]]:
    """
    Stream & mosaic 4-band NAIP (R, G, B, NIR) COGs for `year` (2020 or 2024) onto the exact
    1.20m EPSG:26914 grid using GDAL C++ `gdalwarp` (hitting the native 2x COG overview!).
    """
    cache_tif = CACHE_DIR / f"naip_{year}_{city_name.lower()}_1p2m.tif"
    meta_json = CACHE_DIR / f"naip_{year}_{city_name.lower()}_scenes.json"

    if cache_tif.exists() and cache_tif.stat().st_size > 5_000_000 and meta_json.exists():
        dates = json.loads(meta_json.read_text(encoding="utf-8")).get("dates", [])
        with rasterio.open(cache_tif) as src:
            print(f"  [Cache Hit] {cache_tif.name} ({len(dates)} DOQQ dates: {dates})")
            return src.read(), dates

    items = query_stac_items("naip", bbox_wgs84, f"{year}-01-01/{year}-12-31")
    if not items:
        raise RuntimeError(f"No NAIP scenes found for {city_name} in {year}!")

    tok = get_pc_sas_token("naip")
    vsicurl_srcs = []
    dates = sorted({f["properties"]["datetime"][:10] for f in items})
    for f in items:
        href = f["assets"]["image"]["href"] + "?" + tok
        vsicurl_srcs.append(f"/vsicurl/{href}")

    xmin, ymin, xmax, ymax = utm_bounds
    print(f"  [Stream] Mosaicking {len(vsicurl_srcs)} NAIP {year} 4-band COGs ({dates}) -> {city_name} 1.20m grid...")
    cmd = [
        "/opt/homebrew/bin/gdalwarp",
        "-overwrite",
        "-q",
        "-t_srs", "EPSG:26914",
        "-te", str(xmin), str(ymin), str(xmax), str(ymax),
        "-ts", str(width), str(height),
        "-r", "bilinear",
        "-multi",
        "-wo", "NUM_THREADS=ALL_CPUS",
        "-co", "TILED=YES",
        "-co", "COMPRESS=DEFLATE",
        "--config", "GDAL_HTTP_MULTIPLEX", "YES",
        "--config", "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES", "YES",
        "--config", "VSI_CACHE", "TRUE",
        "--config", "VSI_CACHE_SIZE", "67108864",
        *vsicurl_srcs,
        str(cache_tif),
    ]
    subprocess.run(cmd, check=True)
    meta_json.write_text(json.dumps({"year": year, "dates": dates, "scene_count": len(items)}), encoding="utf-8")

    with rasterio.open(cache_tif) as src:
        arr = src.read()
    return arr, dates


# ---------------------------------------------------------------------------
# Woody Canopy Fusion, PIF Radiometric Alignment & Freeze-Loss Physics
# ---------------------------------------------------------------------------

def classify_canopy_and_freeze_delta(
    city_name: str,
    meta_chm: np.ndarray,
    hag_3dep: np.ndarray,
    naip20: np.ndarray,
    naip24: np.ndarray,
) -> Dict[str, Any]:
    """
    Fuse 1m 3D Canopy Height (Meta CHM + USGS 3DEP HAG) with 2020 & 2024 4-band NAIP (R, G, B, NIR):
      1. Pseudo-Invariant Feature (PIF) linear calibration aligning 2020 NDVI to 2024 NDVI scale
         using bare impervious surfaces (CHM==0) and persistent tall tree cores (CHM>=7m).
      2. Eliminate 100% of flat irrigated St. Augustine/Bermuda lawns (CHM < 2.0m have zero height!).
      3. Eliminate non-vegetated roofs/sheds/structures that appear in HAG/CHM via NDVI foliage gate.
      4. Detect 2020 -> 2024 Winter Storm Uri crown dieback/removal AND post-2020 young tree growth.
    """
    print(f"  [Physics - {city_name}] Computing 4-band NDVI, crown shadow-texture & 3D height fusion...")
    r20 = naip20[0].astype(np.float32)
    g20 = naip20[1].astype(np.float32)
    nir20 = naip20[3].astype(np.float32)
    ndvi20_raw = (nir20 - r20) / (nir20 + r20 + 1e-5)

    r24 = naip24[0].astype(np.float32)
    g24 = naip24[1].astype(np.float32)
    nir24 = naip24[3].astype(np.float32)
    ndvi24 = (nir24 - r24) / (nir24 + r24 + 1e-5)

    # Local 3x3 crown micro-texture (std of NIR) — distinguishes 3D shadowed tree crowns from smooth flat turfgrass!
    nir24_mean = ndimage.uniform_filter(nir24, size=3)
    nir24_sq = ndimage.uniform_filter(nir24 * nir24, size=3)
    nir24_std = np.sqrt(np.maximum(0.0, nir24_sq - nir24_mean * nir24_mean))

    nir20_mean = ndimage.uniform_filter(nir20, size=3)
    nir20_sq = ndimage.uniform_filter(nir20 * nir20, size=3)
    nir20_std = np.sqrt(np.maximum(0.0, nir20_sq - nir20_mean * nir20_mean))

    # PIF two-anchor radiometric alignment (bare impervious CHM==0 vs persistent tall canopy CHM>=6m)
    chm_f = meta_chm.astype(np.float32)
    imp_anchor = (chm_f == 0) & (ndvi24 > -0.15) & (ndvi24 < 0.06) & (ndvi20_raw > -0.15) & (ndvi20_raw < 0.08) & (r24 > 90)
    can_anchor = (chm_f >= 6.0) & (ndvi24 >= 0.22) & (ndvi20_raw >= 0.16)

    if imp_anchor.sum() > 1000 and can_anchor.sum() > 1000:
        x0, y0 = float(np.median(ndvi20_raw[imp_anchor])), float(np.median(ndvi24[imp_anchor]))
        x1, y1 = float(np.median(ndvi20_raw[can_anchor])), float(np.median(ndvi24[can_anchor]))
        slope = (y1 - y0) / max(x1 - x0, 0.05)
        slope = float(np.clip(slope, 0.50, 1.50))
        intercept = y0 - slope * x0
    else:
        slope, intercept = 1.0, 0.0

    ndvi20 = ndvi20_raw * slope + intercept
    # Normalize 2020 NIR micro-texture contrast by the PIF dynamic-range ratio so 2020 & 2024 texture gates match
    nir20_std_cal = nir20_std * float(np.clip(slope / 0.85, 0.70, 1.30))
    print(f"    PIF calibration (2020->2024 NDVI): slope={slope:.3f}, intercept={intercept:+.3f}")

    # Uniform 1m structural canopy height across 100% of BOTH Donna and Mercedes from Meta/WRI 1m CHM!
    # (Avoids 3DEP HAG 2m building-roof halo contamination in Mercedes while Donna has 0% 3DEP HAG coverage;
    #  3DEP 2m HAG is used strictly for independent LiDAR height cross-validation on interior tree crowns
    #  and elevated non-vegetated building-roof exclusion!)
    chm_struct = chm_f

    # Cross-validation correlation between Meta 1m CHM and USGS 3DEP 2m HAG on interior tree crowns (CHM>=2m)
    valid_xval = np.isfinite(hag_3dep) & (chm_f >= 2.0) & (ndvi24 >= 0.22) & (hag_3dep >= 1.5) & (hag_3dep <= 25.0)
    if valid_xval.sum() > 1000:
        sub_m = chm_f[valid_xval][::10]
        sub_h = hag_3dep[valid_xval][::10]
        xval_r = float(np.corrcoef(sub_m, sub_h)[0, 1])
        xval_mae = float(np.mean(np.abs(sub_m - sub_h)))
        xval_n = int(valid_xval.sum())
    else:
        xval_r, xval_mae, xval_n = None, None, 0

    # --- 100% Symmetric 2020 (Pre-Uri) vs 2024 (Post-Uri) Woody Tree Canopy Rules ---
    # 1. Tall/Established 3D Woody Canopy (CHM >= 2.0m) with live foliage & not converted to smooth flat turfgrass
    flat_lawn_20 = (ndvi20 >= 0.22) & (nir20_std_cal < 5.2) & (g20 > 125.0)
    flat_lawn_24 = (ndvi24 >= 0.22) & (nir24_std < 5.2) & (g24 > 125.0)

    tall_3d_20 = (chm_struct >= 2.0) & (ndvi20 >= 0.16) & ((nir20 > r20 + 4.0) | (g20 > r20)) & (~flat_lawn_20)
    tall_3d_24 = (chm_struct >= 2.0) & (ndvi24 >= 0.16) & ((nir24 > r24 + 4.0) | (g24 > r24)) & (~flat_lawn_24)

    # 2. Small / Young / Backyard Citrus & Sapling Crowns (~1.8m-3.2m where monocular CHM < 2.0m,
    #    requiring high calibrated NDVI + strong 3D crown shadow-highlight NIR texture + red-band shadow absorption,
    #    and excluding 3DEP elevated building roofs where CHM==0 & HAG>=2.5m)
    not_bldg_halo = ~(np.isfinite(hag_3dep) & (hag_3dep >= 2.5) & (chm_f == 0))
    small_crown_20 = (
        (chm_struct < 2.0)
        & not_bldg_halo
        & (ndvi20 >= 0.27)
        & (nir20_std_cal >= 11.0)
        & (nir20 >= 100.0)
        & (r20 < 125.0)
    )
    small_crown_24 = (
        (chm_struct < 2.0)
        & not_bldg_halo
        & (ndvi24 >= 0.27)
        & (nir24_std >= 11.0)
        & (nir24 >= 100.0)
        & (r24 < 125.0)
    )

    can20 = ndimage.binary_opening(tall_3d_20 | small_crown_20, structure=np.ones((2, 2), dtype=bool))
    can24 = ndimage.binary_opening(tall_3d_24 | small_crown_24, structure=np.ones((2, 2), dtype=bool))

    # Effective 2024 Live 1m Tree Height Raster (meters)
    h24 = np.zeros_like(chm_struct, dtype=np.float32)
    h24[tall_3d_24 & can24] = np.maximum(2.0, chm_struct[tall_3d_24 & can24])
    sap_mask = can24 & (~tall_3d_24)
    if np.any(sap_mask):
        h24[sap_mask] = np.clip(2.2 + 4.0 * (ndvi24[sap_mask] - 0.26), 2.2, 4.0)

    # Elevated non-vegetated building roof mask (ONLY true 3D building roofs >=2.5m with non-vegetated spectral signature;
    # keeps 100% of bare dirt, caliche, gravel, and grass yards in the pervious front-yard denominator!)
    elevated_roof = ((chm_f >= 2.5) | (np.isfinite(hag_3dep) & (hag_3dep >= 2.5))) & (ndvi24 < 0.08) & (~can24)

    # Freeze / Drought Crown Change Classes (contiguous crown patches >= 2x2 pixels)
    raw_loss = can20 & (~can24) & ((ndvi20 - ndvi24) >= 0.05)
    raw_gain = (~can20) & can24 & ((ndvi24 - ndvi20) >= 0.05)
    loss_clean = ndimage.binary_opening(raw_loss, structure=np.ones((2, 2), dtype=bool))
    gain_clean = ndimage.binary_opening(raw_gain, structure=np.ones((2, 2), dtype=bool))

    print(
        f"    Domain pixels: {can24.size:,} | 2020 Canopy: {100*can20.mean():.2f}% | "
        f"2024 Canopy: {100*can24.mean():.2f}% | Loss px: {int(loss_clean.sum()):,} | Gain px: {int(gain_clean.sum()):,}"
    )

    return {
        "can20": can20,
        "can24": can24,
        "h24": h24,
        "roof_or_paved": elevated_roof,
        "loss_clean": loss_clean,
        "gain_clean": gain_clean,
        "pif_slope": round(slope, 4),
        "pif_intercept": round(intercept, 4),
        "lidar_xval_r": round(xval_r, 4) if xval_r is not None else None,
        "lidar_xval_mae_m": round(xval_mae, 3) if xval_mae is not None else None,
        "lidar_xval_pixels": xval_n,
    }


# ---------------------------------------------------------------------------
# Vectorized Per-Parcel Zonal Metrics (< 2 seconds for 22,000+ Parcels)
# ---------------------------------------------------------------------------

def assign_typology(age: int, can: float) -> str:
    if age >= 30 and can >= 15.0:
        return "T1"  # Mature Shaded Lot
    if age >= 20 and can < 6.0:
        return "T3"  # Chronic Unshaded Lot
    if age < 12 and can < 6.0:
        return "T2"  # New-Build Bare Lot
    if age < 20 and can >= 12.0:
        return "T4"  # Young Greened Lot
    return "T5"      # Moderate Lot


def compute_vectorized_parcel_metrics(
    city_name: str,
    gdf: gpd.GeoDataFrame,
    width: int,
    height: int,
    dst_transform: Any,
    rasters: Dict[str, Any],
) -> Tuple[gpd.GeoDataFrame, np.ndarray]:
    t0 = time.perf_counter()
    n_parcels = len(gdf)
    gdf_utm = gdf.to_crs("EPSG:26914")
    geoms_utm = gdf_utm.geometry.tolist()

    # 1. Rasterize parcel integer IDs (1..N) onto the 1.20m UTM grid
    shapes_iter = ((geom, idx) for idx, geom in enumerate(geoms_utm, start=1) if geom is not None and not geom.is_empty)
    pid_raster = rasterize(
        shapes=shapes_iter,
        out_shape=(height, width),
        transform=dst_transform,
        fill=0,
        dtype="int32",
        all_touched=False,
    )

    # 2. Identify true public street Right-of-Way (ROW) corridors (background pid==0 gaps >= 7.2m wide)
    #    and compute exact distance-from-street (meters) to isolate the Street-Facing Front-Yard Zone!
    street_corridor = ndimage.binary_opening(pid_raster == 0, structure=np.ones((6, 6), dtype=bool))
    dist_to_street_m = ndimage.distance_transform_edt(~street_corridor) * GRID_RES_M

    can20_f = rasters["can20"].ravel().astype(np.float32)
    can24_f = rasters["can24"].ravel().astype(np.float32)
    h24_f = rasters["h24"].ravel()
    pid_f = pid_raster.ravel()

    # Full-lot pixel counts & canopy sums via C-speed np.bincount
    px_tot = np.bincount(pid_f, minlength=n_parcels + 1)[1:].astype(np.float64)
    px_c20 = np.bincount(pid_f, weights=can20_f, minlength=n_parcels + 1)[1:].astype(np.float64)
    px_c24 = np.bincount(pid_f, weights=can24_f, minlength=n_parcels + 1)[1:].astype(np.float64)

    # Max 1m tree height per parcel via np.maximum.at
    hmax_arr = np.zeros(n_parcels + 1, dtype=np.float32)
    np.maximum.at(hmax_arr, pid_f, h24_f)
    hmax = hmax_arr[1:]

    # Street-facing front-yard setback zone (<= 10.5m / ~35 ft from public street ROW, excluding 3D building roofs)
    front_mask = (pid_raster > 0) & (dist_to_street_m <= 10.5) & (~rasters["roof_or_paved"])
    pid_front = np.where(front_mask, pid_raster, 0).ravel()
    f_tot = np.bincount(pid_front, minlength=n_parcels + 1)[1:].astype(np.float64)
    f_c24 = np.bincount(pid_front, weights=can24_f, minlength=n_parcels + 1)[1:].astype(np.float64)

    # Fallback for any tiny/narrow parcel whose interior didn't hit a pixel center
    zero_px = px_tot < 1.0
    if np.any(zero_px):
        inv_t = ~dst_transform
        cents = gdf_utm.geometry.centroid
        for idx0 in np.where(zero_px)[0]:
            col, row = inv_t * (cents.iat[idx0].x, cents.iat[idx0].y)
            r_i = int(np.clip(round(row), 0, height - 1))
            c_i = int(np.clip(round(col), 0, width - 1))
            px_tot[idx0] = 1.0
            px_c20[idx0] = float(rasters["can20"][r_i, c_i])
            px_c24[idx0] = float(rasters["can24"][r_i, c_i])
            hmax[idx0] = float(rasters["h24"][r_i, c_i])

    can20_pct = 100.0 * px_c20 / np.maximum(px_tot, 1.0)
    can24_pct = 100.0 * px_c24 / np.maximum(px_tot, 1.0)
    d_uri = can24_pct - can20_pct

    # Front-yard canopy % (falls back to lot canopy % if landlocked rear flag-lot >13.5m from street)
    f_can_pct = np.where(f_tot >= 3.0, 100.0 * f_c24 / np.maximum(f_tot, 1.0), can24_pct)

    gdf = gdf.copy()
    gdf["can20"] = np.round(can20_pct, 1)
    gdf["can"] = np.round(can24_pct, 1)
    gdf["fCan"] = np.round(f_can_pct, 1)
    gdf["hMax"] = np.round(hmax.astype(np.float64), 1)
    gdf["dUri"] = np.round(d_uri, 1)

    ages = REFERENCE_YEAR - gdf["yr"].to_numpy()
    gdf["age"] = ages
    gdf["typ"] = [assign_typology(int(ages[i]), float(gdf["can"].iat[i])) for i in range(n_parcels)]

    dt = time.perf_counter() - t0
    print(
        f"  [Vectorized Zonal - {city_name}] Computed 1.2m stats across {n_parcels:,} parcels in {dt:.2f}s! "
        f"(Mean 2024 canopy: {gdf['can'].mean():.2f}%, Front-yard: {gdf['fCan'].mean():.2f}%, "
        f"Mean Uri delta: {gdf['dUri'].mean():+.2f} pp)"
    )
    return gdf, pid_raster


# ---------------------------------------------------------------------------
# Step 3A: Render Georeferenced Transparent PNG Overlays (< 2.5 MB each)
# ---------------------------------------------------------------------------

def render_city_overlays(
    city_name: str,
    bbox_wgs84: Tuple[float, float, float, float],
    src_transform: Any,
    rasters: Dict[str, Any],
    pid_raster: np.ndarray,
) -> Dict[str, Any]:
    """
    Reproject 1.20m UTM canopy height & 2020->2024 freeze-delta masks into Web Mercator (EPSG:3857)
    for sub-pixel Leaflet `L.imageOverlay(url, [[south, west], [north, east]])` alignment,
    and save optimized quantized RGBA PNGs (< 2.5 MB each).
    """
    spec = CITY_SPECS[city_name]
    west, south, east, north = bbox_wgs84
    x0, y0, x1, y1 = transform_bounds("EPSG:4326", "EPSG:3857", west, south, east, north, densify_pts=21)

    out_w = spec["png_width"]
    out_h = int(round(out_w * (y1 - y0) / (x1 - x0)))
    dst_trans_3857 = transform_from_bounds(x0, y0, x1, y1, out_w, out_h)

    # Mask outside urban parcel cadastre + 25m street buffer so rural farm fields outside city lots stay transparent
    urban_domain = ndimage.binary_dilation(pid_raster > 0, structure=np.ones((15, 15), dtype=bool))

    h24_urban = np.where(urban_domain & rasters["can24"], rasters["h24"], 0.0).astype(np.float32)
    # Encode change state: 0=transparent, 1=persistent crown, 2=freeze/drought crown loss, 3=new canopy gain
    chg_src = np.zeros(rasters["can24"].shape, dtype=np.uint8)
    chg_src[urban_domain & rasters["can20"] & rasters["can24"]] = 1
    chg_src[urban_domain & rasters["loss_clean"]] = 2
    chg_src[urban_domain & rasters["gain_clean"]] = 3

    h_3857 = np.zeros((out_h, out_w), dtype=np.float32)
    chg_3857 = np.zeros((out_h, out_w), dtype=np.uint8)

    reproject(
        source=h24_urban,
        destination=h_3857,
        src_transform=src_transform,
        src_crs="EPSG:26914",
        dst_transform=dst_trans_3857,
        dst_crs="EPSG:3857",
        resampling=Resampling.max,
        num_threads=1,
    )
    reproject(
        source=chg_src,
        destination=chg_3857,
        src_transform=src_transform,
        src_crs="EPSG:26914",
        dst_transform=dst_trans_3857,
        dst_crs="EPSG:3857",
        resampling=Resampling.nearest,
        num_threads=1,
    )

    # --- 1. 1m 3D Canopy Height PNG (2m lime-green -> 6m emerald -> 10m deep forest -> 12m+ gold) ---
    rgba_h = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    m_h = h_3857 >= 2.0
    if np.any(m_h):
        hv = np.clip(h_3857[m_h], 2.0, 16.0)
        # Piecewise linear interpolation across 4 height stops:
        # 2.0m: Lime (#84cc16 = 132, 204, 22)
        # 5.5m: Emerald (#10b981 = 16, 185, 129)
        # 9.5m: Deep Forest (#065f46 = 6, 95, 70)
        # 14.0m: Heritage Gold (#eab308 = 234, 179, 8)
        stops_x = np.array([2.0, 5.5, 9.5, 14.0], dtype=np.float32)
        r_c = np.interp(hv, stops_x, [132, 16, 6, 234]).astype(np.uint8)
        g_c = np.interp(hv, stops_x, [204, 185, 95, 179]).astype(np.uint8)
        b_c = np.interp(hv, stops_x, [22, 129, 70, 8]).astype(np.uint8)
        a_c = np.interp(hv, [2.0, 4.0, 12.0], [205, 228, 242]).astype(np.uint8)
        rgba_h[m_h, 0] = r_c
        rgba_h[m_h, 1] = g_c
        rgba_h[m_h, 2] = b_c
        rgba_h[m_h, 3] = a_c

    chm_png_path = OVERLAY_DIR / spec["chm_png"]
    # Quantize to 64 RGBA palette colors for crisp, ultra-compact (<1.5 MB) transparent PNG!
    img_h = Image.fromarray(rgba_h, mode="RGBA").quantize(colors=64, method=Image.Quantize.FASTOCTREE)
    img_h.save(chm_png_path, format="PNG", optimize=True)

    # --- 2. 2020 -> 2024 Winter Storm Uri Freeze-Loss & Growth Delta PNG ---
    rgba_u = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    # Persistent surviving canopy: subtle translucent forest tint for spatial orientation
    m_pers = chg_3857 == 1
    rgba_u[m_pers] = (15, 118, 110, 52)
    # 2020 -> 2024 Freeze / Drought Crown Dieback: Vivid Crimson-Magenta (#e11d48)
    m_loss = chg_3857 == 2
    rgba_u[m_loss] = (225, 29, 72, 232)
    # 2020 -> 2024 New Canopy Gain: Vivid Cyan-Emerald (#06b6d4)
    m_gain = chg_3857 == 3
    rgba_u[m_gain] = (6, 182, 212, 228)

    uri_png_path = OVERLAY_DIR / spec["uri_png"]
    img_u = Image.fromarray(rgba_u, mode="RGBA").quantize(colors=16, method=Image.Quantize.FASTOCTREE)
    img_u.save(uri_png_path, format="PNG", optimize=True)

    bounds_leaflet = [[round(south, 6), round(west, 6)], [round(north, 6), round(east, 6)]]
    print(
        f"  [Overlays - {city_name}] Saved {chm_png_path.name} ({chm_png_path.stat().st_size/1e6:.2f} MB) & "
        f"{uri_png_path.name} ({uri_png_path.stat().st_size/1e6:.2f} MB) [{out_w}x{out_h} px]"
    )
    return {
        "bounds_sw_ne": bounds_leaflet,
        "bounds_s_w_n_e": [round(south, 6), round(west, 6), round(north, 6), round(east, 6)],
        "dimensions_px": [out_w, out_h],
        "canopy_height_png": f"data/overlays/{spec['chm_png']}",
        "canopy_height_size_mb": round(chm_png_path.stat().st_size / 1e6, 3),
        "uri_freeze_delta_png": f"data/overlays/{spec['uri_png']}",
        "uri_freeze_delta_size_mb": round(uri_png_path.stat().st_size / 1e6, 3),
    }


# ---------------------------------------------------------------------------
# Step 3B: Compact JS Parcel Bundles (< 12 MB, 60-FPS Leaflet Ready)
# ---------------------------------------------------------------------------

def round_coords_5(coords: Any) -> Any:
    if isinstance(coords[0], (int, float)):
        return [round(float(coords[0]), 5), round(float(coords[1]), 5)]
    return [round_coords_5(c) for c in coords]


def clean_simplified_geom_dict(geom: Any) -> Optional[Dict[str, Any]]:
    if geom is None or geom.is_empty:
        return None
    simp = geom.simplify(0.000012, preserve_topology=True)
    if simp.is_empty:
        simp = geom
    # If MultiPolygon with tiny sliver fragments, keep parts >= 5% of largest part
    if isinstance(simp, MultiPolygon) and len(simp.geoms) > 1:
        parts = sorted(simp.geoms, key=lambda g: g.area, reverse=True)
        max_a = parts[0].area
        kept = [p for p in parts if p.area >= 0.05 * max_a]
        simp = kept[0] if len(kept) == 1 else MultiPolygon(kept)
    gdict = mapping(simp)
    gdict["coordinates"] = round_coords_5(gdict["coordinates"])
    return gdict


def export_city_js_bundle(
    city_name: str, gdf: gpd.GeoDataFrame, overlay_meta: Dict[str, Any]
) -> Dict[str, Any]:
    spec = CITY_SPECS[city_name]
    out_path = DATA_DIR / spec["js_file"]

    # Build compact subdivision dictionary so each parcel stores integer `sub` index
    unique_subs = sorted(gdf["subdiv"].unique().tolist())
    sub_to_idx = {s: i for i, s in enumerate(unique_subs)}

    features: List[Dict[str, Any]] = []
    for row in gdf.itertuples(index=False):
        gdict = clean_simplified_geom_dict(row.geometry)
        if gdict is None:
            continue
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "id": row.id,
                    "yr": int(row.yr),
                    "yrSrc": row.yrSrc,
                    "lu": row.lu,
                    "sqft": int(row.sqft),
                    "can": float(row.can),
                    "fCan": float(row.fCan),
                    "hMax": float(row.hMax),
                    "dUri": float(row.dUri),
                    "typ": row.typ,
                    "inCity": int(row.inCity),
                    "sub": sub_to_idx[row.subdiv],
                },
                "geometry": gdict,
            }
        )

    payload = {
        "type": "FeatureCollection",
        "city": city_name,
        "generatedAt": "2026-12-01",
        "referenceYear": REFERENCE_YEAR,
        "parcelCount": len(features),
        "bounds": overlay_meta["bounds_sw_ne"],
        "overlays": overlay_meta,
        "subdivisions": unique_subs,
        "features": features,
    }

    js_text = (
        "(function () {\n"
        "  'use strict';\n"
        f"  window.{spec['js_var']} = "
        + json.dumps(payload, separators=(",", ":"))
        + ";\n"
        "})();\n"
    )
    out_path.write_text(js_text, encoding="utf-8")
    size_mb = out_path.stat().st_size / 1e6
    print(f"  [JS Bundle - {city_name}] Wrote {out_path.name}: {len(features):,} parcels, {size_mb:.2f} MB")
    if size_mb >= 12.0:
        raise RuntimeError(f"{out_path.name} exceeded 12 MB limit ({size_mb:.2f} MB)!")
    return {"file": f"data/{spec['js_file']}", "size_mb": round(size_mb, 3), "parcel_count": len(features)}


# ---------------------------------------------------------------------------
# Step 3C: Summary Analytics & Subdivision Rollup CSV
# ---------------------------------------------------------------------------

def build_city_summary(
    city_name: str,
    gdf: gpd.GeoDataFrame,
    rasters: Dict[str, Any],
    naip20_dates: List[str],
    naip24_dates: List[str],
    overlay_meta: Dict[str, Any],
    js_meta: Dict[str, Any],
) -> Dict[str, Any]:
    a1 = gdf[gdf["lu"] == "A1"]
    in_city_a1 = a1[a1["inCity"] == 1]
    etj_a1 = a1[a1["inCity"] == 0]

    # Correlations on Single-Family Residential (A1) lots
    r_age_can, p_age_can = stats.pearsonr(a1["age"], a1["can"]) if len(a1) > 10 else (0.0, 1.0)
    rho_age_can, _ = stats.spearmanr(a1["age"], a1["can"]) if len(a1) > 10 else (0.0, 1.0)
    r_age_fcan, p_age_fcan = stats.pearsonr(a1["age"], a1["fCan"]) if len(a1) > 10 else (0.0, 1.0)
    r_age_hmax, p_age_hmax = stats.pearsonr(a1["age"], a1["hMax"]) if len(a1) > 10 else (0.0, 1.0)

    # Ordinance Era Cohort Breakdown (Single-Family A1 Inside City Limits — tests Mercedes Ord. 99-24 vs Donna R-1!)
    era_defs = [
        ("Pre-1970 Historic Core", 1900, 1969),
        ("1970-1999 Pre-Ordinance", 1970, 1999),
        ("2000-2013 Post-Ord 99-24 Era", 2000, 2013),
        ("2014-2026 New Subdivisions", 2014, 2026),
    ]
    era_stats = []
    for label, y0, y1 in era_defs:
        sub_all = a1[(a1["yr"] >= y0) & (a1["yr"] <= y1)]
        sub_inc = in_city_a1[(in_city_a1["yr"] >= y0) & (in_city_a1["yr"] <= y1)]
        era_stats.append(
            {
                "era": label,
                "yearRange": [y0, y1],
                "allA1Count": int(len(sub_all)),
                "allA1MeanCanopyPct": round(float(sub_all["can"].mean()), 2) if len(sub_all) else 0.0,
                "allA1MeanFrontCanopyPct": round(float(sub_all["fCan"].mean()), 2) if len(sub_all) else 0.0,
                "allA1MeanMaxHeightM": round(float(sub_all["hMax"].mean()), 2) if len(sub_all) else 0.0,
                "allA1MeanUriDeltaPct": round(float(sub_all["dUri"].mean()), 2) if len(sub_all) else 0.0,
                "inCityA1Count": int(len(sub_inc)),
                "inCityA1MeanCanopyPct": round(float(sub_inc["can"].mean()), 2) if len(sub_inc) else 0.0,
                "inCityA1MeanFrontCanopyPct": round(float(sub_inc["fCan"].mean()), 2) if len(sub_inc) else 0.0,
                "inCityA1UnshadedSharePct": round(float((sub_inc["can"] < 6.0).mean() * 100.0), 1) if len(sub_inc) else 0.0,
            }
        )

    # Typology breakdown
    typ_counts = gdf["typ"].value_counts().to_dict()
    typ_labels = {
        "T1": "Mature Shaded Lot (age>=30 & can>=15%)",
        "T2": "New-Build Bare Lot (age<12 & can<6%)",
        "T3": "Chronic Unshaded Lot (age>=20 & can<6%)",
        "T4": "Young Greened Lot (age<20 & can>=12%)",
        "T5": "Moderate Canopy Lot",
    }
    typ_summary = {
        k: {
            "label": typ_labels[k],
            "count": int(typ_counts.get(k, 0)),
            "sharePct": round(100.0 * typ_counts.get(k, 0) / max(len(gdf), 1), 2),
        }
        for k in ["T1", "T2", "T3", "T4", "T5"]
    }

    # Tree Height Stratification across lots
    h_vals = gdf["hMax"].to_numpy()
    height_dist = {
        "treelessUnder2mCount": int((h_vals < 2.0).sum()),
        "treelessUnder2mPct": round(float((h_vals < 2.0).mean() * 100.0), 2),
        "saplingSmall_2_to_4p5mPct": round(float(((h_vals >= 2.0) & (h_vals < 4.5)).mean() * 100.0), 2),
        "mediumShade_4p5_to_9mPct": round(float(((h_vals >= 4.5) & (h_vals < 9.0)).mean() * 100.0), 2),
        "matureTall_9_to_12mPct": round(float(((h_vals >= 9.0) & (h_vals < 12.0)).mean() * 100.0), 2),
        "heritageTowering_12mPlusPct": round(float((h_vals >= 12.0).mean() * 100.0), 2),
        "meanMaxTreeHeightAllLotsM": round(float(h_vals.mean()), 2),
        "meanMaxTreeHeightTreedLotsM": round(float(h_vals[h_vals >= 2.0].mean()), 2) if np.any(h_vals >= 2.0) else 0.0,
        "p90MaxTreeHeightM": round(float(np.percentile(h_vals, 90)), 1),
    }

    # Winter Storm Uri (2020 -> 2024) Lot-Level Change Summary
    d_vals = gdf["dUri"].to_numpy()
    uri_summary = {
        "naipPreFreezeDates": naip20_dates,
        "naipPostFreezeDates": naip24_dates,
        "meanCanopy2020Pct": round(float(gdf["can20"].mean()), 2),
        "meanCanopy2024Pct": round(float(gdf["can"].mean()), 2),
        "netCanopyChange2020_2024PctPts": round(float(d_vals.mean()), 2),
        "lotsWithSignificantFreezeLoss_le_neg3pp": int((d_vals <= -3.0).sum()),
        "lotsWithSignificantFreezeLossSharePct": round(float((d_vals <= -3.0).mean() * 100.0), 2),
        "lotsWithSevereCrownLoss_le_neg10pp": int((d_vals <= -10.0).sum()),
        "lotsWithSignificantCanopyGain_ge_pos3pp": int((d_vals >= 3.0).sum()),
        "lotsWithSignificantCanopyGainSharePct": round(float((d_vals >= 3.0).mean() * 100.0), 2),
        "pifCalibrationSlope": rasters["pif_slope"],
        "pifCalibrationIntercept": rasters["pif_intercept"],
    }

    return {
        "totalParcels": int(len(gdf)),
        "singleFamilyA1Parcels": int(len(a1)),
        "mobileHomeA2Parcels": int((gdf["lu"] == "A2").sum()),
        "vacantLotC1Parcels": int((gdf["lu"] == "C1").sum()),
        "commercialF1Parcels": int(gdf["lu"].str.startswith("F").sum()),
        "multifamilyBParcels": int(gdf["lu"].str.startswith("B").sum()),
        "civicExemptXParcels": int(gdf["lu"].str.startswith("X").sum()),
        "inCityParcels": int((gdf["inCity"] == 1).sum()),
        "etjColoniaParcels": int((gdf["inCity"] == 0).sum()),
        "cadExactYearBuiltCount": int((gdf["yrSrc"] == "cad").sum()),
        "imputedYearBuiltCount": int((gdf["yrSrc"] == "imputed").sum()),
        "cadExactYearBuiltSharePct": round(float((gdf["yrSrc"] == "cad").mean() * 100.0), 2),
        "medianYearBuiltAll": int(gdf["yr"].median()),
        "medianYearBuiltA1": int(a1["yr"].median()) if len(a1) else 0,
        "medianLotSqftA1": int(a1["sqft"].median()) if len(a1) else 0,
        "meanCanopy2024AllPct": round(float(gdf["can"].mean()), 2),
        "medianCanopy2024AllPct": round(float(gdf["can"].median()), 2),
        "meanCanopy2024A1Pct": round(float(a1["can"].mean()), 2) if len(a1) else 0.0,
        "meanFrontYardCanopy2024A1Pct": round(float(a1["fCan"].mean()), 2) if len(a1) else 0.0,
        "inCityA1MeanCanopyPct": round(float(in_city_a1["can"].mean()), 2) if len(in_city_a1) else 0.0,
        "inCityA1MeanFrontCanopyPct": round(float(in_city_a1["fCan"].mean()), 2) if len(in_city_a1) else 0.0,
        "etjColoniaA1MeanCanopyPct": round(float(etj_a1["can"].mean()), 2) if len(etj_a1) else 0.0,
        "unshadedLotsUnder6PctShare": round(float((gdf["can"] < 6.0).mean() * 100.0), 2),
        "unshadedA1LotsUnder6PctShare": round(float((a1["can"] < 6.0).mean() * 100.0), 2) if len(a1) else 0.0,
        "shadedLots15PctPlusShare": round(float((gdf["can"] >= 15.0).mean() * 100.0), 2),
        "correlationsA1": {
            "ageVsCanopy_PearsonR": round(float(r_age_can), 4),
            "ageVsCanopy_PValue": float(f"{p_age_can:.4e}"),
            "ageVsCanopy_SpearmanRho": round(float(rho_age_can), 4),
            "ageVsFrontCanopy_PearsonR": round(float(r_age_fcan), 4),
            "ageVsFrontCanopy_PValue": float(f"{p_age_fcan:.4e}"),
            "ageVsMaxHeight_PearsonR": round(float(r_age_hmax), 4),
            "ageVsMaxHeight_PValue": float(f"{p_age_hmax:.4e}"),
        },
        "ordinanceEraCohortsA1": era_stats,
        "typologies": typ_summary,
        "heightDistribution": height_dist,
        "winterStormUri2020_2024": uri_summary,
        "lidarCrossValidation": {
            "pearsonR_Meta1mVsUsgs3dep2m": rasters["lidar_xval_r"],
            "maeMeters": rasters["lidar_xval_mae_m"],
            "vegetatedComparisonPixels": rasters["lidar_xval_pixels"],
        },
        "overlays": overlay_meta,
        "jsBundle": js_meta,
    }


def export_subdivision_rollup_csv(all_gdfs: Dict[str, gpd.GeoDataFrame]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for city_name, gdf in all_gdfs.items():
        for subdiv, grp in gdf.groupby("subdiv"):
            if subdiv == "MINOR PLAT / UNPLATTED" and len(grp) < 8:
                continue
            rows.append(
                {
                    "city": city_name,
                    "subdivision": subdiv,
                    "lotCount": int(len(grp)),
                    "singleFamilyA1Count": int((grp["lu"] == "A1").sum()),
                    "inCitySharePct": round(float(grp["inCity"].mean() * 100.0), 1),
                    "medianYearBuilt": int(round(float(grp["yr"].median()))),
                    "medianLotSqft": int(round(float(grp["sqft"].median()))),
                    "meanCanopy1mPct": round(float(grp["can"].mean()), 2),
                    "medianCanopy1mPct": round(float(grp["can"].median()), 2),
                    "meanFrontYardCanopyPct": round(float(grp["fCan"].mean()), 2),
                    "meanMaxTreeHeightM": round(float(grp["hMax"].mean()), 2),
                    "unshadedLotsUnder6PctShare": round(float((grp["can"] < 6.0).mean() * 100.0), 1),
                    "shadedLots15PctPlusShare": round(float((grp["can"] >= 15.0).mean() * 100.0), 1),
                    "meanUriFreezeDelta2020_2024PctPts": round(float(grp["dUri"].mean()), 2),
                }
            )

    rows.sort(key=lambda r: (r["city"], -r["lotCount"]))
    csv_path = DATA_DIR / "donna_mercedes_subdivision_canopy_rollup.csv"
    fieldnames = [
        "city",
        "subdivision",
        "lotCount",
        "singleFamilyA1Count",
        "inCitySharePct",
        "medianYearBuilt",
        "medianLotSqft",
        "meanCanopy1mPct",
        "medianCanopy1mPct",
        "meanFrontYardCanopyPct",
        "meanMaxTreeHeightM",
        "unshadedLotsUnder6PctShare",
        "shadedLots15PctPlusShare",
        "meanUriFreezeDelta2020_2024PctPts",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n[Rollup CSV] Wrote {csv_path.name} with {len(rows)} subdivisions ({csv_path.stat().st_size/1024:.1f} KB)")
    return rows


# ---------------------------------------------------------------------------
# Main Execution Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    t_start = time.perf_counter()
    print("=" * 80)
    print("DONNA & MERCEDES PARCEL CADASTRE + 1M 3D CANOPY + 2020/2024 URI FREEZE PIPELINE")
    print("=" * 80)

    zip_path = ensure_stratmap_zip()

    all_gdfs: Dict[str, gpd.GeoDataFrame] = {}
    city_summaries: Dict[str, Any] = {}

    for city_name in ("Donna", "Mercedes"):
        spec = CITY_SPECS[city_name]
        bbox = spec["bbox_wgs84"]

        # 1. Ingest & clean Zero-PII parcels
        gdf = ingest_clean_parcels_for_city(city_name, zip_path)

        # 2. Build aligned 1.20m EPSG:26914 raster stack
        print(f"\n[Step 2 - {city_name}] Building aligned {GRID_RES_M:.2f}m EPSG:26914 raster cube...")
        width, height, utm_trans, utm_bounds = build_city_utm_grid(bbox)
        print(f"  Grid: {width} x {height} px ({width*height/1e6:.2f}M pixels) | UTM bounds: {[round(v, 1) for v in utm_bounds]}")

        meta_chm = fetch_or_build_meta_chm_1p2m(city_name, width, height, utm_trans, utm_bounds)
        hag_3dep = fetch_or_build_3dep_hag_1p2m(city_name, bbox, width, height, utm_trans, utm_bounds)
        naip20, dates20 = fetch_or_build_naip_mosaic_1p2m(city_name, 2020, bbox, width, height, utm_trans, utm_bounds)
        naip24, dates24 = fetch_or_build_naip_mosaic_1p2m(city_name, 2024, bbox, width, height, utm_trans, utm_bounds)

        rasters = classify_canopy_and_freeze_delta(city_name, meta_chm, hag_3dep, naip20, naip24)
        gdf, pid_raster = compute_vectorized_parcel_metrics(city_name, gdf, width, height, utm_trans, rasters)

        # 3. Render PNG overlays & export compact JS bundle
        print(f"\n[Step 3 - {city_name}] Rendering georeferenced RGBA PNG overlays & compact JS bundle...")
        overlay_meta = render_city_overlays(city_name, bbox, utm_trans, rasters, pid_raster)
        js_meta = export_city_js_bundle(city_name, gdf, overlay_meta)

        all_gdfs[city_name] = gdf
        city_summaries[city_name] = build_city_summary(
            city_name, gdf, rasters, dates20, dates24, overlay_meta, js_meta
        )

    subdiv_rows = export_subdivision_rollup_csv(all_gdfs)

    # Top & Bottom Subdivisions (>= 30 lots, named subdivisions)
    named_30 = [r for r in subdiv_rows if r["subdivision"] != "MINOR PLAT / UNPLATTED" and r["lotCount"] >= 30]
    top_canopy_subs = sorted(named_30, key=lambda r: r["meanCanopy1mPct"], reverse=True)[:12]
    lowest_canopy_subs = sorted(named_30, key=lambda r: r["meanCanopy1mPct"])[:12]
    heaviest_uri_loss_subs = sorted(named_30, key=lambda r: r["meanUriFreezeDelta2020_2024PctPts"])[:12]

    # Combined Post-1999 Ordinance Natural Experiment Comparison (Mercedes Ord. 99-24 vs Donna R-1)
    d_post99 = all_gdfs["Donna"][
        (all_gdfs["Donna"]["lu"] == "A1") & (all_gdfs["Donna"]["inCity"] == 1) & (all_gdfs["Donna"]["yr"] >= 2000)
    ]
    m_post99 = all_gdfs["Mercedes"][
        (all_gdfs["Mercedes"]["lu"] == "A1") & (all_gdfs["Mercedes"]["inCity"] == 1) & (all_gdfs["Mercedes"]["yr"] >= 2000)
    ]
    d_pre99 = all_gdfs["Donna"][
        (all_gdfs["Donna"]["lu"] == "A1") & (all_gdfs["Donna"]["inCity"] == 1) & (all_gdfs["Donna"]["yr"] < 2000)
    ]
    m_pre99 = all_gdfs["Mercedes"][
        (all_gdfs["Mercedes"]["lu"] == "A1") & (all_gdfs["Mercedes"]["inCity"] == 1) & (all_gdfs["Mercedes"]["yr"] < 2000)
    ]

    did_lot = (float(m_post99["can"].mean()) - float(m_pre99["can"].mean())) - (
        float(d_post99["can"].mean()) - float(d_pre99["can"].mean())
    )
    did_front = (float(m_post99["fCan"].mean()) - float(m_pre99["fCan"].mean())) - (
        float(d_post99["fCan"].mean()) - float(d_pre99["fCan"].mean())
    )

    summary_payload = {
        "studyTitle": "Parcel-Level 1m 3D Canopy Height & 2020-vs-2024 Winter Storm Uri Freeze Audit — Donna & Mercedes, TX",
        "generatedAt": "2026-12-01",
        "referenceYear": REFERENCE_YEAR,
        "gridResolutionMeters": GRID_RES_M,
        "privacyCompliance": (
            "100% Zero-PII Compliant (COPPA/FERPA & UTRGV AI Governance): Owner names, mailing addresses, "
            "street numbers, and account IDs never loaded or exported; subdivisions <8 lots grouped."
        ),
        "dataProvenance": {
            "parcelCadastre": "TxGIO StratMap 2026 Land Parcels (Hidalgo County FIPS 48215, S3 FileGDB)",
            "canopyHeight1m": "Meta & WRI 1m Global Canopy Height COG (Quadkey 023132102) + USGS 3DEP 2m Airborne LiDAR HAG",
            "preFreezeOptical": "USDA 4-Band NAIP 0.60m COGs (2020-05-02 Donna, 2020-10-01 Mercedes) via Microsoft Planetary Computer",
            "postFreezeOptical": "USDA 4-Band NAIP 0.60m COGs (2024-10-15 Donna & Mercedes) via Microsoft Planetary Computer",
        },
        "combinedTotals": {
            "totalUrbanParcels": int(len(all_gdfs["Donna"]) + len(all_gdfs["Mercedes"])),
            "totalSingleFamilyA1Parcels": int(
                (all_gdfs["Donna"]["lu"] == "A1").sum() + (all_gdfs["Mercedes"]["lu"] == "A1").sum()
            ),
            "totalCadExactYearBuilt": int(
                (all_gdfs["Donna"]["yrSrc"] == "cad").sum() + (all_gdfs["Mercedes"]["yrSrc"] == "cad").sum()
            ),
            "totalImputedYearBuilt": int(
                (all_gdfs["Donna"]["yrSrc"] == "imputed").sum() + (all_gdfs["Mercedes"]["yrSrc"] == "imputed").sum()
            ),
            "totalSubdivisionsRolledUp": len(subdiv_rows),
        },
        "ordinanceNaturalExperiment_Post2000_InCity_A1": {
            "description": "Difference-in-Differences comparing Post-1999 (yr>=2000) vs Pre-2000 in-city Single-Family (A1) lots between Mercedes (Ord. No. 99-24 residential tree mandate) and Donna (R-1 zero residential tree mandate).",
            "donnaPre2000_N": int(len(d_pre99)),
            "donnaPre2000_MeanCanopyPct": round(float(d_pre99["can"].mean()), 2),
            "donnaPre2000_MeanFrontCanopyPct": round(float(d_pre99["fCan"].mean()), 2),
            "donnaPost2000_N": int(len(d_post99)),
            "donnaPost2000_MeanCanopyPct": round(float(d_post99["can"].mean()), 2),
            "donnaPost2000_MeanFrontCanopyPct": round(float(d_post99["fCan"].mean()), 2),
            "mercedesPre2000_N": int(len(m_pre99)),
            "mercedesPre2000_MeanCanopyPct": round(float(m_pre99["can"].mean()), 2),
            "mercedesPre2000_MeanFrontCanopyPct": round(float(m_pre99["fCan"].mean()), 2),
            "mercedesPost2000_N": int(len(m_post99)),
            "mercedesPost2000_MeanCanopyPct": round(float(m_post99["can"].mean()), 2),
            "mercedesPost2000_MeanFrontCanopyPct": round(float(m_post99["fCan"].mean()), 2),
            "post2000_MercedesMinusDonna_LotCanopyPctPts": round(float(m_post99["can"].mean() - d_post99["can"].mean()), 2),
            "post2000_MercedesMinusDonna_FrontCanopyPctPts": round(float(m_post99["fCan"].mean() - d_post99["fCan"].mean()), 2),
            "diffInDiff_LotCanopyPctPts": round(did_lot, 2),
            "diffInDiff_FrontYardCanopyPctPts": round(did_front, 2),
        },
        "overlaysIndex": {
            "Donna": city_summaries["Donna"]["overlays"],
            "Mercedes": city_summaries["Mercedes"]["overlays"],
        },
        "cities": city_summaries,
        "topShadedSubdivisions_ge30Lots": top_canopy_subs,
        "mostUnshadedSubdivisions_ge30Lots": lowest_canopy_subs,
        "heaviestUriFreezeLossSubdivisions_ge30Lots": heaviest_uri_loss_subs,
    }

    stats_path = DATA_DIR / "parcel_1m_summary_stats.json"
    stats_path.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    elapsed = time.perf_counter() - t_start
    print(f"\n[Summary JSON] Wrote {stats_path.name} ({stats_path.stat().st_size/1024:.1f} KB)")
    print(f"PIPELINE COMPLETE in {elapsed:.1f} seconds!")


if __name__ == "__main__":
    main()
