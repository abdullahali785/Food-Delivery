"""Distances and travel times between two points on the map."""
import math

EARTH_RADIUS_KM = 6371.0

# average city speeds, km/h
SPEED_KMH = {"bike": 14.0, "scooter": 24.0, "car": 22.0}


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance in kilometres."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


# rush hours slow cars and scooters down; bikes mostly keep their pace
RUSH_HOURS = {7, 8, 9, 16, 17, 18}
RUSH_SLOWDOWN = {"bike": 1.05, "scooter": 1.3, "car": 1.6}


def eta_minutes(distance_km: float, vehicle: str, hour: int) -> int:
    """Minutes to travel distance_km by vehicle at the given hour of the day (0-23), at least 1."""
    speed = SPEED_KMH.get(vehicle, SPEED_KMH["bike"])
    if hour in RUSH_HOURS:
        speed /= RUSH_SLOWDOWN.get(vehicle, 1.0)
    return max(1, round(distance_km / speed * 60))
