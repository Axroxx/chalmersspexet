import pandas as pd
import os
import urllib.parse
from pathlib import Path

def find_matching_images(folder_path, year, spex_name, file_type="main"):
    """Find images that match year and first two letters of spex name"""
    matches = []
    if not os.path.exists(folder_path):
        print(f"Warning: Folder {folder_path} does not exist")
        return matches
    
    # Get first two letters of spex name for matching (case insensitive)
    spex_prefix = spex_name[:2].lower() if len(spex_name) >= 2 else spex_name.lower()
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            # Check if filename starts with year (case insensitive)
            if filename.lower().startswith(str(year).lower()):
                # Extract the part after year and space
                rest_of_name = filename[len(str(year)):].strip()
                if rest_of_name.startswith(' '):
                    rest_of_name = rest_of_name[1:]  # Remove leading space
                
                # Check if first two letters match (case insensitive)
                if len(rest_of_name) >= 2 and rest_of_name[:2].lower() == spex_prefix:
                    matches.append(filename)
    
    return matches

def find_character_image(folder_path, year, spex, character):
    """Find character image that matches the pattern but don't rename it"""
    if not os.path.exists(folder_path):
        print(f"Warning: Folder {folder_path} does not exist")
        return None
    
    # Build the expected pattern (case insensitive search)
    expected_start = f"{year} {spex}".lower()
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            # Remove file extension for comparison
            name_without_ext = os.path.splitext(filename)[0]
            
            # Check if this matches our expected pattern (case insensitive)
            if name_without_ext.lower().startswith(expected_start):
                # Extract the character part (everything after "YEAR SPEX ")
                prefix_len = len(f"{year} {spex} ")
                if len(name_without_ext) > prefix_len:
                    file_character = name_without_ext[prefix_len:]
                    
                    # Check if this matches the character we're looking for (case insensitive)
                    if file_character.lower() == character.lower():
                        return filename
    
    return None

def find_and_rename_skivbild(folder_path, target_filename, new_id):
    """Find and rename skivbild image to match ID"""
    if not os.path.exists(folder_path):
        print(f"Warning: Folder {folder_path} does not exist")
        return None
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            # Check if this is the target file (case insensitive)
            if filename.lower() == target_filename.lower():
                # Rename to match the ID exactly
                file_extension = os.path.splitext(filename)[1]
                new_filename = f"{new_id}{file_extension}"
                
                old_path = os.path.join(folder_path, filename)
                new_path = os.path.join(folder_path, new_filename)
                
                try:
                    if filename != new_filename:  # Only rename if different
                        if os.path.exists(new_path):
                            print(f"Target file {new_filename} already exists, using existing")
                            return new_filename
                        else:
                            os.rename(old_path, new_path)
                            print(f"Renamed skivbild {filename} to {new_filename}")
                            return new_filename
                    else:
                        print(f"Skivbild {filename} already has correct name")
                        return filename
                except Exception as e:
                    print(f"Error renaming skivbild {filename}: {e}")
                    return filename  # Return original if rename fails
    
    return None

def generate_github_url(folder_name, filename):
    """Generate GitHub raw URL for the image"""
    base_url = "https://raw.githubusercontent.com/Axroxx/chalmersspexet/refs/heads/main"
    # URL encode the folder name and filename
    encoded_folder = urllib.parse.quote(folder_name)
    encoded_filename = urllib.parse.quote(filename)
    return f"{base_url}/{encoded_folder}/{encoded_filename}"

