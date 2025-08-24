import os
from PIL import Image

def convert_to_jpg(folder):
    # Loop through all files in the folder
    for filename in os.listdir(folder):
        filepath = os.path.join(folder, filename)
        
        # Skip if not a file
        if not os.path.isfile(filepath):
            continue
        
        # Get file extension
        file_ext = os.path.splitext(filename)[1].lower()
        
        # Skip if already JPG
        if file_ext in [".jpg", ".jpeg"]:
            continue
        
        try:
            # Open image
            with Image.open(filepath) as img:
                # Convert to RGB to avoid errors with formats like PNG that support alpha
                rgb_img = img.convert("RGB")
                
                # Create new filename
                new_filename = os.path.splitext(filename)[0] + ".jpg"
                new_filepath = os.path.join(folder, new_filename)
                
                # Save as JPG
                rgb_img.save(new_filepath, "JPEG")
                print(f"Converted: {filename} -> {new_filename}")
        except Exception as e:
            print(f"Skipping {filename}: {e}")

if __name__ == "__main__":
    script_folder = os.path.dirname(os.path.abspath(__file__))
    convert_to_jpg(script_folder)
