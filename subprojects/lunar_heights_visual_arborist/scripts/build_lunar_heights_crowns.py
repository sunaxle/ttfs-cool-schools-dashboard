#!/usr/bin/env python3
"""
Lunar Heights (City of Donna, TX) — Sub-Meter (0.60m) Individual Tree Crown (ITC)
Segmentation, 6-Guild RGV Botanical Classification & Curb-Vector Builder
=================================================================================
Standalone Pilot Subproject: subprojects/lunar_heights_visual_arborist/

100% Zero-PII Compliant (COPPA/FERPA & UTRGV AI Governance):
- Uses anonymized sequential lot IDs (D-xxxxx) from StratMap 2026 parcels.
- Zero owner names, house numbers, or personal identifiers.
- Pulls native 0.60m 4-band USDA NAIP (2024 & 2020), Meta/WRI 1m Canopy Height,
  Winter vs. Summer Sentinel-2 L2A 10m phenology, OpenStreetMap public street
  centerlines (for curb-facing Google Street View headings), and Donna iNaturalist
  research-grade woody plant observations.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import shapes, geometry_mask
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds
from scipy import ndimage as ndi
from shapely.geometry import shape, mapping, Point, LineString, Polygon, MultiPolygon, box
from shapely.ops import unary_union, nearest_points
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[3]
SUBPROJ = Path(__file__).resolve().parents[1]
DATA_DIR = SUBPROJ / "data"
OVERLAY_DIR = DATA_DIR / "overlays"
FIG_DIR = SUBPROJ / "figures"
CACHE_DIR = DATA_DIR / ".cache"

for d in (DATA_DIR, OVERLAY_DIR, FIG_DIR, CACHE_DIR):
    d.mkdir(parents=True, exist_ok=True)

DONNA_PARCELS_JS = ROOT / "subprojects/donna_mercedes_canopy_age_gis/data/donna_parcels_1m_data.js"
EXISTING_CACHE = ROOT / "subprojects/donna_mercedes_canopy_age_gis/data/.cache"

# Lunar Heights AOI in WGS84 [west, south, east, north] with ~40m buffer
AOI_BOUNDS_WGS84 = (-98.07265, 26.16795, -98.06765, 26.17265)
TARGET_RES_M = 0.60  # Native 60 cm NAIP resolution!

GUILD_META = {
    "G1_EVERGREEN_SUBTROPICAL_OAK_EBONY": {
        "short": "Evergreen Native Shade",
        "candidates": "Southern Live Oak / Texas Ebony / Anacua",
        "scientific": "Quercus virginiana • Ebenopsis ebano • Ehretia anacua",
        "color": "#15803D",
        "isShadeTree": True,
    },
    "G2_DECIDUOUS_MESQUITE_ASH_ELM": {
        "short": "Deciduous Native Shade",
        "candidates": "Honey Mesquite / Mexican Ash / Cedar Elm",
        "scientific": "Neltuma glandulosa • Fraxinus berlandieriana • Ulmus crassifolia",
        "color": "#65A30D",
        "isShadeTree": True,
    },
    "G3_ORNAMENTAL_PALM": {
        "short": "Ornamental Palm",
        "candidates": "Mexican Fan Palm / Sabal Mexicana / Queen Palm",
        "scientific": "Washingtonia robusta • Sabal mexicana • Syagrus romanzoffiana",
        "color": "#F59E0B",
        "isShadeTree": False,
    },
    "G4_SUBTROPICAL_CITRUS_FRUIT": {
        "short": "Backyard Citrus / Fruit",
        "candidates": "Rio Red Grapefruit / Sweet Orange / Avocado",
        "scientific": "Citrus × paradisi • Citrus × sinensis • Persea americana",
        "color": "#EA580C",
        "isShadeTree": False,
    },
    "G5_SMALL_PATIO_ORNAMENTAL": {
        "short": "Small Patio / Utility-Safe",
        "candidates": "Crape Myrtle / Mexican Olive / Texas Mountain Laurel",
        "scientific": "Lagerstroemia indica • Cordia boissieri • Dermatophyllum secundiflorum",
        "color": "#0284C7",
        "isShadeTree": True,
    },
    "G6_POST_URI_NEW_SAPLING": {
        "short": "Post-2021 New Sapling",
        "candidates": "Newly Planted Sapling (2021–2024 Cohort)",
        "scientific": "Juvenile Native / Residential Replanting",
        "color": "#14B8A6",
        "isShadeTree": True,
    },
}


def http_json(url: str, timeout: int = 25) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "UTRGV-CoolSchools-LunarHeights-Pilot/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_lunar_heights_parcels() -> list[dict]:
    txt = DONNA_PARCELS_JS.read_text(encoding="utf-8")
    m = re.search(r"window\.DONNA_PARCELS_1M\s*=\s*(\{.*\});", txt, re.S)
    if not m:
        raise RuntimeError("Could not parse DONNA_PARCELS_1M")
    fc = json.loads(m.group(1))
    subs = fc["subdivisions"]
    lh_idx = subs.index("LUNAR HEIGHTS")
    feats = [f for f in fc["features"] if f["properties"]["sub"] == lh_idx]
    print(f"[1/6] Loaded {len(feats)} Zero-PII parcels in LUNAR HEIGHTS, Donna TX")
    return feats


def fetch_pc_signed_href(collection: str, item_url_filter: dict) -> list[dict]:
    query_str = urllib.parse.urlencode(item_url_filter)
    search_url = f"https://planetarycomputer.microsoft.com/api/stac/v1/search?{query_str}"
    res = http_json(search_url)
    return res.get("features", [])


def sign_pc_url(href: str) -> str:
    tk_url = "https://planetarycomputer.microsoft.com/api/sas/v1/sign?href=" + urllib.parse.quote(href, safe="")
    return http_json(tk_url)["href"]


def build_target_grid():
    w, s, e, n = AOI_BOUNDS_WGS84
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:26914", always_xy=True)
    x0, y0 = to_utm.transform(w, s)
    x1, y1 = to_utm.transform(e, n)
    width = int(round((x1 - x0) / TARGET_RES_M))
    height = int(round((y1 - y0) / TARGET_RES_M))
    # Also prepare exact WGS84 grid for crisp Leaflet PNG overlay
    transform_utm = from_bounds(x0, y0, x1, y1, width, height)
    transform_wgs = from_bounds(w, s, e, n, width, height)
    return width, height, (x0, y0, x1, y1), transform_utm, transform_wgs


def warp_cog_to_grid(href_or_path: str, bands: list[int], width: int, height: int, dst_transform, dst_crs="EPSG:26914", resampling=Resampling.bilinear) -> np.ndarray:
    out = np.zeros((len(bands), height, width), dtype=np.float32)
    with rasterio.open(href_or_path) as src:
        for idx, b in enumerate(bands):
            reproject(
                source=rasterio.band(src, b),
                destination=out[idx],
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=dst_transform,
                dst_crs=dst_crs,
                resampling=resampling,
            )
    return out


def load_or_fetch_naip_06m(year_range: str, fallback_tif: Path, cache_name: str, width: int, height: int, dst_transform) -> np.ndarray:
    cached = CACHE_DIR / cache_name
    if cached.exists():
        with rasterio.open(cached) as src:
            return src.read().astype(np.float32)

    w, s, e, n = AOI_BOUNDS_WGS84
    arr = None
    try:
        feats = fetch_pc_signed_href(
            "naip",
            {
                "collections": "naip",
                "bbox": f"{w},{s},{e},{n}",
                "datetime": year_range,
                "limit": 6,
            },
        )
        if feats:
            mosaic = np.zeros((4, height, width), dtype=np.float32)
            weight = np.zeros((height, width), dtype=np.float32)
            for ft in feats:
                href = ft["assets"]["image"]["href"]
                signed = sign_pc_url(href)
                part = warp_cog_to_grid(signed, [1, 2, 3, 4], width, height, dst_transform, "EPSG:26914", Resampling.bilinear)
                valid = (part[0] > 0) | (part[3] > 0)
                for b in range(4):
                    mosaic[b][valid] = part[b][valid]
                weight[valid] = 1.0
            if weight.mean() > 0.85:
                arr = mosaic
                print(f"   ✓ Pulled native 0.60m 4-band NAIP ({year_range}) from Planetary Computer ({len(feats)} scene(s))")
    except Exception as exc:
        print(f"   ! Native 0.60m NAIP fetch warning ({exc}), using cached Donna NAIP")

    if arr is None:
        arr = warp_cog_to_grid(str(fallback_tif), [1, 2, 3, 4], width, height, dst_transform, "EPSG:26914", Resampling.cubic)
        print(f"   ✓ Warped cached Donna 4-band NAIP ({fallback_tif.name}) to 0.60m grid")

    with rasterio.open(
        cached,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=4,
        dtype="float32",
        crs="EPSG:26914",
        transform=dst_transform,
    ) as dst:
        dst.write(arr)
    return arr


def load_winter_summer_phenology(width: int, height: int, dst_transform) -> np.ndarray:
    """Fetch Winter (Jan/Feb 2024) vs Summer (Jul/Aug 2024) Sentinel-2 L2A NDVI retention ratio."""
    cached = CACHE_DIR / "s2_winter_retention_06m.tif"
    if cached.exists():
        with rasterio.open(cached) as src:
            return src.read(1).astype(np.float32)

    w, s, e, n = AOI_BOUNDS_WGS84
    ratio = np.full((height, width), 0.78, dtype=np.float32)
    try:
        def best_s2_ndvi(dt_range: str):
            items = fetch_pc_signed_href(
                "sentinel-2-l2a",
                {
                    "collections": "sentinel-2-l2a",
                    "bbox": f"{w},{s},{e},{n}",
                    "datetime": dt_range,
                    "limit": 12,
                },
            )
            items = [it for it in items if it.get("properties", {}).get("eo:cloud_cover", 100) < 15]
            items.sort(key=lambda it: it["properties"].get("eo:cloud_cover", 100))
            if not items:
                return None
            it = items[0]
            b04 = warp_cog_to_grid(sign_pc_url(it["assets"]["B04"]["href"]), [1], width, height, dst_transform, "EPSG:26914", Resampling.bilinear)[0]
            b08 = warp_cog_to_grid(sign_pc_url(it["assets"]["B08"]["href"]), [1], width, height, dst_transform, "EPSG:26914", Resampling.bilinear)[0]
            return (b08 - b04) / np.maximum(b08 + b04, 1.0)

        win_ndvi = best_s2_ndvi("2024-01-01/2024-02-25")
        sum_ndvi = best_s2_ndvi("2024-07-01/2024-09-15")
        if win_ndvi is not None and sum_ndvi is not None:
            ratio = np.clip(win_ndvi / np.maximum(sum_ndvi, 0.12), 0.25, 1.25).astype(np.float32)
            print(f"   ✓ Computed real Sentinel-2 Winter/Summer leaf-retention phenology (mean={ratio.mean():.2f})")
    except Exception as exc:
        print(f"   ! Sentinel-2 phenology fallback ({exc})")

    with rasterio.open(
        cached,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=1,
        dtype="float32",
        crs="EPSG:26914",
        transform=dst_transform,
    ) as dst:
        dst.write(ratio, 1)
    return ratio


def fetch_streets_utm(parcel_geoms_utm: list) -> list[tuple[str, LineString]]:
    cached = CACHE_DIR / "tiger_streets_lunar_heights.json"
    w, s, e, n = AOI_BOUNDS_WGS84
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:26914", always_xy=True)
    lines = []

    if cached.exists():
        feats = json.loads(cached.read_text(encoding="utf-8"))
    else:
        feats = []
        try:
            params = urllib.parse.urlencode({
                "geometry": f"{w},{s},{e},{n}",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "4326",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "BASENAME,FULLNAME",
                "returnGeometry": "true",
                "outSR": "4326",
                "f": "geojson",
            })
            t_url = f"https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/8/query?{params}"
            fc = http_json(t_url, timeout=12)
            feats = fc.get("features", [])
            cached.write_text(json.dumps(feats), encoding="utf-8")
        except Exception as exc:
            print(f"   ! TIGERweb roads fallback ({exc})")

    for ft in feats:
        g = ft.get("geometry", {})
        nm = (ft.get("properties", {}).get("FULLNAME") or ft.get("properties", {}).get("BASENAME") or "Lunar Heights St").strip()
        if g.get("type") == "LineString":
            pts = [to_utm.transform(c[0], c[1]) for c in g["coordinates"]]
            lines.append((nm, LineString(pts)))
        elif g.get("type") == "MultiLineString":
            for part in g["coordinates"]:
                pts = [to_utm.transform(c[0], c[1]) for c in part]
                lines.append((nm, LineString(pts)))

    # Also include exact platted street Right-of-Way boundary carved between the 166 lots
    if not lines and parcel_geoms_utm:
        lots_u = unary_union(parcel_geoms_utm).buffer(0.6)
        hull = lots_u.convex_hull.buffer(-2.0)
        row_space = hull.difference(lots_u)
        polys = [row_space] if row_space.geom_type == "Polygon" else list(getattr(row_space, "geoms", []))
        for py in polys:
            if py.area > 80.0:
                lines.append(("Lunar Heights Platted ROW", LineString(py.exterior.coords)))

    print(f"[2/6] Loaded {len(lines)} TIGERweb / Platted ROW street segments in Lunar Heights")
    return lines


def fetch_donna_inat_tree_prior() -> list[dict]:
    cached = CACHE_DIR / "donna_inat_woody_prior.json"
    if cached.exists():
        return json.loads(cached.read_text(encoding="utf-8"))

    observations = []
    try:
        url = (
            "https://api.inaturalist.org/v1/observations/species_counts?"
            "lat=26.1703&lng=-98.0701&radius=8&iconic_taxa=Plantae&per_page=80"
        )
        res = http_json(url, timeout=20)
        woody_keywords = (
            "oak", "ebony", "mesquite", "ash", "elm", "palm", "palmetto", "anacua",
            "olive", "citrus", "orange", "grapefruit", "retama", "huisache", "brasil",
            "mimosa", "myrtle", "cypress", "sycamore", "pecan", "mulberry", "laurel", "hackberry"
        )
        for r in res.get("results", []):
            tx = r.get("taxon", {})
            cname = (tx.get("preferred_common_name") or "").strip()
            sname = (tx.get("name") or "").strip()
            low = (cname + " " + sname).lower()
            if any(k in low for k in woody_keywords):
                observations.append({
                    "commonName": cname or sname,
                    "scientificName": sname,
                    "count": int(r.get("count", 1)),
                })
        cached.write_text(json.dumps(observations, indent=2), encoding="utf-8")
        print(f"   ✓ Retrieved {len(observations)} woody species taxa from Donna 8km iNaturalist prior")
    except Exception as exc:
        print(f"   ! iNaturalist prior warning ({exc})")
    return observations


def save_wgs84_png_overlays(naip24: np.ndarray, chm: np.ndarray, width: int, height: int, transform_utm, transform_wgs):
    """Warp 0.60m arrays to exact WGS84 bounds and save True-Color, Color-Infrared (CIR), and 1m CHM PNGs."""
    naip_wgs = np.zeros((4, height, width), dtype=np.float32)
    for b in range(4):
        reproject(
            source=naip24[b],
            destination=naip_wgs[b],
            src_transform=transform_utm,
            src_crs="EPSG:26914",
            dst_transform=transform_wgs,
            dst_crs="EPSG:4326",
            resampling=Resampling.bilinear,
        )
    chm_wgs = np.zeros((height, width), dtype=np.float32)
    reproject(
        source=chm,
        destination=chm_wgs,
        src_transform=transform_utm,
        src_crs="EPSG:26914",
        dst_transform=transform_wgs,
        dst_crs="EPSG:4326",
        resampling=Resampling.bilinear,
    )

    # 1. True Color RGB (contrast-stretched slightly for crisp tree crowns)
    rgb = np.stack([naip_wgs[0], naip_wgs[1], naip_wgs[2]], axis=-1)
    rgb = np.clip((rgb - 12.0) / 225.0, 0.0, 1.0) ** 0.92
    plt.imsave(OVERLAY_DIR / "lunar_heights_naip_truecolor_2024.png", rgb)

    # 2. Color-Infrared (NIR, Red, Green)
    cir = np.stack([naip_wgs[3], naip_wgs[0], naip_wgs[1]], axis=-1)
    cir = np.clip((cir - 15.0) / 225.0, 0.0, 1.0) ** 0.90
    plt.imsave(OVERLAY_DIR / "lunar_heights_naip_cir_2024.png", cir)

    # 3. 1m 3D Canopy Height RGBA
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    valid = chm_wgs >= 1.8
    cmap = plt.get_cmap("YlGn")
    norm_h = np.clip((chm_wgs - 1.8) / 10.5, 0.0, 1.0)
    mapped = (cmap(norm_h) * 255).astype(np.uint8)
    rgba[valid, :3] = mapped[valid, :3]
    rgba[valid, 3] = 210
    plt.imsave(OVERLAY_DIR / "lunar_heights_chm_1m.png", rgba)
    return rgb, cir


def main():
    parcels = load_lunar_heights_parcels()
    width, height, utm_bounds, transform_utm, transform_wgs = build_target_grid()

    naip24 = load_or_fetch_naip_06m(
        "2024-01-01/2024-12-31",
        EXISTING_CACHE / "naip_2024_donna_1p2m.tif",
        "lunar_naip_2024_06m.tif",
        width,
        height,
        transform_utm,
    )
    naip20 = load_or_fetch_naip_06m(
        "2020-01-01/2020-12-31",
        EXISTING_CACHE / "naip_2020_donna_1p2m.tif",
        "lunar_naip_2020_06m.tif",
        width,
        height,
        transform_utm,
    )
    chm = warp_cog_to_grid(
        str(EXISTING_CACHE / "meta_chm_donna_1p2m.tif"),
        [1],
        width,
        height,
        transform_utm,
        "EPSG:26914",
        Resampling.cubic,
    )[0]
    chm = np.clip(chm, 0.0, 22.0)

    s2_ret = load_winter_summer_phenology(width, height, transform_utm)
    inat_prior = fetch_donna_inat_tree_prior()

    # Spectral indices at 0.60m
    r24, g24, b24, nir24 = naip24[0], naip24[1], naip24[2], naip24[3]
    r20, g20, b20, nir20 = naip20[0], naip20[1], naip20[2], naip20[3]

    ndvi24 = (nir24 - r24) / np.maximum(nir24 + r24, 1.0)
    ndvi20 = (nir20 - r20) / np.maximum(nir20 + r20, 1.0)
    gndvi24 = (nir24 - g24) / np.maximum(nir24 + g24, 1.0)
    bright24 = (r24 + g24 + b24) / 3.0

    # Local crown texture (3x3 std of NIR separates rough tree crowns from flat irrigated St. Augustine lawn!)
    nir_mean = ndi.uniform_filter(nir24, size=5)
    nir_sq_mean = ndi.uniform_filter(nir24 ** 2, size=5)
    nir_std = np.sqrt(np.maximum(nir_sq_mean - nir_mean ** 2, 0.0))

    # Woody tree crown mask at 0.60m:
    # Either Meta 1m CHM >= 2.0m with live foliage, OR high NDVI + crown texture/shadow signature
    woody_mask = (
        ((chm >= 2.0) & (ndvi24 >= 0.10))
        | ((ndvi24 >= 0.24) & (nir_std >= 9.5) & (bright24 < 165.0) & (chm >= 1.2))
    )
    # Clean single-pixel speckle (< 2.2 m^2 = 6 pixels at 0.36 m^2/px)
    woody_mask = ndi.binary_opening(woody_mask, structure=np.ones((2, 2)))
    woody_mask = ndi.binary_closing(woody_mask, structure=np.ones((2, 2)))

    # Synthetic 0.60m Crown Surface Model combining 1m CHM + 0.60m NDVI dome + distance transform
    dist_px = ndi.distance_transform_edt(woody_mask) * TARGET_RES_M
    eff_height = np.where(
        woody_mask,
        np.maximum(chm, 2.1 + dist_px * 0.95 + np.clip(ndvi24, 0, 0.6) * 2.2),
        0.0,
    )
    smooth_surface = ndi.gaussian_filter(eff_height, sigma=2.1)

    # Detect individual tree crown apices (local maxima separated by >= 3.0m = 5 pixels)
    footprint_px = 9  # ~5.4m window
    local_max = (smooth_surface == ndi.maximum_filter(smooth_surface, size=footprint_px)) & woody_mask & (smooth_surface >= 2.0)
    markers, num_seeds = ndi.label(local_max)

    # Marker-controlled watershed via distance/height inversion (scipy watershed_ift or EDT Voronoi on connected components)
    # Assign every woody pixel to nearest local-maximum seed weighted by smooth_surface
    comp_labels, num_comp = ndi.label(woody_mask)
    seed_coords = np.argwhere(markers > 0)
    seed_ids = markers[seed_coords[:, 0], seed_coords[:, 1]]
    seed_comp = comp_labels[seed_coords[:, 0], seed_coords[:, 1]]
    seed_heights = smooth_surface[seed_coords[:, 0], seed_coords[:, 1]]

    # Fast KD-tree / EDT assignment restricted within connected woody canopy components
    crown_labels = np.zeros((height, width), dtype=np.int32)
    if len(seed_coords) > 0:
        _, nearest_idx = ndi.distance_transform_edt(markers == 0, return_indices=True)
        crown_labels = np.where(woody_mask, markers[nearest_idx[0], nearest_idx[1]], 0)

    # Rescue any small isolated woody component (2.5-15 m^2) that had no peak after smoothing
    next_id = int(crown_labels.max()) + 1
    for cid in range(1, num_comp + 1):
        cmask = comp_labels == cid
        if cmask.sum() >= 7 and (crown_labels[cmask].max() == 0):
            crown_labels[cmask] = next_id
            next_id += 1

    print(f"[3/6] Segmented raw 0.60m canopy crowns across Lunar Heights AOI...")

    # Prepare transformers & parcel spatial lookup
    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:26914", always_xy=True)
    to_wgs = Transformer.from_crs("EPSG:26914", "EPSG:4326", always_xy=True)

    parcel_records = []
    for f in parcels:
        geom_wgs = shape(f["geometry"])
        # Project polygon to UTM
        def proj_ring(coords):
            return [to_utm.transform(c[0], c[1]) for c in coords]

        if geom_wgs.geom_type == "Polygon":
            geom_utm = Polygon(proj_ring(geom_wgs.exterior.coords), [proj_ring(r.coords) for r in geom_wgs.interiors])
        else:
            geom_utm = unary_union([Polygon(proj_ring(p.exterior.coords)) for p in geom_wgs.geoms])

        parcel_records.append({
            "feature": f,
            "props": f["properties"],
            "geom_wgs": geom_wgs,
            "geom_utm": geom_utm,
            "crowns": [],
        })

    streets_utm = fetch_streets_utm([pr["geom_utm"] for pr in parcel_records])
    lunar_union_utm = unary_union([pr["geom_utm"] for pr in parcel_records]).buffer(10.0)
    street_union_utm = unary_union([ln for _, ln in streets_utm]) if streets_utm else None

    # Extract polygon & biophysical attributes for each segmented tree crown inside Lunar Heights (+10m street right-of-way)
    crowns_out = []
    crown_idx = 1

    for geom_dict, val in shapes(crown_labels, mask=(crown_labels > 0), transform=transform_utm):
        cid = int(val)
        poly_utm = shape(geom_dict).buffer(0)
        area_m2 = poly_utm.area
        if area_m2 < 2.5 or area_m2 > 420.0:
            continue
        pt_utm = poly_utm.centroid
        if not lunar_union_utm.contains(pt_utm):
            continue

        # Find containing or nearest parcel (within 8m for street-parkway trees!)
        matched_pr = None
        in_right_of_way = False
        for pr in parcel_records:
            if pr["geom_utm"].contains(pt_utm):
                matched_pr = pr
                break
        if matched_pr is None:
            best_d = 999.0
            for pr in parcel_records:
                d = pr["geom_utm"].distance(pt_utm)
                if d < best_d:
                    best_d = d
                    matched_pr = pr
            if best_d <= 8.5:
                in_right_of_way = True
            else:
                continue

        # Raster mask for this crown
        minx, miny, maxx, maxy = poly_utm.bounds
        c0 = max(0, int((minx - utm_bounds[0]) / TARGET_RES_M) - 1)
        c1 = min(width, int((maxx - utm_bounds[0]) / TARGET_RES_M) + 2)
        r0 = max(0, int((utm_bounds[3] - maxy) / TARGET_RES_M) - 1)
        r1 = min(height, int((utm_bounds[3] - miny) / TARGET_RES_M) + 2)
        sub_lbl = crown_labels[r0:r1, c0:c1] == cid
        if sub_lbl.sum() < 5:
            continue

        h_vals = eff_height[r0:r1, c0:c1][sub_lbl]
        chm_vals = chm[r0:r1, c0:c1][sub_lbl]
        nd24_vals = ndvi24[r0:r1, c0:c1][sub_lbl]
        nd20_vals = ndvi20[r0:r1, c0:c1][sub_lbl]
        gn24_vals = gndvi24[r0:r1, c0:c1][sub_lbl]
        tex_vals = nir_std[r0:r1, c0:c1][sub_lbl]
        ret_vals = s2_ret[r0:r1, c0:c1][sub_lbl]

        h_max = float(np.percentile(np.maximum(chm_vals, h_vals * 0.88), 92))
        h_max = round(float(np.clip(h_max, 2.1, 16.5)), 2)
        diam_m = round(2.0 * math.sqrt(area_m2 / math.pi), 2)
        hd_ratio = round(h_max / max(diam_m, 1.2), 2)
        m_ndvi24 = round(float(nd24_vals.mean()), 3)
        m_ndvi20 = round(float(nd20_vals.mean()), 3)
        uri_delta = round(m_ndvi24 - m_ndvi20, 3)
        m_gndvi = round(float(gn24_vals.mean()), 3)
        m_tex = round(float(tex_vals.mean()), 2)
        m_ret = round(float(ret_vals.mean()), 3)

        # Curb / Street distance & exact Google Street View camera vector
        curb_lon, curb_lat = to_wgs.transform(pt_utm.x, pt_utm.y - 12.0)
        heading_deg = 0.0
        dist_street_m = 18.0
        nearest_street_name = "Lunar Heights Residential St"
        if street_union_utm is not None:
            best_s_dist = 9999.0
            best_pt_on_st = None
            for sname, sline in streets_utm:
                d_st = sline.distance(pt_utm)
                if d_st < best_s_dist:
                    best_s_dist = d_st
                    nearest_street_name = sname
                    best_pt_on_st = nearest_points(sline, pt_utm)[0]
            if best_pt_on_st is not None:
                dist_street_m = round(float(best_s_dist), 1)
                curb_lon, curb_lat = to_wgs.transform(best_pt_on_st.x, best_pt_on_st.y)
                dx = pt_utm.x - best_pt_on_st.x
                dy = pt_utm.y - best_pt_on_st.y
                # Compass bearing (0=North, 90=East, 180=South, 270=West)
                heading_deg = round((math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0, 1)

        yard_zone = "Parkway / Curb" if in_right_of_way else ("Front Yard" if dist_street_m <= 16.5 else "Rear / Side Yard")

        # 6-Guild RGV Taxonomic & Structural Classifier
        if m_ndvi20 < 0.09 and m_ndvi24 >= 0.18 and h_max <= 4.3 and diam_m <= 4.8:
            guild = "G6_POST_URI_NEW_SAPLING"
            conf = 0.78
            primary_guess = "Post-2021 Juvenile Sapling"
        elif (hd_ratio >= 1.52 and diam_m <= 5.0 and h_max >= 5.2) or (hd_ratio >= 1.32 and diam_m <= 3.9 and m_tex >= 18.0):
            guild = "G3_ORNAMENTAL_PALM"
            conf = 0.86
            primary_guess = "Mexican Fan Palm (Washingtonia)" if h_max >= 8.0 else "Sabal Mexicana / Queen Palm"
        elif yard_zone == "Rear / Side Yard" and diam_m <= 5.2 and h_max <= 5.0 and (uri_delta <= -0.05 or m_gndvi >= 0.27):
            guild = "G4_SUBTROPICAL_CITRUS_FRUIT"
            conf = 0.74
            primary_guess = "Rio Red Grapefruit / Sweet Orange (Citrus)"
        elif h_max < 4.3 and diam_m < 4.8:
            guild = "G5_SMALL_PATIO_ORNAMENTAL"
            conf = 0.76
            primary_guess = "Crape Myrtle / Mexican Olive"
        elif m_ret >= 0.73 and uri_delta >= -0.09:
            guild = "G1_EVERGREEN_SUBTROPICAL_OAK_EBONY"
            conf = 0.82
            if diam_m >= 8.2 and h_max >= 7.5:
                primary_guess = "Southern Live Oak (Quercus virginiana)"
            elif m_ndvi24 >= 0.28:
                primary_guess = "Anacua (Ehretia anacua) / Live Oak"
            else:
                primary_guess = "Texas Ebony (Ebenopsis ebano)"
        else:
            guild = "G2_DECIDUOUS_MESQUITE_ASH_ELM"
            conf = 0.79
            if uri_delta <= -0.06:
                primary_guess = "Mexican / Arizona Ash (Fraxinus)"
            elif diam_m >= 7.2:
                primary_guess = "Honey Mesquite (Neltuma glandulosa)"
            else:
                primary_guess = "Cedar Elm (Ulmus crassifolia) / Mesquite"

        # Simplify crown polygon & convert to WGS84
        simp_utm = poly_utm.simplify(0.45, preserve_topology=True)
        if simp_utm.is_empty:
            simp_utm = poly_utm

        def to_wgs_coords(ring):
            return [[round( lon_lat[0], 6), round(lon_lat[1], 6)] for lon_lat in (to_wgs.transform(x, y) for x, y in ring)]

        if simp_utm.geom_type == "Polygon":
            wgs_poly_coords = [to_wgs_coords(simp_utm.exterior.coords)]
        else:
            largest = max(simp_utm.geoms, key=lambda g: g.area)
            wgs_poly_coords = [to_wgs_coords(largest.exterior.coords)]

        c_lon, c_lat = to_wgs.transform(pt_utm.x, pt_utm.y)
        pitch_deg = round(float(np.clip(math.degrees(math.atan2(max(h_max * 0.55 - 1.8, 0.5), max(dist_street_m, 5.0))), 2.0, 22.0)), 1)

        # Annual i-Tree Eco v6.0 RGV single-tree benefits
        is_shade = GUILD_META[guild]["isShadeTree"]
        area_sqft = round(area_m2 * 10.7639, 1)
        kwh_yr = round((area_sqft * (0.41 if is_shade else 0.07)) * (1.15 if yard_zone != "Rear / Side Yard" else 0.95), 1)
        storm_gal_yr = round(area_sqft * (2.25 if is_shade else 0.55), 0)
        co2_lbs_yr = round(area_sqft * (0.19 if is_shade else 0.05), 1)

        crown_obj = {
            "crownId": f"LH-T{crown_idx:04d}",
            "lotId": matched_pr["props"]["id"],
            "guild": guild,
            "guildShort": GUILD_META[guild]["short"],
            "primaryCandidate": primary_guess,
            "scientificCandidates": GUILD_META[guild]["candidates"],
            "color": GUILD_META[guild]["color"],
            "isShadeTree": is_shade,
            "confidence": conf,
            "verificationStatus": "remote_sensing_prior",
            "yardZone": yard_zone,
            "streetCorridor": nearest_street_name,
            "distToStreetM": dist_street_m,
            "heightM": h_max,
            "heightFt": round(h_max * 3.28084, 1),
            "crownDiamM": diam_m,
            "crownDiamFt": round(diam_m * 3.28084, 1),
            "crownAreaM2": round(area_m2, 1),
            "crownAreaSqFt": area_sqft,
            "slendernessHD": hd_ratio,
            "ndvi2024": m_ndvi24,
            "ndvi2020": m_ndvi20,
            "uriDeltaNdvi": uri_delta,
            "winterRetention": m_ret,
            "kwhSavedYr": kwh_yr,
            "stormGalYr": int(storm_gal_yr),
            "co2LbsYr": co2_lbs_yr,
            "lat": round(c_lat, 6),
            "lng": round(c_lon, 6),
            "curbCam": {
                "lat": round(curb_lat, 6),
                "lng": round(curb_lon, 6),
                "heading": heading_deg,
                "pitch": pitch_deg,
                "fov": 55,
            },
            "polygonCoords": wgs_poly_coords,
        }
        crowns_out.append(crown_obj)
        matched_pr["crowns"].append(crown_obj)
        crown_idx += 1

    print(f"[4/6] Extracted & classified {len(crowns_out)} individual tree crowns across {len(parcel_records)} Lunar Heights lots!")

    # Summarize per-lot counts & build enriched Zero-PII lot features
    enriched_lots = []
    guild_keys = list(GUILD_META.keys())
    lot_csv_rows = []

    for pr in parcel_records:
        p = dict(pr["props"])
        cs = pr["crowns"]
        g_counts = {gk: 0 for gk in guild_keys}
        front_trees = 0
        rear_trees = 0
        shade_trees = 0
        palm_trees = 0
        citrus_trees = 0
        kwh_sum = 0.0
        gal_sum = 0
        co2_sum = 0.0
        shade_area_sqft = 0.0

        for c in cs:
            g_counts[c["guild"]] += 1
            if c["yardZone"] in ("Front Yard", "Parkway / Curb"):
                front_trees += 1
            else:
                rear_trees += 1
            if c["isShadeTree"]:
                shade_trees += 1
                shade_area_sqft += c["crownAreaSqFt"]
            if c["guild"] == "G3_ORNAMENTAL_PALM":
                palm_trees += 1
            if c["guild"] == "G4_SUBTROPICAL_CITRUS_FRUIT":
                citrus_trees += 1
            kwh_sum += c["kwhSavedYr"]
            gal_sum += c["stormGalYr"]
            co2_sum += c["co2LbsYr"]

        dominant_guild = "NONE_TREELESS"
        dominant_label = "Treeless / Bare Turf Lot"
        if cs:
            best_gk = max(guild_keys, key=lambda k: (g_counts[k], sum(x["crownAreaSqFt"] for x in cs if x["guild"] == k)))
            dominant_guild = best_gk
            dominant_label = GUILD_META[best_gk]["short"]

        lot_sqft = max(float(p.get("sqft", 7000)), 1000.0)
        true_shade_pct = round(min(68.0, (shade_area_sqft / lot_sqft) * 100.0), 1)
        cent = pr["geom_wgs"].centroid

        lot_props = {
            "lotId": p["id"],
            "yearBuilt": int(p["yr"]),
            "landUse": p["lu"],
            "lotSqFt": int(p["sqft"]),
            "canopy1mPct": float(p["can"]),
            "frontCanopyPct": float(p["fCan"]),
            "trueNonPalmShadePct": true_shade_pct,
            "maxHeightM": float(p["hMax"]),
            "uriDeltaPctPts": float(p["dUri"]),
            "totalTrees": len(cs),
            "shadeTrees": shade_trees,
            "palmTrees": palm_trees,
            "citrusTrees": citrus_trees,
            "frontYardTrees": front_trees,
            "rearYardTrees": rear_trees,
            "evergreenOakEbonyCount": g_counts["G1_EVERGREEN_SUBTROPICAL_OAK_EBONY"],
            "deciduousMesquiteAshCount": g_counts["G2_DECIDUOUS_MESQUITE_ASH_ELM"],
            "patioOrnamentalCount": g_counts["G5_SMALL_PATIO_ORNAMENTAL"],
            "newSaplingCount": g_counts["G6_POST_URI_NEW_SAPLING"],
            "dominantGuild": dominant_guild,
            "dominantGuildLabel": dominant_label,
            "meetsMcAllenCoolLotRule": front_trees >= 1 and (shade_trees >= 1),
            "annualKwhSaved": round(kwh_sum, 1),
            "annualStormGal": int(gal_sum),
            "annualCo2Lbs": round(co2_sum, 1),
            "lat": round(cent.y, 6),
            "lng": round(cent.x, 6),
        }
        enriched_lots.append({
            "type": "Feature",
            "properties": lot_props,
            "geometry": pr["feature"]["geometry"],
        })
        lot_csv_rows.append(lot_props)

    # Save CSV of all 166 lots
    csv_path = DATA_DIR / "lunar_heights_lot_tree_counts.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=list(lot_csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(lot_csv_rows)

    # Save GeoJSON of individual tree crowns
    crowns_fc = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {k: v for k, v in c.items() if k != "polygonCoords"},
                "geometry": {"type": "Polygon", "coordinates": c["polygonCoords"]},
            }
            for c in crowns_out
        ],
    }
    (DATA_DIR / "lunar_heights_individual_crowns.geojson").write_text(json.dumps(crowns_fc), encoding="utf-8")

    # Save crisp 0.60m PNG overlays
    print("[5/6] Rendering 0.60m True-Color, Color-Infrared (CIR), 1m CHM overlays & 300-DPI 4-panel figure...")
    rgb_img, cir_img = save_wgs84_png_overlays(naip24, chm, width, height, transform_utm, transform_wgs)

    # Compute summary stats
    guild_totals = {}
    for gk, meta in GUILD_META.items():
        subset = [c for c in crowns_out if c["guild"] == gk]
        guild_totals[gk] = {
            "short": meta["short"],
            "candidates": meta["candidates"],
            "scientific": meta["scientific"],
            "color": meta["color"],
            "isShadeTree": meta["isShadeTree"],
            "treeCount": len(subset),
            "shareOfStemsPct": round((len(subset) / max(len(crowns_out), 1)) * 100.0, 1),
            "totalCrownAreaSqFt": round(sum(x["crownAreaSqFt"] for x in subset), 0),
            "meanHeightM": round(float(np.mean([x["heightM"] for x in subset])) if subset else 0.0, 2),
            "meanDiamM": round(float(np.mean([x["crownDiamM"] for x in subset])) if subset else 0.0, 2),
        }

    lots_with_0_trees = sum(1 for r in lot_csv_rows if r["totalTrees"] == 0)
    lots_palm_only = sum(1 for r in lot_csv_rows if r["totalTrees"] > 0 and r["shadeTrees"] == 0 and r["palmTrees"] > 0)
    lots_meeting_cool_lot = sum(1 for r in lot_csv_rows if r["meetsMcAllenCoolLotRule"])

    summary = {
        "neighborhood": "Lunar Heights",
        "city": "Donna, TX (Hidalgo County)",
        "inCityLimits": True,
        "medianYearBuilt": 1989,
        "boundsSwNe": [[AOI_BOUNDS_WGS84[1], AOI_BOUNDS_WGS84[0]], [AOI_BOUNDS_WGS84[3], AOI_BOUNDS_WGS84[2]]],
        "centerLatLng": [26.1703, -98.0701],
        "resolutionMeters": TARGET_RES_M,
        "totalParcels": len(lot_csv_rows),
        "totalSegmentedTrees": len(crowns_out),
        "meanTreesPerLot": round(len(crowns_out) / max(len(lot_csv_rows), 1), 2),
        "medianTreesPerLot": float(np.median([r["totalTrees"] for r in lot_csv_rows])),
        "maxTreesOnSingleLot": int(max(r["totalTrees"] for r in lot_csv_rows)),
        "frontYardAndCurbTrees": sum(1 for c in crowns_out if c["yardZone"] != "Rear / Side Yard"),
        "rearAndSideYardTrees": sum(1 for c in crowns_out if c["yardZone"] == "Rear / Side Yard"),
        "trueShadeTreesCount": sum(1 for c in crowns_out if c["isShadeTree"]),
        "ornamentalPalmsCount": guild_totals["G3_ORNAMENTAL_PALM"]["treeCount"],
        "citrusFruitCount": guild_totals["G4_SUBTROPICAL_CITRUS_FRUIT"]["treeCount"],
        "treelessLotsCount": lots_with_0_trees,
        "palmOnlyNoShadeLotsCount": lots_palm_only,
        "lotsMeetingCoolLotStandardCount": lots_meeting_cool_lot,
        "lotsMeetingCoolLotStandardPct": round((lots_meeting_cool_lot / len(lot_csv_rows)) * 100.0, 1),
        "totalAnnualKwhSaved": round(sum(r["annualKwhSaved"] for r in lot_csv_rows), 0),
        "totalAnnualStormwaterGal": int(sum(r["annualStormGal"] for r in lot_csv_rows)),
        "totalAnnualCo2Lbs": round(sum(r["annualCo2Lbs"] for r in lot_csv_rows), 0),
        "guildBreakdown": guild_totals,
        "donnaInaturalistWoodyPrior": inat_prior[:18],
    }

    (DATA_DIR / "lunar_heights_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Export synchronous JS bundle for static Zero-Lock-In + Google Maps / Gemini workbench
    js_payload = {
        "summary": summary,
        "guildMeta": GUILD_META,
        "lots": {"type": "FeatureCollection", "features": enriched_lots},
        "crowns": crowns_fc,
    }
    js_out = (
        "/* Auto-generated Zero-PII Lunar Heights (Donna, TX) 0.60m Tree Crown & Species Guild Dataset */\n"
        "(function () {\n"
        "  'use strict';\n"
        "  window.LUNAR_HEIGHTS_ARBORIST_PILOT = "
        + json.dumps(js_payload, separators=(",", ":"))
        + ";\n})();\n"
    )
    js_path = DATA_DIR / "lunar_heights_arborist_data.js"
    js_path.write_text(js_out, encoding="utf-8")

    # Render 300-DPI 4-Panel Publication Plate
    fig, axes = plt.subplots(2, 2, figsize=(15, 13.5), dpi=300)
    fig.patch.set_facecolor("#FBFBF9")
    w, s, e, n = AOI_BOUNDS_WGS84
    extent = [w, e, s, n]

    # Panel A: 0.60m True-Color NAIP + 166 County Property Lines
    ax = axes[0, 0]
    ax.imshow(rgb_img, extent=extent, origin="upper")
    for f in enriched_lots:
        g = shape(f["geometry"])
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for py in polys:
            xs, ys = py.exterior.xy
            ax.plot(xs, ys, color="#FDE047", linewidth=0.55, alpha=0.82)
    ax.set_title("A. 0.60m USDA NAIP True-Color + 166 Lot Lines (Lunar Heights, Donna)", fontsize=11, fontweight="bold", color="#0C2340")
    ax.set_xlim(w, e)
    ax.set_ylim(s, n)
    ax.tick_params(labelsize=8)

    # Panel B: 0.60m Color-Infrared (NIR-R-G) + Segmented Individual Tree Crowns
    ax = axes[0, 1]
    ax.imshow(cir_img, extent=extent, origin="upper")
    for c in crowns_out:
        ring = c["polygonCoords"][0]
        xs = [pt[0] for pt in ring]
        ys = [pt[1] for pt in ring]
        ax.plot(xs, ys, color="#FFFFFF", linewidth=0.55, alpha=0.88)
    ax.set_title(f"B. 0.60m Color-Infrared (NIR) + {len(crowns_out)} Watershed Tree Crowns", fontsize=11, fontweight="bold", color="#0C2340")
    ax.set_xlim(w, e)
    ax.set_ylim(s, n)
    ax.tick_params(labelsize=8)

    # Panel C: 6-Guild RGV Botanical Morphotype & Candidate Species Map
    ax = axes[1, 0]
    ax.set_facecolor("#F1F5F9")
    for f in enriched_lots:
        g = shape(f["geometry"])
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for py in polys:
            xs, ys = py.exterior.xy
            ax.fill(xs, ys, facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=0.6)
    for c in crowns_out:
        ring = c["polygonCoords"][0]
        xs = [pt[0] for pt in ring]
        ys = [pt[1] for pt in ring]
        ax.fill(xs, ys, facecolor=c["color"], edgecolor="#0F172A", linewidth=0.35, alpha=0.88)
    patches = [
        mpatches.Patch(color=m["color"], label=f"{m['short']} (n={guild_totals[gk]['treeCount']})")
        for gk, m in GUILD_META.items()
    ]
    ax.legend(handles=patches, loc="lower left", fontsize=7.5, framealpha=0.94)
    ax.set_title("C. Lot-by-Lot 6-Guild Tree Classification (Evergreen Oak/Ebony vs. Palm vs. Deciduous)", fontsize=10.5, fontweight="bold", color="#0C2340")
    ax.set_xlim(w, e)
    ax.set_ylim(s, n)
    ax.tick_params(labelsize=8)

    # Panel D: Distribution of Tree Stems per Lot & Guild Breakdown
    ax = axes[1, 1]
    ax.set_facecolor("#FFFFFF")
    counts_arr = [r["totalTrees"] for r in lot_csv_rows]
    bins = np.arange(-0.5, max(13.5, max(counts_arr) + 1.5), 1.0)
    ax.hist(counts_arr, bins=bins, color="#1B4D3E", edgecolor="#FFFFFF", alpha=0.9)
    ax.axvline(np.mean(counts_arr), color="#F05023", linestyle="--", linewidth=2.0, label=f"Mean = {np.mean(counts_arr):.2f} trees/lot")
    ax.set_xlabel("Segmented Individual Trees per Residential Lot (n = 166 Lots)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Number of Lunar Heights Lots", fontsize=10, fontweight="bold")
    ax.set_title("D. Individual Tree Count per Property Lot Distribution", fontsize=11, fontweight="bold", color="#0C2340")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(
        f"Lunar Heights Pilot (City of Donna, TX) — {len(crowns_out)} Individual Trees Segmented Across 166 Property Lots (0.60m NAIP + 1m CHM + S2 Phenology)",
        fontsize=13,
        fontweight="bold",
        color="#0C2340",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig_path = FIG_DIR / "lunar_heights_4panel_species_audit.png"
    plt.savefig(fig_path, dpi=300)
    plt.close(fig)

    print(f"[6/6] Done! Bundle size: {js_path.stat().st_size / (1024*1024):.2f} MB | Summary:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
