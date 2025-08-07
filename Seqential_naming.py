from PyQt5.QtCore import QVariant
from qgis.core import *
import os

# === User Settings ===
layer_name = "your_layer_name_here"  # Replace with actual QGIS layer name
group_column = "UBIGEO"
new_column = "new_ID"
suffix = "B0"

# === Get layer by name ===
layer = None
for lyr in QgsProject.instance().mapLayers().values():
    if lyr.name() == layer_name:
        layer = lyr
        break

if not layer or not layer.isValid():
    raise Exception(f"Layer '{layer_name}' not found or invalid!")

# === Generate paths and names ===
input_path = layer.source()
input_dir = os.path.dirname(input_path)
output_layer_name = f"{layer_name}_renamed"
output_filename = f"{output_layer_name}.shp"
output_path = os.path.join(input_dir, output_filename)

# === Add new_ID field if not present ===
provider = layer.dataProvider()
if new_column not in [field.name() for field in provider.fields()]:
    provider.addAttributes([QgsField(new_column, QVariant.String)])
    layer.updateFields()

# === Group features ===
grouped_features = {}
for feature in layer.getFeatures():
    group_val = feature[group_column]
    grouped_features.setdefault(group_val, []).append(feature)

# === Start editing and assign sorted IDs ===
layer.startEditing()

for group_val, features in grouped_features.items():
    features_sorted = sorted(
        features,
        key=lambda f: (
            -f.geometry().centroid().asPoint().y(),
            f.geometry().centroid().asPoint().x()
        )
    )
    for idx, feature in enumerate(features_sorted, start=1):
        id_str = f"{group_val}{suffix}{idx:02d}"  # Two-digit padded
        layer.changeAttributeValue(feature.id(), layer.fields().indexOf(new_column), id_str)

layer.commitChanges()

# === Save to output shapefile ===
error = QgsVectorFileWriter.writeAsVectorFormat(layer, output_path, "utf-8", layer.crs(), "ESRI Shapefile")
if error[0] != QgsVectorFileWriter.NoError:
    print("❌ Error saving file:", error)
else:
    print(f"✅ IDs written to '{output_path}' in column '{new_column}'.")

    # === Load output into QGIS with custom name ===
    new_layer = QgsVectorLayer(output_path, output_layer_name, "ogr")
    if new_layer.isValid():
        QgsProject.instance().addMapLayer(new_layer)
    else:
        print("⚠️ Failed to load the output shapefile into QGIS.")
