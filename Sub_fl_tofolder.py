import os
import shutil

# Define the source directory containing .kml files (possibly in subfolders)
source_directory = r"C:\\Users\\JUBH2001\\Desktop\\India\\Maharastra\\output"

# Define the destination directory where you want to collect all .kml files
destination_directory = r"C:\\Users\\JUBH2001\\Desktop\\India\\Maharastra\\new_optinal"

# Make sure the destination directory exists
os.makedirs(destination_directory, exist_ok=True)

# Walk through all subdirectories in the source directory
for root, dirs, files in os.walk(source_directory):
    for file in files:
        if file.endswith(".kml"):
            source_path = os.path.join(root, file)
            destination_path = os.path.join(destination_directory, file)

            # If a file with the same name exists, add a number to the filename to avoid overwrite
            base_name, extension = os.path.splitext(file)
            counter = 1
            while os.path.exists(destination_path):
                destination_path = os.path.join(destination_directory, f"{base_name}_{counter}{extension}")
                counter += 1

            shutil.move(source_path, destination_path)
            print(f"Moved: {file} from {root}")

print("All .kml files have been moved to the destination folder.")