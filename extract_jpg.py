# extract jpeg images from given directory according to given excel file and save it in another folder 

import os
import pandas as pd
import shutil

# Paths
excel_file_path = "C:\\JPG\\book113.xlsx"  # Path to the Excel file
images_directory = "C:\\JPG\\JPEGES311\\"  # Path where .jpg images are stored
output_directory = "C:\\JPG\\Op_jpg\\"  # Path to save the extracted images

# Ensure output directory exists
os.makedirs(output_directory, exist_ok=True)

# Load the Excel file
df = pd.read_excel(excel_file_path)

# Specify the column containing image file names
image_column = "PSU"  # Replace with your column name in the Excel sheet

# Convert all values in the column to strings
df[image_column] = df[image_column].astype(str)

# Process each image
for image_name in df[image_column]:
    # Append ".jpg" if the file names in the column do not include extensions
    if not image_name.endswith('.jpg'):
        image_name += '.jpg'
    
    # Full path to the image file
    image_path = os.path.join(images_directory, image_name)
    
    # Check if the image file exists in the source directory
    if os.path.exists(image_path):
        # Copy the image to the output directory
        shutil.copy(image_path, output_directory)
        print(f"Copied: {image_name}")
    else:
        print(f"File not found: {image_name}")

print("Image extraction completed.")