def process_main_file():
    """Process the main Chalmersspexet file"""
    print("Processing Chalmersspexet Main.xlsx...")
    
    try:
        df = pd.read_excel("Chalmersspexet Main.xlsx")
        
        # Add columns for image links if they don't exist
        image_columns = ['affischer_link', 'Skiva_link', 'västar_link', 'Roller_och_scen_link', 'Gruppbild_link']
        for col in image_columns:
            if col not in df.columns:
                df[col] = ''
        
        folders = {
            'affischer': 'affischer',
            'Skiva': 'Skiva', 
            'västar': 'västar',
            'Roller och scen': 'Roller och scen',
            'Gruppbild': 'Gruppbild'
        }
        
        for index, row in df.iterrows():
            year = row['År']
            spex = row['Spex']
            row_id = row['ID']
            
            print(f"Processing row {index + 1}: {year} {spex}")
            
            # Process each folder type
            for folder_key, folder_name in folders.items():
                matches = find_matching_images(folder_name, year, spex)
                
                if matches:
                    # Always rename to the exact ID (case sensitive)
                    old_path = os.path.join(folder_name, matches[0])
                    file_extension = os.path.splitext(matches[0])[1]
                    new_filename = f"{row_id}{file_extension}"
                    new_path = os.path.join(folder_name, new_filename)
                    
                    # Always try to rename to match ID exactly
                    if os.path.exists(old_path):
                        try:
                            if matches[0] != new_filename:  # Only rename if different
                                # Check if target file already exists
                                if os.path.exists(new_path):
                                    print(f"Target file {new_filename} already exists, skipping rename")
                                    new_filename = matches[0]
                                else:
                                    os.rename(old_path, new_path)
                                    print(f"Renamed {matches[0]} to {new_filename}")
                            else:
                                print(f"File {matches[0]} already has correct name")
                        except Exception as e:
                            print(f"Error renaming {matches[0]}: {e}")
                            new_filename = matches[0]  # Keep original name if rename fails
                    else:
                        new_filename = matches[0]
                    
                    # Generate GitHub link using the new filename
                    github_url = generate_github_url(folder_name, new_filename)
                    
                    # Update the corresponding link column
                    link_column = f"{folder_key}_link" if folder_key != 'Roller och scen' else 'Roller_och_scen_link'
                    df.at[index, link_column] = github_url
                    
                    print(f"Added link for {folder_key}: {github_url}")
            
            # Check bilder folder (special case)
            bilder_folder = os.path.join('bilder', str(row_id))
            if os.path.exists(bilder_folder):
                # Add all images in the bilder subfolder
                bilder_links = []
                for img_file in os.listdir(bilder_folder):
                    if img_file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                        bilder_url = generate_github_url(f"bilder/{row_id}", img_file)
                        bilder_links.append(bilder_url)
                
                if bilder_links:
                    if 'bilder_links' not in df.columns:
                        df['bilder_links'] = ''
                    df.at[index, 'bilder_links'] = '; '.join(bilder_links)
                    print(f"Added bilder links: {len(bilder_links)} images")
        
        # Save updated file
        df.to_excel("Chalmersspexet Main_updated.xlsx", index=False)
        print("Saved updated main file as 'Chalmersspexet Main_updated.xlsx'")
        
    except Exception as e:
        print(f"Error processing main file: {e}")

def process_characters_file():
    """Process the Karaktärer file"""
    print("\nProcessing Karaktärer.xlsx...")
    
    try:
        df = pd.read_excel("Karaktärer.xlsx")
        
        # Add Bild_link column if it doesn't exist
        if 'Bild_link' not in df.columns:
            df['Bild_link'] = ''
        
        for index, row in df.iterrows():
            year = row['År']
            spex = row['Spex']
            character = row['karaktärer']
            
            print(f"Processing character row {index + 1}: {year} {spex} - {character}")
            
            # Look for image in Karaktärer folder (don't rename)
            folder_path = 'Karaktärer'
            matching_file = find_character_image(folder_path, year, spex, character)
            
            if matching_file:
                github_url = generate_github_url(folder_path, matching_file)
                df.at[index, 'Bild_link'] = github_url
                print(f"Added character link: {github_url}")
            else:
                print(f"No matching image found for {year} {spex} {character}")
        
        # Save updated file
        df.to_excel("Karaktärer_updated.xlsx", index=False)
        print("Saved updated characters file as 'Karaktärer_updated.xlsx'")
        
    except Exception as e:
        print(f"Error processing characters file: {e}")

def process_songs_file():
    """Process the Spexlåtsregister file"""
    print("\nProcessing Spexlåtsregister.xlsx...")
    
    try:
        df = pd.read_excel("Spexlåtsregister.xlsx")
        
        # Add skivbilder_link column if it doesn't exist
        if 'skivbilder_link' not in df.columns:
            df['skivbilder_link'] = ''
        
        # Process unique combinations of ID and skivbilder
        processed_combinations = set()
        
        for index, row in df.iterrows():
            row_id = row['ID']
            skivbild = row['skivbilder']
            
            combination_key = (row_id, skivbild)
            
            if combination_key not in processed_combinations:
                print(f"Processing song row {index + 1}: ID {row_id}, Image {skivbild}")
                
                # Look for image in Skiva folder and rename it
                folder_path = 'Skiva'
                renamed_file = find_and_rename_skivbild(folder_path, skivbild, row_id)
                
                if renamed_file:
                    github_url = generate_github_url(folder_path, renamed_file)
                    
                    # Update all rows with this combination
                    mask = (df['ID'] == row_id) & (df['skivbilder'] == skivbild)
                    df.loc[mask, 'skivbilder_link'] = github_url
                    
                    print(f"Added song image link: {github_url}")
                else:
                    print(f"No matching skivbild found: {skivbild}")
                
                processed_combinations.add(combination_key)
        
        # Save updated file
        df.to_excel("Spexlåtsregister_updated.xlsx", index=False)
        print("Saved updated songs file as 'Spexlåtsregister_updated.xlsx'")
        
    except Exception as e:
        print(f"Error processing songs file: {e}")

def main():
    """Main function to process all files"""
    print("Starting Chalmersspexet Image Link Generator...")
    print("=" * 50)
    
    # Check if Excel files exist
    required_files = ["Chalmersspexet Main.xlsx", "Karaktärer.xlsx", "Spexlåtsregister.xlsx"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"Error: Missing required files: {missing_files}")
        return
    
    # Process each file
    process_main_file()
    process_characters_file()
    process_songs_file()
    
    print("\n" + "=" * 50)
    print("Processing completed!")
    print("Updated files have been created with '_updated' suffix.")
    print("GitHub links have been added to the appropriate columns.")

if __name__ == "__main__":
    main()