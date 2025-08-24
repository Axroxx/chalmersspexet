#!/usr/bin/env python3
"""
Script to fill gaps in Skivid column by propagating image paths to all rows 
with the same "Spex" value.
"""

import os
import pandas as pd
import sys

def main():
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Look for Excel files in order of preference
    possible_files = [
        'Spexlåtsregister_final.xlsx',
        'Spexlåtsregister_updated.xlsx', 
        'Spexlåtsregister.xlsx'
    ]
    
    excel_path = None
    for filename in possible_files:
        test_path = os.path.join(script_dir, filename)
        if os.path.exists(test_path):
            excel_path = test_path
            break
    
    if not excel_path:
        print("Error: Could not find any Excel file to process.")
        print(f"Looked for: {possible_files}")
        return 1
    
    print(f"Processing: {os.path.basename(excel_path)}")
    
    try:
        # Read Excel file
        df = pd.read_excel(excel_path, sheet_name='Sheet1')
        
        # Check required columns exist
        if 'Spex' not in df.columns or 'Skivid' not in df.columns:
            print(f"Error: Required columns 'Spex' and 'Skivid' not found.")
            print(f"Available columns: {list(df.columns)}")
            return 1
        
        print(f"Total rows: {len(df)}")
        
        # Find rows that have image paths
        df['Skivid_str'] = df['Skivid'].astype(str)
        has_image_path = (
            df['Skivid_str'].str.contains('skivor', na=False) & 
            (df['Skivid_str'].str.contains('.jpg', na=False) | 
             df['Skivid_str'].str.contains('.jpeg', na=False))
        )
        
        rows_with_paths = df[has_image_path]
        print(f"Rows with image paths: {len(rows_with_paths)}")
        
        if len(rows_with_paths) == 0:
            print("No rows found with image paths. Nothing to propagate.")
            return 1
        
        # Create mapping of Spex -> image path
        spex_to_path = {}
        
        for _, row in rows_with_paths.iterrows():
            spex = str(row['Spex']).strip()
            path = str(row['Skivid']).strip()
            
            if spex and spex != 'nan' and spex != 'None':
                if spex in spex_to_path:
                    # If different paths for same Spex, warn but keep first
                    if spex_to_path[spex] != path:
                        print(f"Warning: Multiple paths for '{spex}', keeping first one")
                else:
                    spex_to_path[spex] = path
        
        print(f"\\nFound image paths for {len(spex_to_path)} unique Spex values:")
        for spex, path in spex_to_path.items():
            print(f"  '{spex}' -> {path}")
        
        # Count gaps before filling
        gaps_before = 0
        for spex in spex_to_path.keys():
            spex_rows = df[df['Spex'].astype(str).str.strip() == spex]
            empty_skivid = spex_rows['Skivid'].isna() | (spex_rows['Skivid_str'] == 'nan') | (spex_rows['Skivid_str'] == 'None') | (spex_rows['Skivid_str'] == '')
            gaps_before += empty_skivid.sum()
        
        print(f"\\nGaps to fill: {gaps_before}")
        
        # Fill the gaps
        total_filled = 0
        
        for spex, image_path in spex_to_path.items():
            # Find all rows with this Spex
            spex_mask = df['Spex'].astype(str).str.strip() == spex
            spex_rows = df[spex_mask]
            
            # Find rows that need filling (empty or NaN Skivid)
            needs_filling = (
                df.loc[spex_mask, 'Skivid'].isna() | 
                (df.loc[spex_mask, 'Skivid_str'] == 'nan') |
                (df.loc[spex_mask, 'Skivid_str'] == 'None') |
                (df.loc[spex_mask, 'Skivid_str'] == '') |
                ~(df.loc[spex_mask, 'Skivid_str'].str.contains('skivor', na=False))
            )
            
            rows_to_fill = needs_filling.sum()
            
            if rows_to_fill > 0:
                # Fill all rows with this Spex with the image path
                df.loc[spex_mask, 'Skivid'] = image_path
                total_filled += len(spex_rows)  # Count all rows, not just the gaps
                print(f"  '{spex}': Updated {len(spex_rows)} rows (filled {rows_to_fill} gaps)")
            else:
                print(f"  '{spex}': No gaps to fill ({len(spex_rows)} rows already have paths)")
        
        # Clean up the temporary column
        df = df.drop('Skivid_str', axis=1)
        
        print(f"\\n=== Summary ===")
        print(f"Total rows updated: {total_filled}")
        print(f"Gaps filled: {gaps_before}")
        
        # Save the result
        try:
            output_path = os.path.join(script_dir, 'Spexlåtsregister_gaps_filled.xlsx')
            df.to_excel(output_path, sheet_name='Sheet1', index=False)
            print(f"\\nResult saved as: Spexlåtsregister_gaps_filled.xlsx")
            
            # Final verification
            final_check = (
                df['Skivid'].astype(str).str.contains('skivor', na=False) & 
                (df['Skivid'].astype(str).str.contains('.jpg', na=False) | 
                 df['Skivid'].astype(str).str.contains('.jpeg', na=False))
            )
            
            print(f"Final verification: {final_check.sum()} rows now have image paths")
            
        except Exception as e:
            print(f"Error saving file: {e}")
            return 1
        
        print("Done!")
        return 0
        
    except Exception as e:
        print(f"Error processing Excel file: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())