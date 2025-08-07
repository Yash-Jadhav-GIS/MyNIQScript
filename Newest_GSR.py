import time
import os
import geopandas as gpd
import simplekml
import multiprocessing
from shapely.ops import unary_union
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom

def process_polygon(unique_id, gdf, output_directory, id_column):
    try:
        filtered_gdf = gdf[gdf[id_column] == unique_id]
        combined_geometry = unary_union(filtered_gdf.geometry)
        output_kml_path = os.path.join(output_directory, f"{unique_id}.kml")
        from xml.etree.ElementTree import Element, SubElement
        kml = Element('kml', xmlns="http://earth.google.com/kml/2.2")
        document = SubElement(kml, 'Document')
        SubElement(document, 'name').text = str(unique_id)
        SubElement(document, 'open').text = "1"
        for style_id in ["for_block_styling", "for_sub_block_styling"]:
            style = SubElement(document, "Style", id=style_id)
            line_style = SubElement(style, "LineStyle")
            SubElement(line_style, "color").text = "ff0000ff"
            SubElement(line_style, "width").text = "2"
            poly_style = SubElement(style, "PolyStyle")
            SubElement(poly_style, "fill").text = "0"
        for style_map_id, ref in zip(["sty_for_block_styling", "sty_for_sub_block_styling"], ["for_block_styling", "for_sub_block_styling"]):
            style_map = SubElement(document, "StyleMap", id=style_map_id)
            for key in ["normal", "highlight"]:
                pair = SubElement(style_map, "Pair")
                SubElement(pair, "key").text = key
                SubElement(pair, "styleUrl").text = f"#{ref}"
        folder = SubElement(document, "Folder")
        SubElement(folder, "name").text = str(unique_id)
        placemark = SubElement(folder, "Placemark")
        SubElement(placemark, "name").text = str(unique_id)
        SubElement(placemark, "styleUrl").text = "#sty_for_block_styling"
        def add_polygon_to_placemark(placemark, polygon_geom):
            polygon = SubElement(placemark, "Polygon")
            outer_boundary = SubElement(polygon, "outerBoundaryIs")
            linear_ring = SubElement(outer_boundary, "LinearRing")
            SubElement(linear_ring, "tessellate").text = "1"
            coords_elem = SubElement(linear_ring, "coordinates")
            coords = []
            for coord in polygon_geom.exterior.coords:
                x, y = coord[:2]
                coords.append(f"{x},{y},0.00000")
            indent = ' ' * 28  # 28 spaces to match <coordinates> indentation
            coords_elem.text = "\n" + "\n".join(f"{indent}{c}" for c in coords) + "\n" + ' ' * 24
        if combined_geometry.geom_type == "Polygon":
            add_polygon_to_placemark(placemark, combined_geometry)
        elif combined_geometry.geom_type == "MultiPolygon":
            for poly in combined_geometry.geoms:
                add_polygon_to_placemark(placemark, poly)
        xmlstr = minidom.parseString(ET.tostring(kml, encoding='utf-8')).toprettyxml(indent="    ")
        lines = [line for line in xmlstr.splitlines() if line.strip()]
        # Remove any duplicate XML declaration
        if lines and lines[0].startswith('<?xml'):
            lines = lines[1:]
        with open(output_kml_path, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write("\n".join(lines))
        print(f"Saved: {output_kml_path}")
    except Exception as e:
        print(f"Error processing {unique_id}: {e}")

# region Useless functions for KML formatting and conversion
# def kml_convertor(input_file, output_file):
#     tree = ET.parse(input_file)
#     root = tree.getroot()
#     ns = {'kml': 'http://www.opengis.net/kml/2.2'}
#     # Check if the file already has the correct properties
#     if root.tag == "{http://earth.google.com/kml/2.2}kml":
#         return
#     ET.register_namespace('', "http://earth.google.com/kml/2.2")
#     new_root = ET.Element("kml", xmlns="http://earth.google.com/kml/2.2")
#     new_document = ET.SubElement(new_root, "Document")
#     folder_name = root.find('kml:Document/kml:Folder/kml:name', ns).text
#     ET.SubElement(new_document, "name").text = folder_name
#     ET.SubElement(new_document, "open").text = "1"
#     for style_id in ["for_block_styling", "for_sub_block_styling"]:
#         style = ET.SubElement(new_document, "Style", id=style_id)
#         line_style = ET.SubElement(style, "LineStyle")
#         ET.SubElement(line_style, "color").text = "ff0000ff"
#         ET.SubElement(line_style, "width").text = "2"
#         poly_style = ET.SubElement(style, "PolyStyle")
#         ET.SubElement(poly_style, "fill").text = "0"
#     for style_map_id in ["sty_for_block_styling", "sty_for_sub_block_styling"]:
#         style_map = ET.SubElement(new_document, "StyleMap", id=style_map_id)
#         for key in ["normal", "highlight"]:
#             pair = ET.SubElement(style_map, "Pair")
#             ET.SubElement(pair, "key").text = key
#             ET.SubElement(pair, "styleUrl").text = f"#{style_map_id.replace('sty_', '')}"
#     new_folder = ET.SubElement(new_document, "Folder")
#     ET.SubElement(new_folder, "name").text = folder_name
#     placemark = ET.SubElement(new_folder, "Placemark")
#     ET.SubElement(placemark, "name").text = folder_name
#     ET.SubElement(placemark, "styleUrl").text = "#sty_for_block_styling"
#     polygon = root.find('.//kml:Polygon', ns)
#     new_polygon = ET.SubElement(placemark, "Polygon")
#     outer_boundary = ET.SubElement(new_polygon, "outerBoundaryIs")
#     linear_ring = ET.SubElement(outer_boundary, "LinearRing")
#     ET.SubElement(linear_ring, "tessellate").text = "1"
#     coordinates = polygon.find('.//kml:coordinates', ns).text.strip()
#     new_coordinates = []
#     for coord in coordinates.split():
#         lon, lat = coord.split(',')[:2]
#         new_coordinates.append(f"{lon},{lat},0.0000")
#     ET.SubElement(linear_ring, "coordinates").text = " ".join(new_coordinates)
#     tree = ET.ElementTree(new_root)
#     tree.write(output_file, encoding="UTF-8", xml_declaration=True)
# endregion
def pretty_print_xml(xml_string):
    dom = minidom.parseString(xml_string)
    pretty_xml_as_string = dom.toprettyxml(indent="    ")
    pretty_xml_as_string = '\n'.join(pretty_xml_as_string.split('\n')[1:])
    return pretty_xml_as_string

def format_coordinates(xml_string):
    tree = ET.ElementTree(ET.fromstring(xml_string))
    for elem in tree.iter():
        if elem.tag.endswith('coordinates'):
            coords = elem.text.strip().split(' ')
            formatted_coords = '\n'.join([coord.strip() for coord in coords])
            elem.text = '\n' + formatted_coords + '\n'
    return ET.tostring(tree.getroot(), encoding='unicode')
# region Reformatear KML
# def reformatear_kml(input_file, output_file):
#     with open(input_file, 'r', encoding='utf-8') as file:
#         xml_content = file.read()
#     formatted_xml = format_coordinates(xml_content)
#     pretty_xml = pretty_print_xml(formatted_xml)
#     header = '<?xml version="1.0" encoding="UTF-8"?>\n'
#     pretty_xml_with_header = header + pretty_xml
#     with open(output_file, 'w', encoding='utf-8') as file:
#         file.write(pretty_xml_with_header)
# endregion

def main():
    print("--- Shapefile to KML Converter ---")
    input_shapefile = input("Enter the path to the input shapefile: ").strip()
    output_directory = input("Enter the path to the output folder: ").strip()
    id_column = input("Enter the attribute column name for unique IDs: ").strip()
    os.makedirs(output_directory, exist_ok=True)
    gdf = gpd.read_file(input_shapefile)
    if id_column not in gdf.columns:
        raise ValueError(f"Column '{id_column}' not found in the shapefile.")
    unique_ids = gdf[id_column].unique()
    print(f"Number of polygons to process: {len(unique_ids)}")
    start_time = time.time()  # Start timer
    with multiprocessing.Pool(processes=max(1, multiprocessing.cpu_count() - 1)) as pool:
        pool.starmap(process_polygon, [(uid, gdf, output_directory, id_column) for uid in unique_ids])
    end_time = time.time()  # End timer
    print("KML files have been saved and formatted successfully!")
    # Count the number of KML files in the output directory
    kml_count = len([f for f in os.listdir(output_directory) if f.lower().endswith('.kml')])
    print(f"Number of KML files generated: {kml_count}")
    elapsed_seconds = end_time - start_time
    elapsed_minutes = elapsed_seconds / 60
    print(f"Processed {len(unique_ids)} polygons in ({elapsed_minutes:.2f} minutes).")
if __name__ == "__main__":
    main()
