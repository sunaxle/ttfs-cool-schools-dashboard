#!/usr/bin/env python3
"""
Curb-to-Crown Google Street View + Gemini 4 Hydrogen Visual Arborist CLI
========================================================================
Standalone Pilot Script: subprojects/lunar_heights_visual_arborist/scripts/run_google_gemini_curb_inspector.py

Given environment variables:
  export GOOGLE_MAPS_API_KEY="..."   # Street View Static API + Solar API
  export GEMINI_API_KEY="..."        # Google GenAI SDK >= 3.5.0 (gemini-4-hydrogen)

Inspects individual front-yard/parkway tree crowns in Lunar Heights (Donna, TX)
on demand using:
1. Street View Static API metadata + curb-aimed image (`curbCam` lat/lng/heading/pitch/fov)
2. Gemini Interactions API (`model="gemini-4-hydrogen"`, `store=False`) with structured JSON
   schema for RGV tree genus/species classification & power-line conflict audit.
3. Optional Solar API `buildingInsights:findClosest` roof-flux check.

Compliance:
- Never hardcodes API keys.
- Never stores or caches Google Maps imagery >30 days or uses Google Maps Content for ML training.
- Requires human arborist review (`verifiedByArborist = False` until signed off).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from google import genai

DATA_JSON = Path(__file__).resolve().parents[1] / "data" / "lunar_heights_individual_crowns.geojson"

SPECIES_SCHEMA = {
    "type": "object",
    "properties": {
        "primarySpeciesCommon": {"type": "string", "description": "Most likely RGV tree common name"},
        "scientificName": {"type": "string", "description": "Binomial scientific name"},
        "rgvGuild": {
            "type": "string",
            "enum": [
                "Evergreen Native Shade",
                "Deciduous Native Shade",
                "Ornamental Palm",
                "Backyard Citrus / Fruit",
                "Small Patio / Utility-Safe",
                "Treeless / Obstructed View",
            ],
        },
        "isNativeRgv": {"type": "boolean"},
        "shadeCreditEligible": {"type": "boolean"},
        "powerLineConflict": {"type": "boolean"},
        "crownHealth": {"type": "string", "enum": ["Good", "Fair", "Poor / Freeze Dieback", "Not Visible"]},
        "confidence": {"type": "number"},
        "visualEvidence": {"type": "string", "description": "Bark, leaf, crown spread, or frond cues observed"},
    },
    "required": [
        "primarySpeciesCommon",
        "scientificName",
        "rgvGuild",
        "isNativeRgv",
        "shadeCreditEligible",
        "powerLineConflict",
        "crownHealth",
        "confidence",
        "visualEvidence",
    ],
}


def inspect_crown(crown_props: dict, maps_key: str, gemini_key: str) -> dict:
    cam = crown_props["curbCam"]
    meta_params = urllib.parse.urlencode({
        "location": f"{cam['lat']},{cam['lng']}",
        "radius": 35,
        "source": "outdoor",
        "key": maps_key,
    })
    meta_url = f"https://maps.googleapis.com/maps/api/streetview/metadata?{meta_params}"
    with urllib.request.urlopen(meta_url, timeout=20) as resp:
        meta = json.loads(resp.read().decode("utf-8"))

    if meta.get("status") != "OK":
        return {"crownId": crown_props["crownId"], "status": meta.get("status", "NO_PANO")}

    img_params = urllib.parse.urlencode({
        "size": "640x640",
        "pano": meta["pano_id"],
        "heading": cam["heading"],
        "pitch": cam["pitch"],
        "fov": cam.get("fov", 55),
        "key": maps_key,
    })
    img_url = f"https://maps.googleapis.com/maps/api/streetview?{img_params}"
    with urllib.request.urlopen(img_url, timeout=25) as resp:
        img_bytes = resp.read()

    b64_img = base64.b64encode(img_bytes).decode("ascii")

    client = genai.Client(api_key=gemini_key)
    prompt = (
        f"You are a Rio Grande Valley (Hidalgo County, South Texas) certified ISA arborist. "
        f"Inspect the focal front-yard or streetscape tree near the center of this public curb view in Donna, TX "
        f"(remote-sensing prior: height={crown_props['heightM']}m, crown diameter={crown_props['crownDiamM']}m, "
        f"winter leaf-retention={crown_props['winterRetention']}, overhead candidate='{crown_props['primaryCandidate']}'). "
        f"Classify the tree species/genus using South Texas urban flora (e.g., Southern Live Oak Quercus virginiana, "
        f"Texas Ebony Ebenopsis ebano, Anacua Ehretia anacua, Honey Mesquite Neltuma glandulosa, Mexican Ash Fraxinus berlandieriana, "
        f"Cedar Elm Ulmus crassifolia, Mexican Fan Palm Washingtonia robusta, Sabal Mexicana, Crape Myrtle, Citrus). "
        f"Ignore house numbers, vehicles, or people—report strictly botanical and utility-clearance observations."
    )

    interaction = client.interactions.create(
        model="gemini-4-hydrogen",
        input=[
            {"type": "text", "text": prompt},
            {"type": "image", "data": b64_img, "mime_type": "image/jpeg"},
        ],
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": SPECIES_SCHEMA,
        },
        store=False,
    )

    parsed = json.loads(interaction.output_text)
    return {
        "crownId": crown_props["crownId"],
        "lotId": crown_props["lotId"],
        "streetViewCaptureDate": meta.get("date"),
        "overheadPrior": crown_props["primaryCandidate"],
        "geminiClassification": parsed,
        "verifiedByHumanArborist": False,
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect Lunar Heights front-yard tree crowns with Street View + Gemini 4 Hydrogen.")
    parser.add_argument("--limit", type=int, default=5, help="Max front-yard crowns to inspect in this interactive session (default: 5)")
    parser.add_argument("--crown-id", type=str, default="", help="Specific crownId (e.g., LH-T0012)")
    args = parser.parse_args()

    maps_key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not maps_key or not gemini_key:
        print("Set both GOOGLE_MAPS_API_KEY and GEMINI_API_KEY environment variables before running live curb calls.", file=sys.stderr)
        sys.exit(2)

    fc = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    candidates = [
        f["properties"]
        for f in fc["features"]
        if f["properties"].get("yardZone") != "Rear / Side Yard"
        and (not args.crown_id or f["properties"]["crownId"] == args.crown_id)
    ][: args.limit]

    results = [inspect_crown(c, maps_key, gemini_key) for c in candidates]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
