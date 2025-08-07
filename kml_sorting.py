import os
import shutil
# Define source and destination directories
kml_directory = r"C:\\Script\\create_folders\\52_gsr\\" # Change this to your actual KML folder
folders_directory = r"C:\\Script\\create_folders\\Op\\"  # Change this to your actual folders directory
# Get list of folders in the destination directory
existing_folders = set(os.listdir(folders_directory))
# Iterate over each KML file in the source directory
for kml_file in os.listdir(kml_directory):
    if kml_file.endswith(".kml"):  # Check if it's a KML file
        file_prefix = kml_file[:5]  # Extract first five characters
        # Check if a matching folder exists
        if file_prefix in existing_folders:
            src_path = os.path.join(kml_directory, kml_file)
            dest_path = os.path.join(folders_directory, file_prefix, kml_file)
            # Move the file to the matching folder
            shutil.move(src_path, dest_path)
            print(f"Moved {kml_file} -> {file_prefix}/")
        else:
            print(f"No matching folder for {kml_file}")
print(" File sorting completed!")