#!/usr/bin/env python3
"""
ArcGIS Pro & ArcGIS Online Ready-to-Import Starter Pack Builder
===============================================================
Builds zero-PII, plug-and-play GIS packages in `subprojects/arcgis_starter_pack/downloads/`
so a first-time ArcGIS Pro (Desktop) or ArcGIS Online (Web) user can download from one
browser screen and drag-and-drop directly into ArcGIS on their work computer:

1. `Donna_Mercedes_CoolSchools_Master.gpkg` (All-in-One OGC GeoPackage with 8 full-column layers for ArcGIS Pro)
2. Six single-layer Zipped ESRI Shapefiles (`*_Shapefile.zip`, 100% compatible with BOTH ArcGIS Online & ArcGIS Pro):
   - `01_CoolSchools_14_Campuses_Shapefile.zip`
   - `02_Census_Health_SummerHeat_64BGs_Shapefile.zip`
   - `03_Neighborhood_Canopy_Age_621Grids_Shapefile.zip`
   - `04_School_Walksheds_500m_Shapefile.zip`
   - `05_TwinCorridor_298_Lots_Plantability_Shapefile.zip`
   - `06_TwinCorridor_557_Tree_Crowns_Shapefile.zip`
3. Clean CSV Coordinate Table (`07_CoolSchools_14_Campuses_XY_Table.csv`) for ArcGIS "XY Table To Point" lesson!
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent / "downloads"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DM_DATA = ROOT / "subprojects/donna_mercedes_canopy_age_gis/data"
LH_DATA = ROOT / "subprojects/lunar_heights_visual_arborist/data"


def load_campuses_gdf() -> gpd.GeoDataFrame:
    stats = json.loads((DM_DATA / "neighborhood_summary_stats.json").read_text(encoding="utf-8"))
    rows = stats.get("coolSchoolsCampuses", [])
    df = pd.DataFrame(rows)
    gdf = gpd.GeoDataFrame(
        df,
        geometry=[Point(float(r["lon"]), float(r["lat"])) for r in rows],
        crs="EPSG:4326",
    )
    return gdf


def write_zipped_shapefile(gdf: gpd.GeoDataFrame, zip_name: str, field_rename: dict[str, str] | None = None):
    """Write a clean single-layer ESRI Shapefile (.shp/.shx/.dbf/.prj/.cpg) inside a .zip archive."""
    sub = gdf.copy()
    if field_rename:
        keep_cols = [c for c in field_rename.keys() if c in sub.columns] + ["geometry"]
        sub = sub[keep_cols].rename(columns=field_rename)
    # Convert any boolean or object lists to Shapefile-safe types
    for col in sub.columns:
        if col == "geometry":
            continue
        if sub[col].dtype == bool:
            sub[col] = sub[col].astype(int)
        elif sub[col].dtype == object:
            sub[col] = sub[col].apply(lambda x: json.dumps(x) if isinstance(x, (list, dict)) else ("" if x is None else str(x)[:250]))

    stem = zip_name.replace("_Shapefile.zip", "").replace(".zip", "")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / f"{stem}.shp"
        sub.to_file(tmp_path, driver="ESRI Shapefile", encoding="utf-8")
        zip_path = OUT_DIR / zip_name
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for part in Path(tmpdir).glob(f"{stem}.*"):
                zf.write(part, arcname=part.name)
    print(f"   ✓ Packaged {zip_name} ({zip_path.stat().st_size / 1024:.1f} KB, {len(sub)} features)")


def main():
    print("[1/3] Loading enriched Donna, Mercedes & Cool Schools spatial layers...")
    gdf_schools = load_campuses_gdf()
    gdf_bg = gpd.read_file(DM_DATA / "donna_mercedes_blockgroups.geojson")
    gdf_grid = gpd.read_file(DM_DATA / "donna_mercedes_grid_cells.geojson")

    ctx_fc = json.loads((DM_DATA / "donna_mercedes_context_layers.geojson").read_text(encoding="utf-8"))
    walk_feats = [f for f in ctx_fc["features"] if f["properties"].get("layerGroup") == "schoolWalksheds500m"]
    soil_feats = [f for f in ctx_fc["features"] if f["properties"].get("layerGroup") == "soils"]
    water_feats = [f for f in ctx_fc["features"] if f["properties"].get("layerGroup") == "waterways" and f["geometry"]["type"] in ("LineString", "MultiLineString")]

    gdf_walk = gpd.GeoDataFrame.from_features(walk_feats, crs="EPSG:4326")
    gdf_soils = gpd.GeoDataFrame.from_features(soil_feats, crs="EPSG:4326")
    gdf_water = gpd.GeoDataFrame.from_features(water_feats, crs="EPSG:4326")

    # Twin-Corridor 298 Lots & 557 Crowns
    lh_js = (LH_DATA / "lunar_heights_arborist_data.js").read_text(encoding="utf-8")
    m = re.search(r"window\.LUNAR_HEIGHTS_ARBORIST_PILOT\s*=\s*(\{.*\});", lh_js, re.S)
    lh_obj = json.loads(m.group(1))
    # Drop nested dict curbCam before GeoDataFrame
    lot_feats_clean = []
    for f in lh_obj["lots"]["features"]:
        pr = {k: v for k, v in f["properties"].items() if not isinstance(v, (dict, list))}
        lot_feats_clean.append({"type": "Feature", "properties": pr, "geometry": f["geometry"]})
    gdf_twin_lots = gpd.GeoDataFrame.from_features(lot_feats_clean, crs="EPSG:4326")

    crown_feats_clean = []
    for f in lh_obj["crowns"]["features"]:
        pr = {k: v for k, v in f["properties"].items() if not isinstance(v, (dict, list))}
        crown_feats_clean.append({"type": "Feature", "properties": pr, "geometry": f["geometry"]})
    gdf_twin_crowns = gpd.GeoDataFrame.from_features(crown_feats_clean, crs="EPSG:4326")

    # 1. Write All-in-One Master GeoPackage (.gpkg) for ArcGIS Pro!
    gpkg_path = OUT_DIR / "Donna_Mercedes_CoolSchools_Master.gpkg"
    if gpkg_path.exists():
        gpkg_path.unlink()

    print("[2/3] Writing multi-layer OGC GeoPackage (Donna_Mercedes_CoolSchools_Master.gpkg)...")
    layers_gpkg = [
        ("L01_CoolSchools_14_Campuses", gdf_schools),
        ("L02_School_Walksheds_500m", gdf_walk),
        ("L03_Census_Health_Heat_64BGs", gdf_bg),
        ("L04_Neighborhood_300m_Grids", gdf_grid),
        ("L05_USDA_SSURGO_Soils", gdf_soils),
        ("L06_Canals_Resacas_Drainage", gdf_water),
        ("L07_TwinCorridor_298_Lots", gdf_twin_lots),
        ("L08_TwinCorridor_557_TreeCrowns", gdf_twin_crowns),
    ]
    for lname, gdf_l in layers_gpkg:
        clean_g = gdf_l.copy()
        for col in clean_g.columns:
            if col != "geometry" and clean_g[col].dtype == object:
                clean_g[col] = clean_g[col].apply(lambda x: json.dumps(x) if isinstance(x, (list, dict)) else x)
        clean_g.to_file(gpkg_path, layer=lname, driver="GPKG")
    print(f"   ✓ Built Donna_Mercedes_CoolSchools_Master.gpkg ({gpkg_path.stat().st_size / (1024*1024):.2f} MB, 8 layers)")

    # 2. Write 6 Single-Layer Zipped Shapefiles (100% ArcGIS Online & ArcGIS Pro Ready!)
    print("[3/3] Packaging 6 Zipped ESRI Shapefiles + XY CSV for ArcGIS Online & ArcGIS Pro...")
    write_zipped_shapefile(
        gdf_schools,
        "01_CoolSchools_14_Campuses_Shapefile.zip",
        {
            "code": "CAMPUS_ID",
            "campus": "CAMPUS_NM",
            "district": "DISTRICT",
            "lat": "LATITUDE",
            "lon": "LONGITUDE",
            "baselineCanopyPct": "CANOPY_PCT",
            "surroundingCellId": "GRID_ID",
            "surroundingCanopyPct": "WALK_CAN",
            "surroundingYearBuilt": "NH_YR_BLT",
            "surroundingTypology": "NH_TYPE",
        },
    )

    write_zipped_shapefile(
        gdf_bg,
        "02_Census_Health_SummerHeat_64BGs_Shapefile.zip",
        {
            "GEOID": "GEOID",
            "cityStudyArea": "CITY_AREA",
            "inCityLimits": "IN_CITY",
            "neighborhoodLabel": "NEIGHBORHD",
            "totalPop": "TOT_POP",
            "children0to14": "KIDS_0_14",
            "children0to14Pct": "KIDS_PCT",
            "seniors65PlusPct": "SEN65_PCT",
            "medianHouseholdIncome": "MED_INC",
            "povertyBelow100FplPct": "POV_PCT",
            "renterOccupiedPct": "RENTER_PCT",
            "spanishSpeakingHhPct": "SPAN_PCT",
            "zeroVehicleHhPct": "NO_CAR_PCT",
            "asthmaPrevalencePct": "ASTHMA_PCT",
            "diabetesPrevalencePct": "DIABET_PCT",
            "estElectricityBurdenPct": "ELEC_BURD",
            "summerLandSurfaceTempF": "SUM_LST_F",
            "canopyPct": "CANOPY_PCT",
            "effectiveYearBuilt": "YR_BUILT",
            "heatEquityPriorityScore": "EQUITY_SCR",
        },
    )

    write_zipped_shapefile(
        gdf_grid,
        "03_Neighborhood_Canopy_Age_621Grids_Shapefile.zip",
        {
            "cellId": "CELL_ID",
            "cityStudyArea": "CITY_AREA",
            "inCityLimits": "IN_CITY",
            "neighborhoodLabel": "NEIGHBORHD",
            "effectiveYearBuilt": "YR_BUILT",
            "buildingAgeYears": "AGE_YRS",
            "canopyPct": "CANOPY_PCT",
            "imperviousPct": "IMP21_PCT",
            "impervious2001Pct": "IMP01_PCT",
            "summerLandSurfaceTempF": "SUM_LST_F",
            "typologyCode": "TYPE_CODE",
            "bivariateTypology": "TYPOLOGY",
        },
    )

    write_zipped_shapefile(
        gdf_walk,
        "04_School_Walksheds_500m_Shapefile.zip",
        {
            "campusCode": "CAMPUS_ID",
            "campus": "CAMPUS_NM",
            "district": "DISTRICT",
            "campusBaselineCanopyPct": "SCH_CANOPY",
            "surroundingResidentialCanopyPct": "WALK_CAN",
            "chronicGapAreaSharePct": "GAP_PCT",
            "safeRoutesPriorityTier": "PRIORITY",
            "dominantSoilSeries": "SOIL_SER",
            "walkshedSoilPh": "SOIL_PH",
            "recommendedWalkshedSpecies": "REC_TREES",
        },
    )

    write_zipped_shapefile(
        gdf_twin_lots,
        "05_TwinCorridor_298_Lots_Plantability_Shapefile.zip",
        {
            "lotId": "LOT_ID",
            "subdivision": "SUBDIVISN",
            "yearBuilt": "YR_BUILT",
            "lotSqFt": "LOT_SQFT",
            "totalTrees": "TOT_TREES",
            "shadeTrees": "SHADE_TREE",
            "palmTrees": "PALM_TREES",
            "trueNonPalmShadePct": "SHADE_PCT",
            "front330pmShadePct": "SHD_330PM",
            "frontSkyViewFactor": "FRONT_SVF",
            "plantableFrontSqFt": "LAWN_SQFT",
            "pavedFrontSqFt": "PAVED_SQFT",
            "plantingCode": "PLANT_CODE",
            "annualKwhSaved": "KWH_SAVED",
        },
    )

    write_zipped_shapefile(
        gdf_twin_crowns,
        "06_TwinCorridor_557_Tree_Crowns_Shapefile.zip",
        {
            "crownId": "CROWN_ID",
            "lotId": "LOT_ID",
            "subdivision": "SUBDIVISN",
            "guildShort": "GUILD",
            "primaryCandidate": "SPECIES_ID",
            "isShadeTree": "IS_SHADE",
            "yardZone": "YARD_ZONE",
            "heightM": "HEIGHT_M",
            "heightFt": "HEIGHT_FT",
            "crownDiamFt": "SPREAD_FT",
            "crownAreaSqFt": "AREA_SQFT",
            "winterRetention": "WIN_NDVI",
            "kwhSavedYr": "KWH_YR",
        },
    )

    # 3. Clean XY CSV for Lesson 1 ("XY Table To Point")
    xy_csv = OUT_DIR / "07_CoolSchools_14_Campuses_XY_Table.csv"
    gdf_schools.drop(columns=["geometry"]).to_csv(xy_csv, index=False)
    print(f"   ✓ Wrote {xy_csv.name}")


if __name__ == "__main__":
    main()
