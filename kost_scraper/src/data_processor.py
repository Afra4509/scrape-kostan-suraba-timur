import pandas as pd
from src.utils.geocoding import calculate_distance, ITS_COORD, UNAIR_COORD
from src.utils.logger import logger

class DataProcessor:
    def __init__(self, data):
        self.df = pd.DataFrame(data)
        
    def deduplicate(self):
        if not self.df.empty:
            initial_len = len(self.df)
            self.df.drop_duplicates(subset=["Nama Kost"], inplace=True)
            logger.info(f"Deduplicated data: {initial_len} -> {len(self.df)}")
            
    def calculate_distances(self):
        if self.df.empty:
            return
            
        def get_dist(row, target):
            try:
                if pd.notna(row.get('Latitude')) and pd.notna(row.get('Longitude')):
                    return calculate_distance((row['Latitude'], row['Longitude']), target)
            except:
                pass
            return None
            
        self.df['Jarak dari ITS (km)'] = self.df.apply(lambda r: get_dist(r, ITS_COORD), axis=1)
        self.df['Jarak dari UNAIR (km)'] = self.df.apply(lambda r: get_dist(r, UNAIR_COORD), axis=1)
        
    def filter_data(self, max_radius=None, phone_only=False):
        if self.df.empty:
            return
            
        if max_radius:
            cond_its = self.df['Jarak dari ITS (km)'] <= max_radius
            cond_unair = self.df['Jarak dari UNAIR (km)'] <= max_radius
            cond_unknown = self.df['Jarak dari ITS (km)'].isna() & self.df['Jarak dari UNAIR (km)'].isna()
            
            self.df = self.df[cond_its | cond_unair | cond_unknown]
            logger.info(f"Filtered by radius <= {max_radius}km. Remaining: {len(self.df)}")
            
        if phone_only:
            self.df = self.df[self.df['Nomor Telepon'].str.strip() != ""]
            logger.info(f"Filtered by Phone requirement. Remaining: {len(self.df)}")
            
    def export(self, filename):
        if self.df.empty:
            logger.warning("No data to export.")
            return
            
        col_order = [
            "Nama Kost", "Nomor Telepon", "Alamat Lengkap", "Harga Sewa",
            "Latitude", "Longitude", "Jarak dari ITS (km)", "Jarak dari UNAIR (km)",
            "Link Maps", "Sumber"
        ]
        
        # Make sure columns exist
        for col in col_order:
            if col not in self.df.columns:
                self.df[col] = None
                
        self.df = self.df[col_order]
            
        if filename.endswith('.csv'):
            self.df.to_csv(filename, index=False, encoding='utf-8')
        else:
            self.df.to_excel(filename, index=False)
        logger.info(f"Data successfully exported to {filename}")
