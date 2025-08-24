import os
import pandas as pd
from openpyxl import load_workbook
from PIL import Image

# Paths
excel_file = "Chalmersspexet Main.xlsx"

# Load Excel
wb = load_workbook(excel_file)
ws = wb.active

# Convert to pandas for easier manipulation
df = pd.read_excel(excel_file)

# Ensure needed columns exist
if not {"År", "Spex"}.issubset(df.columns):
    raise ValueError("Excel file must contain columns 'År' and 'Spex'")

# --- Let user choose column ---
columns = [c for c in df.columns if c not in ["År", "Spex"]]
if not columns:
    print("No extra columns found. You must create one.")
    col_name = input("Enter a new column name: ").strip()
    df[col_name] = ""
else:
    if len(columns) == 1:
        col_name = columns[0]
        print(f"Only one column found, using '{col_name}'.")
    else:
        print("Available columns:")
        for i, c in enumerate(columns, 1):
            print(f"{i}. {c}")
        col_choice = int(input("Select column number: ")) - 1
        col_name = columns[col_choice]

# --- Let user choose folder ---
folders = [f for f in os.listdir() if os.path.isdir(f)]
if not folders:
    raise ValueError("No folders found in current directory.")
if len(folders) == 1:
    folder = folders[0]
    print(f"Only one folder found, using '{folder}'.")
else:
    print("Available folders:")
    for i, f in enumerate(folders, 1):
        print(f"{i}. {f}")
    folder_choice = int(input("Select folder number: ")) - 1
    folder = folders[folder_choice]

# Add column if missing
if col_name not in df.columns:
    df[col_name] = ""

# Function to convert images to JPG
def convert_to_jpg(file_path):
    try:
        img = Image.open(file_path)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        new_path = os.path.splitext(file_path)[0] + ".jpg"
        img.save(new_path, "JPEG")
        if new_path != file_path:
            os.remove(file_path)
        return new_path
    except Exception as e:
        print(f"Skipping non-image file {file_path}: {e}")
        return file_path

# Function to rename and link files
def process_images(folder, col_name):
    for i, row in df.iterrows():
        year = str(row["År"])
        spex = str(row["Spex"]).strip().replace(" ", "_").lower()

        # Find file with matching year
        for file in os.listdir(folder):
            name, ext = os.path.splitext(file)
            if name == year:
                new_name = f"{year}_{spex}{ext}"
                old_path = os.path.join(folder, file)
                new_path = os.path.join(folder, new_name)

                # Rename file if not already renamed
                if not os.path.exists(new_path):
                    os.rename(old_path, new_path)

                # Convert to JPG if needed
                final_path = convert_to_jpg(new_path)

                # Save relative path
                df.at[i, col_name] = os.path.join(folder, os.path.basename(final_path))
                break

# Process the chosen folder/column
process_images(folder, col_name)

# Save back to Excel
with pd.ExcelWriter(excel_file, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
    df.to_excel(writer, index=False, sheet_name=ws.title)

print(f"Done! Files from '{folder}' renamed/converted and Excel updated in column '{col_name}'.")