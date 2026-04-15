import pandas as pd
import folium
import os
from src.processors.distance_calculator import calculate_distances_for_row
from src.utils.logger import logger
from src.utils.config_loader import config

class DataProcessor:
    def __init__(self, data):
        self.df = pd.DataFrame(data)
        
    def process_and_clean(self):
        if self.df.empty:
            return
            
        logger.info("Cleaning data and calculating distances...")
        
        # Calculate distances
        distances = self.df.apply(lambda row: calculate_distances_for_row(row.get('Latitude'), row.get('Longitude')), axis=1)
        self.df['Jarak dari ITS (km)'] = [d[0] for d in distances]
        self.df['Jarak dari UNAIR (km)'] = [d[1] for d in distances]
        
        # Normalize fields
        self.df.fillna("", inplace=True)
            
    def generate_map(self, filename="kost_map.html"):
        if self.df.empty:
            return
            
        logger.info("Generating map visualization...")
        
        # Center map at ITS
        its_lat = config['coordinates']['ITS']['lat']
        its_lng = config['coordinates']['ITS']['lng']
        m = folium.Map(location=[its_lat, its_lng], zoom_start=13)
        
        # Add Campus Markers
        folium.Marker(
            [its_lat, its_lng], popup="Kampus ITS", icon=folium.Icon(color="red", icon="university", prefix='fa')
        ).add_to(m)
        
        unair_lat = config['coordinates']['UNAIR']['lat']
        unair_lng = config['coordinates']['UNAIR']['lng']
        folium.Marker(
            [unair_lat, unair_lng], popup="Kampus UNAIR", icon=folium.Icon(color="red", icon="university", prefix='fa')
        ).add_to(m)
        
        # Add Kost Markers
        for _, row in self.df.iterrows():
            if row.get('Latitude') and row.get('Longitude'):
                try:
                    lat = float(row['Latitude'])
                    lng = float(row['Longitude'])
                    
                    price = row.get("Harga", "")
                    name = row.get("Nama Kost", "Unknown")
                    phone = row.get("Nomor Telepon", "")
                    
                    popup_html = f"<b>{name}</b><br>Phone: {phone}<br>Harga: {price}"
                    
                    color = "blue"
                    if "Mamikos" in str(row.get("Sumber", "")):
                        color = "green"
                        
                    folium.Marker(
                        [lat, lng], 
                        popup=folium.Popup(popup_html, max_width=300), 
                        icon=folium.Icon(color=color, icon="home", prefix='fa')
                    ).add_to(m)
                except ValueError:
                    pass
                    
        os.makedirs(config['output']['dir'], exist_ok=True)
        m.save(os.path.join(config['output']['dir'], filename))
        logger.info(f"Map saved to {os.path.join(config['output']['dir'], filename)}")
            
    def export(self, filename):
        if self.df.empty:
            logger.warning("No data to export.")
            return
            
        col_order = [
            "Nama Kost", "Nomor Telepon", "Alamat", "Harga",
            "Latitude", "Longitude", "Jarak dari ITS (km)", "Jarak dari UNAIR (km)",
            "Link Maps", "Link Website", "Sumber"
        ]
        
        # Ensure columns exist
        for col in col_order:
            if col not in self.df.columns:
                self.df[col] = None
                
        self.df = self.df[col_order]
        
        output_dir = config['output']['dir']
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
            
        try:
            if filename.endswith('.csv'):
                self.df.to_csv(filepath, index=False, encoding='utf-8')
            else:
                self.df.to_excel(filepath, index=False)
            logger.info(f"Data successfully exported to {filepath}")
        except PermissionError:
            backup_name = "backup_" + filename
            backup_path = os.path.join(output_dir, backup_name)
            logger.error(f"Permission denied to write {filepath}. Menulis ke {backup_path} sebagai gantinya.")
            if filename.endswith('.csv'):
                self.df.to_csv(backup_path, index=False, encoding='utf-8')
            else:
                self.df.to_excel(backup_path, index=False)
        except Exception as e:
            logger.error(f"Gagal mengekspor data: {e}")
