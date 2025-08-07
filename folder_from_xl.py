# Folder From Excel file 
# dependency
# pandas , openpyxl


import os
import pandas as pd
 
# Load the Excel file
file_path = "C:\\Script\\create_folders\\exp.xlsx" # Replace with your file path
df = pd.read_excel(file_path, engine='openpyxl')
 
# Create an output directory if it doesn't exist
output_dir = "C:\\Script\\create_folders\\Op\\"
os.makedirs(output_dir, exist_ok=True)
 
# Create separate folders for each ID inside the output directory
for id in df['name']:
    folder_name = os.path.join(output_dir, str(id))
    os.makedirs(folder_name, exist_ok=True)
 
print("Folders created successfully in the 'output' directory.")