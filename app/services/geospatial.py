"""Geospatial utility functions."""

import math


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.

    Returns distance in kilometers.
    """
    # Earth radius in kilometers
    R = 6371.0

    # Convert latitude and longitude from degrees to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return distance


def is_point_in_rectangle(
    point_lat: float,
    point_lon: float,
    center_lat: float,
    center_lon: float,
    width_km: float,
    height_km: float,
) -> bool:
    """
    Check if a point is within a rectangular area.

    Args:
        point_lat: Latitude of the point to check
        point_lon: Longitude of the point to check
        center_lat: Latitude of rectangle center
        center_lon: Longitude of rectangle center
        width_km: Width of rectangle in kilometers
        height_km: Height of rectangle in kilometers

    Returns:
        True if point is within rectangle, False otherwise
    """
    # Approximate conversion: 1 degree latitude ≈ 111 km
    # 1 degree longitude ≈ 111 km * cos(latitude)
    lat_km = 111.0
    lon_km = 111.0 * math.cos(math.radians(center_lat))

    # Calculate half-widths in degrees
    half_width_deg = (width_km / 2) / lon_km
    half_height_deg = (height_km / 2) / lat_km

    # Check if point is within bounds
    lat_in_bounds = abs(point_lat - center_lat) <= half_height_deg
    lon_in_bounds = abs(point_lon - center_lon) <= half_width_deg

    return lat_in_bounds and lon_in_bounds
