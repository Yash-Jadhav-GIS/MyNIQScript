# color: red, width : 2, name: textstring

import os
from xml.etree import ElementTree as ET

# Get the layer by name
layer_name = "exp"  # Replace with your actual layer name
layer = QgsProject.instance().mapLayersByName(layer_name)[0]

# Set it as the active layer
iface.setActiveLayer(layer)

# Get the active layer
layer = iface.activeLayer()
if not layer:
    print("No active layer selected!")
    exit()

# Define output folder
output_folder = "C:\\TZ22k\\Cython_test\\"
os.makedirs(output_folder, exist_ok=True)

# Column containing unique IDs
id_column = "ssu"

# Check if column exists
if id_column not in [field.name() for field in layer.fields()]:
    print(f"Column '{id_column}' not found!")
    exit()

# Function to modify KML styles after export
def modify_kml_styles(kml_file, feature_name):
    tree = ET.parse(kml_file)
    root = tree.getroot()

    # Define KML namespace
    ns = {"kml": "http://www.opengis.net/kml/2.2"}

    # Find all Placemark elements to modify name and styles
    for placemark in root.findall(".//kml:Placemark", ns):
        # Set correct name to feature
        name_tag = placemark.find("kml:name", ns)
        if name_tag is not None:
            name_tag.text = feature_name

        # Modify LineStyle
        style = ET.SubElement(placemark, "Style")
        linestyle = ET.SubElement(style, "LineStyle")
        ET.SubElement(linestyle, "color").text = "ff0000ff"  # Red (ABGR)
        ET.SubElement(linestyle, "width").text = "2.0"  # Line width 2.0

        # Modify PolyStyle (transparent fill)
        polystyle = ET.SubElement(style, "PolyStyle")
        ET.SubElement(polystyle, "color").text = "00ffffff"  # Transparent fill
        ET.SubElement(polystyle, "outline").text = "1"  # Keep the border

    # Save modified KML
    tree.write(kml_file, encoding="utf-8", xml_declaration=True)

# Loop through unique IDs and export each as KML
for feature in layer.getFeatures():
    # Get unique ID as a string to preserve leading zeros
    unique_id = str(feature[id_column])

    # Select feature by expression
    layer.selectByExpression(f'"{id_column}" = \'{unique_id}\'')
    
    # Define output KML path
    output_kml = os.path.join(output_folder, f"{unique_id}.kml")
    
    # Export selected feature to KML
    QgsVectorFileWriter.writeAsVectorFormat(
        layer, output_kml, "UTF-8", layer.crs(), "KML", onlySelected=True
    )
    print(f"KML exported: {output_kml}")

    # Modify KML styles and fix feature name
    modify_kml_styles(output_kml, unique_id)
    print(f"Styles and name updated: {output_kml}")

# Clear selection after export
layer.removeSelection()
print("All KML files exported successfully with correct names and styles!")
