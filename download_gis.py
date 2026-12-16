
import requests
import json
import os
import time

# ArcGIS soil salinity layer
BASE_URL = (
    "https://arcgis.sdi.abudhabi.ae/agspublish/rest/services/"
    "OpenData/ADSDI_OpenData/MapServer/181/query"
)

OUTPUT_FILE = "data/gis/soil_salinity_0_50cm.geojson"

# Fields we need
FIELDS = "OBJECTID,CATEGORY,RATING,HECTARES,CONFIDENCELEVEL"

# Step 1: Retrieve all feature IDs
print("Getting feature IDs...")

response = requests.get(
    BASE_URL,
    params={
        "where": "1=1",
        "returnIdsOnly": "true",
        "f": "json"
    },
    timeout=60
)
response.raise_for_status()

data = response.json()
object_ids = data.get("objectIds", [])

if not object_ids:
    raise RuntimeError("No feature IDs returned. Check the ArcGIS service.")

object_ids.sort()

print(f"Found {len(object_ids)} features.")

# Step 2: Download polygons in batches
all_features = []
batch_size = 50

for start in range(0, len(object_ids), batch_size):

    batch = object_ids[start:start + batch_size]

    print(
        f"Downloading batch "
        f"{start // batch_size + 1} "
        f"of {(len(object_ids) + batch_size - 1) // batch_size}..."
    )

    response = requests.get(
        BASE_URL,
        params={
            "objectIds": ",".join(map(str, batch)),
            "outFields": FIELDS,
            "returnGeometry": "true",
            "outSR": "4326",
            "f": "geojson"
        },
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    if "error" in result:
        raise RuntimeError(result["error"])

    features = result.get("features", [])

    if len(features) != len(batch):
        raise RuntimeError(
            f"Expected {len(batch)} features, "
            f"but received {len(features)}."
        )

    all_features.extend(features)

    print(f"  Retrieved {len(features)} features.")

    time.sleep(0.2)

# Step 3: Save combined GeoJSON
geojson = {
    "type": "FeatureCollection",
    "features": all_features
}

os.makedirs("data/gis", exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(geojson, file)

print("\nDownload complete!")
print(f"Total features: {len(all_features)}")
print(f"Saved to: {OUTPUT_FILE}")
