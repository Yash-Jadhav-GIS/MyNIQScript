import os

import geopandas as gpd

from rtree import index
 
# Set input file paths

GRID_FILE = r"C:\python\mwanza\mwanza.shp"       # Grid polygons

BUILDING_FILE = r"C:\python\mwanza\building_footprint.shp"  # Building footprints

OUTPUT_FILE = r"C:\python\mwanza\output\mwanza.shp"  # Output file path
 
def count_buildings_in_grids(grid_file, building_file, output_file):

    """Deletes grids with 0 buildings and grids with more than 10 buildings."""

    # Load shapefiles

    grids = gpd.read_file(grid_file)

    buildings = gpd.read_file(building_file)
 
    # Ensure CRS matches

    if grids.crs != buildings.crs:

        buildings = buildings.to_crs(grids.crs)
 
    # Build spatial index for buildings (Speeds up intersection checks)

    spatial_index = index.Index()

    for i, building in enumerate(buildings.geometry):

        spatial_index.insert(i, building.bounds)
 
    # Count buildings inside each grid

    building_counts = []

    for grid_geom in grids.geometry:

        possible_buildings = [buildings.geometry[i] for i in spatial_index.intersection(grid_geom.bounds)]

        count = sum(grid_geom.intersects(build) for build in possible_buildings)

        building_counts.append(count)
 
    # Add counts to the grid dataframe

    grids["building_count"] = building_counts
 
    # Filter grids: Keep only grids with 1 to 10 buildings

    grids_filtered = grids[(grids["building_count"] > 0) & (grids["building_count"] <= 10)]
 
    # Save the filtered grids

    grids_filtered.to_file(output_file, driver="ESRI Shapefile")

    print(f"Original grids: {len(grids)}")

    print(f"Deleted grids: {len(grids) - len(grids_filtered)}")

    print(f"Remaining grids: {len(grids_filtered)}")

    print(f"Processed file saved at: {output_file}")
 
if __name__ == "__main__":

    count_buildings_in_grids(GRID_FILE, BUILDING_FILE, OUTPUT_FILE)
 