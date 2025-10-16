from haversine import haversine

def distance_km(a_lat: float, a_lng: float, b_lat: float, b_lng: float) -> float:
    return haversine((a_lat, a_lng), (b_lat, b_lng))
