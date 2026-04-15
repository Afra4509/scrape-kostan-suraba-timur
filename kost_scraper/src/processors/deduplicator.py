import pandas as pd
from thefuzz import fuzz
from src.utils.logger import logger

def deduplicate_and_merge(maps_data, mamikos_data):
    """
    Merges Maps data and Mamikos data using fuzzy matching on name and address.
    """
    if not maps_data and not mamikos_data:
        return []
        
    # Start with all Maps data
    merged_list = list(maps_data)
    
    for mami in mamikos_data:
        mami_name = str(mami.get("Nama Kost", "")).lower()
        matched = False
        
        for merged in merged_list:
            merged_name = str(merged.get("Nama Kost", "")).lower()
            
            # Fuzzy match
            score = fuzz.token_sort_ratio(mami_name, merged_name)
            
            if score > 80: # If name is very similar
                # Merge data: Mamikos has priority for prices and room type, Maps for coords and phone
                if not merged.get("Harga", mami.get("Harga")):
                    merged["Harga"] = mami.get("Harga")
                if not merged.get("Nomor Telepon", mami.get("Nomor Telepon")):
                    merged["Nomor Telepon"] = mami.get("Nomor Telepon")
                
                # Append link as sumber tambahan
                merged["Link Website"] = mami.get("Link Listing", merged.get("Link Website", ""))
                merged["Sumber"] = merged.get("Sumber", "") + ", Mamikos"
                matched = True
                break
                
        if not matched:
            # Add as new entry if no match
            new_entry = {
                "Nama Kost": mami.get("Nama Kost", ""),
                "Nomor Telepon": mami.get("Nomor Telepon", ""),
                "Alamat": mami.get("Area Lokasi", ""),
                "Harga": mami.get("Harga", ""),
                "Latitude": None,
                "Longitude": None,
                "Link Maps": "",
                "Link Website": mami.get("Link Listing", ""),
                "Sumber": "Mamikos"
            }
            merged_list.append(new_entry)
            
    # Simple explicit exact drop duplicate based on name just in case mapping duplicated itself
    df = pd.DataFrame(merged_list)
    if not df.empty:
        initial_len = len(df)
        df.drop_duplicates(subset=["Nama Kost"], inplace=True)
        final_list = df.to_dict('records')
        logger.info(f"Deduplicator dropped {initial_len - len(final_list)} exact duplicate names.")
        return final_list
    return merged_list
