#!/usr/bin/env python3
"""
Chalmersspexet History Web Scraper
Extracts character names, years, and images from the Chalmersspexet history page
and saves them to an Excel file with downloaded images.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
import urllib.parse
from pathlib import Path
import time
import re

def clean_filename(filename):
    """Clean filename to be filesystem-safe"""
    # Remove or replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove extra spaces and periods
    filename = re.sub(r'\.+$', '', filename.strip())
    # Replace multiple spaces/underscores with single underscore
    filename = re.sub(r'[_\s]+', '_', filename)
    # Replace & with _and_
    filename = filename.replace('&', '_and_')
    # Remove any remaining problematic characters
    filename = re.sub(r'[^\w\-_.]', '_', filename)
    return filename

def download_image(url, filepath):
    """Download an image from URL to filepath"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        print(f"✅ Downloaded: {filepath.name}")
        return True
    except Exception as e:
        print(f"❌ Failed to download {url}: {e}")
        return False

def scrape_chalmersspexet_history(url):
    """Scrape the Chalmersspexet history page"""
    
    # Create images directory
    images_dir = Path("images")
    images_dir.mkdir(exist_ok=True)
    
    # Get the webpage
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        print(f"✅ Successfully fetched webpage")
    except Exception as e:
        print(f"❌ Error fetching webpage: {e}")
        return
    
    # Lists to store extracted data
    data = []
    
    # Find all image containers - looking for the specific pattern
    # Images are in divs with class "img has-hover" and contain h4 + p for name/year
    
    # First, let's find all img tags that are not the banner
    img_containers = soup.find_all('div', class_='col-inner')
    
    print(f"Found {len(img_containers)} potential containers")
    
    for container in img_containers:
        # Look for an image in this container
        img_tag = container.find('img')
        if not img_tag:
            continue
            
        img_src = img_tag.get('src', '')
        if not img_src or 'Banner' in img_src:
            continue
            
        # Look for the character name (h4) and year (p) in this container
        name_elem = container.find('h4')
        if not name_elem:
            continue
            
        character_name = name_elem.get_text().strip()
        
        # Look for year in the next p element
        year_elem = name_elem.find_next('p')
        year = "Unknown"
        if year_elem:
            year_text = year_elem.get_text().strip()
            # Extract 4-digit year
            year_match = re.search(r'(19|20)\d{2}', year_text)
            if year_match:
                year = year_match.group()
        
        # Skip if we couldn't find essential information
        if not character_name or character_name in ['Bob', 'Vera']:  # These are just section headers
            continue
            
        # Make absolute URL if needed
        if img_src.startswith('//'):
            img_src = 'https:' + img_src
        elif img_src.startswith('/'):
            img_src = 'https://chalmersspexet.se' + img_src
            
        # Get file extension from URL
        parsed_url = urllib.parse.urlparse(img_src)
        file_ext = os.path.splitext(parsed_url.path)[1]
        if not file_ext:
            file_ext = '.jpg'  # Default to jpg
            
        # Clean character name for filename
        clean_name = clean_filename(character_name)
        image_filename = f"{year}_{clean_name}_affisch{file_ext}"
        image_path = images_dir / image_filename
        
        # Download the image
        print(f"🎭 Processing: {character_name} ({year})")
        success = download_image(img_src, image_path)
        
        # Store the data
        data.append({
            'Character': character_name,
            'Year': year,
            'Image_URL': img_src,
            'Local_Image_Path': str(image_path) if success else 'Download Failed',
            'Image_Filename': image_filename
        })
        
        # Small delay to be respectful to the server
        time.sleep(0.3)
    
    # Also try an alternative approach - look for specific patterns in the HTML
    # Sometimes the structure might be different
    
    # Find all h4 elements and look for associated images
    h4_elements = soup.find_all('h4')
    print(f"Found {len(h4_elements)} h4 elements, checking for missed entries...")
    
    for h4 in h4_elements:
        character_name = h4.get_text().strip()
        
        # Skip if this character is already in our data
        if any(item['Character'] == character_name for item in data):
            continue
            
        # Skip section headers
        if character_name in ['Bob', 'Vera', 'Gamla Chalmersspexet'] or len(character_name) < 3:
            continue
            
        # Look for year
        year_elem = h4.find_next('p')
        year = "Unknown"
        if year_elem:
            year_text = year_elem.get_text().strip()
            year_match = re.search(r'(19|20)\d{2}', year_text)
            if year_match:
                year = year_match.group()
        
        # Look for associated image - check parent containers
        container = h4.find_parent(['div'])
        img_tag = None
        
        # Look in the same container or nearby containers
        current = container
        for _ in range(5):  # Check up to 5 parent levels
            if current:
                img_tag = current.find('img')
                if img_tag and 'Banner' not in img_tag.get('src', ''):
                    break
                current = current.parent
        
        if not img_tag:
            print(f"⚠️  No image found for: {character_name} ({year})")
            continue
            
        img_src = img_tag.get('src', '')
        if not img_src or 'Banner' in img_src:
            continue
            
        # Make absolute URL if needed
        if img_src.startswith('//'):
            img_src = 'https:' + img_src
        elif img_src.startswith('/'):
            img_src = 'https://chalmersspexet.se' + img_src
            
        # Get file extension
        parsed_url = urllib.parse.urlparse(img_src)
        file_ext = os.path.splitext(parsed_url.path)[1]
        if not file_ext:
            file_ext = '.jpg'
            
        # Create filename
        clean_name = clean_filename(character_name)
        image_filename = f"{year}_{clean_name}_affisch{file_ext}"
        image_path = images_dir / image_filename
        
        print(f"🎭 Processing (alt method): {character_name} ({year})")
        success = download_image(img_src, image_path)
        
        data.append({
            'Character': character_name,
            'Year': year,
            'Image_URL': img_src,
            'Local_Image_Path': str(image_path) if success else 'Download Failed',
            'Image_Filename': image_filename
        })
        
        time.sleep(0.3)
    
    # Remove duplicates based on character name
    seen_characters = set()
    unique_data = []
    for item in data:
        if item['Character'] not in seen_characters:
            seen_characters.add(item['Character'])
            unique_data.append(item)
        else:
            print(f"🔄 Duplicate removed: {item['Character']}")
    
    # Sort by year (descending, but handle non-numeric years)
    def sort_key(item):
        year = item['Year']
        if year.isdigit():
            return int(year)
        elif 'Unknown' in year:
            return 0
        else:
            # Try to extract year from string
            match = re.search(r'(19|20)\d{2}', year)
            return int(match.group()) if match else 0
    
    unique_data.sort(key=sort_key, reverse=True)
    
    # Create DataFrame and save to Excel
    df = pd.DataFrame(unique_data)
    
    if df.empty:
        print("❌ No data extracted! Check the webpage structure.")
        return None
    
    excel_filename = 'chalmersspexet_history.xlsx'
    df.to_excel(excel_filename, index=False, engine='openpyxl')
    
    print(f"\n🎉 Scraping completed!")
    print(f"📊 Total entries: {len(unique_data)}")
    print(f"📁 Excel file saved: {excel_filename}")
    print(f"🖼️  Images saved in: {images_dir}")
    
    # Display some statistics
    successful_downloads = len([item for item in unique_data if 'Download Failed' not in item['Local_Image_Path']])
    print(f"🖼️  Successful image downloads: {successful_downloads}/{len(unique_data)}")
    
    return df

def main():
    """Main function"""
    url = "https://chalmersspexet.se/chalmersspexets-historia/"
    
    print("🎭 Chalmersspexet History Scraper")
    print("=" * 50)
    print(f"📡 Scraping: {url}")
    print()
    
    try:
        df = scrape_chalmersspexet_history(url)
        
        if df is not None and not df.empty:
            print("\n📋 Preview of extracted data:")
            print(df[['Character', 'Year', 'Image_Filename']].head(15).to_string(index=False))
            
            print(f"\n📊 Year distribution:")
            year_counts = df['Year'].value_counts().head(10)
            for year, count in year_counts.items():
                print(f"  {year}: {count} character{'s' if count != 1 else ''}")
        
    except Exception as e:
        print(f"❌ Error during scraping: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Check for required packages
    try:
        import requests
        import pandas as pd
        from bs4 import BeautifulSoup
        import openpyxl
    except ImportError as e:
        print("❌ Missing required packages. Please install them:")
        print("pip install requests pandas beautifulsoup4 openpyxl")
        print(f"Missing: {e}")
        exit(1)
    
    main()