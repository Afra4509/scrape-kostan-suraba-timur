from geopy.distance import geodesic
import math

ITS_COORD = (-7.2845291, 112.771298)
UNAIR_COORD = (-7.265492, 112.766752) # Example approx coord for UNAIR Campus C

def calculate_distance(coord1, coord2):
    """Calculates distance in km between two coordinates."""
    if not coord1 or not coord2:
        return None
    try:
        return round(geodesic(coord1, coord2).km, 2)
    except Exception:
        return None

def extract_coords_from_url(url):
    """Extracts latitude and longitude from Google Maps URL if available."""
    try:
        if "@" in url:
            parts = url.split("@")[1].split(",")
            return (float(parts[0]), float(parts[1]))
    except:
        pass
    return None
