
import geopandas as gpd
from pathlib import Path

# Original dataset
input_file = Path("data/gis/soil_salinity_0_50cm.geojson")

# Optimised output
output_file = Path("data/gis/soil_salinity_0_50cm_simplified.geojson")

print("Loading original GIS dataset...")

gdf = gpd.read_file(input_file)

print(f"Loaded {len(gdf)} polygons.")

# Reproject to UTM Zone 40N (metres)
print("Reprojecting geometries...")

gdf = gdf.to_crs(epsg=32640)

# Simplify polygon boundaries
print("Simplifying polygons...")

gdf["geometry"] = gdf.geometry.simplify(
    tolerance=10,
    preserve_topology=True
)

# Return to longitude/latitude
gdf = gdf.to_crs(epsg=4326)

# Save optimised GeoJSON
print("Saving optimised dataset...")

gdf.to_file(output_file, driver="GeoJSON")

print("\nOptimisation complete!")
print(f"Saved to: {output_file}")
print(f"Features: {len(gdf)}")
print(f"File size: {output_file.stat().st_size / (1024 * 1024):.2f} MB")
