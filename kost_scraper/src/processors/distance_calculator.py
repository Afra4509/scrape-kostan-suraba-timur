import math
from src.utils.config_loader import config

def haversine_distance(coord1, coord2):
    """Calculates distance in km between two coordinates using Haversine formula."""
    if not coord1 or not coord2:
        return None
        
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return None

    R = 6371.0 # Radius of the Earth in km
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distance = R * c
    
    return round(distance, 2)

def calculate_distances_for_row(lat, lng):
    if lat is None or lng is None:
        return None, None
        
    its_coord = (config['coordinates']['ITS']['lat'], config['coordinates']['ITS']['lng'])
    unair_coord = (config['coordinates']['UNAIR']['lat'], config['coordinates']['UNAIR']['lng'])
    
    dist_its = haversine_distance((lat, lng), its_coord)
    dist_unair = haversine_distance((lat, lng), unair_coord)
    
    return dist_its, dist_unair
