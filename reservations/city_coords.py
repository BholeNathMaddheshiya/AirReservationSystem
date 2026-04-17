"""
City coordinates and flight distance/duration utilities.
All coordinates are (latitude, longitude) in decimal degrees.
Average commercial aircraft cruise speed: 850 km/h
Ground buffer (taxi, takeoff, approach, landing): 30 minutes
"""
import math

# Real-world city coordinates (latitude, longitude)
CITY_COORDS = {
    # ── India – Tier 1 Metros ──────────────────────────────────────
    "Delhi":               (28.6139,  77.2090),
    "Mumbai":              (19.0760,  72.8777),
    "Bangalore":           (12.9716,  77.5946),
    "Chennai":             (13.0827,  80.2707),
    "Kolkata":             (22.5726,  88.3639),
    "Hyderabad":           (17.3850,  78.4867),
    "Ahmedabad":           (23.0225,  72.5714),
    "Pune":                (18.5204,  73.8567),

    # ── India – Tier 2 (seed data) ────────────────────────────────
    "Goa":                 (15.2993,  74.1240),
    "Jaipur":              (26.9124,  75.7873),
    "Kochi":               (9.9312,   76.2673),
    "Lucknow":             (26.8467,  80.9462),
    "Srinagar":            (34.0836,  74.7973),
    "Varanasi":            (25.3176,  82.9739),
    "Amritsar":            (31.6340,  74.8723),
    "Udaipur":             (24.5854,  73.7125),
    "Bhopal":              (23.2599,  77.4126),
    "Nagpur":              (21.1458,  79.0882),
    "Indore":              (22.7196,  75.8577),
    "Coimbatore":          (11.0168,  76.9558),

    # ── India – Tier 2/3 (extended) ───────────────────────────────
    "Gorakhpur":           (26.7606,  83.3732),
    "Patna":               (25.5941,  85.1376),
    "Ranchi":              (23.3441,  85.3096),
    "Raipur":              (21.2514,  81.6296),
    "Chandigarh":          (30.7333,  76.7794),
    "Dehradun":            (30.3165,  78.0322),
    "Jammu":               (32.7266,  74.8570),
    "Leh":                 (34.1526,  77.5771),
    "Jodhpur":             (26.2389,  73.0243),
    "Agra":                (27.1767,  78.0081),
    "Aurangabad":          (19.8762,  75.3433),
    "Guwahati":            (26.1445,  91.7362),
    "Bhubaneswar":         (20.2961,  85.8245),
    "Visakhapatnam":       (17.6868,  83.2185),
    "Thiruvananthapuram":  (8.5241,   76.9366),
    "Mangalore":           (12.9141,  74.8560),
    "Hubli":               (15.3647,  75.1240),
    "Belgaum":             (15.8497,  74.4977),
    "Madurai":             (9.9252,   78.1198),
    "Tiruchirappalli":     (10.7905,  78.7047),
    "Vijayawada":          (16.5062,  80.6480),
    "Rajahmundry":         (17.0005,  81.8040),
    "Mysore":              (12.2958,  76.6394),
    "Shimla":              (31.1048,  77.1734),
    "Kullu":               (31.9578,  77.1095),
    "Imphal":              (24.8170,  93.9368),
    "Dibrugarh":           (27.4728,  94.9120),
    "Dimapur":             (25.9069,  93.7264),
    "Kannur":              (11.8745,  75.3704),
    "Kozhikode":           (11.2588,  75.7804),
    "Port Blair":          (11.6234,  92.7265),
    "Rajkot":              (22.3039,  70.8022),
    "Surat":               (21.1702,  72.8311),
    "Vadodara":            (22.3072,  73.1812),

    # ── Middle East ───────────────────────────────────────────────
    "Dubai":               (25.2048,  55.2708),
    "Abu Dhabi":           (24.4539,  54.3773),
    "Doha":                (25.2854,  51.5310),
    "Muscat":              (23.5880,  58.3829),
    "Riyadh":              (24.7136,  46.6753),
    "Kuwait City":         (29.3759,  47.9774),

    # ── South Asia / SE Asia ──────────────────────────────────────
    "Kathmandu":           (27.7172,  85.3240),
    "Colombo":             (6.9271,   79.8612),
    "Dhaka":               (23.8103,  90.4125),
    "Islamabad":           (33.6844,  73.0479),
    "Karachi":             (24.8607,  67.0011),
    "Bangkok":             (13.7563, 100.5018),
    "Singapore":           (1.3521,  103.8198),
    "Kuala Lumpur":        (3.1390,  101.6869),
    "Jakarta":             (-6.2088, 106.8456),
    "Manila":              (14.5995, 120.9842),
    "Male":                (4.1755,   73.5093),
    "Colombo":             (6.9271,   79.8612),

    # ── East Asia ─────────────────────────────────────────────────
    "Hong Kong":           (22.3193, 114.1694),
    "Beijing":             (39.9042, 116.4074),
    "Shanghai":            (31.2304, 121.4737),
    "Tokyo":               (35.6762, 139.6503),
    "Seoul":               (37.5665, 126.9780),
    "Taipei":              (25.0330, 121.5654),
    "Bali":                (-8.3405, 115.0920),

    # ── Central Asia / Iran ───────────────────────────────────────
    "Tehran":              (35.6892,  51.3890),

    # ── Europe ────────────────────────────────────────────────────
    "London":              (51.5074,  -0.1278),
    "Paris":               (48.8566,   2.3522),
    "Frankfurt":           (50.1109,   8.6821),
    "Amsterdam":           (52.3676,   4.9041),
    "Madrid":              (40.4168,  -3.7038),
    "Barcelona":           (41.3851,   2.1734),
    "Rome":                (41.9028,  12.4964),
    "Milan":               (45.4642,   9.1900),
    "Vienna":              (48.2082,  16.3738),
    "Zurich":              (47.3769,   8.5417),
    "Istanbul":            (41.0082,  28.9784),
    "Moscow":              (55.7558,  37.6176),
    "Berlin":              (52.5200,  13.4050),

    # ── Americas ──────────────────────────────────────────────────
    "New York":            (40.7128, -74.0060),
    "Los Angeles":         (34.0522, -118.2437),
    "Chicago":             (41.8781, -87.6298),
    "Houston":             (29.7604, -95.3698),
    "Miami":               (25.7617, -80.1918),
    "San Francisco":       (37.7749, -122.4194),
    "Toronto":             (43.6532, -79.3832),
    "Vancouver":           (49.2827, -123.1207),

    # ── Africa & Oceania ──────────────────────────────────────────
    "Johannesburg":        (-26.2041,  28.0473),
    "Cape Town":           (-33.9249,  18.4241),
    "Nairobi":             (-1.2921,   36.8219),
    "Sydney":              (-33.8688, 151.2093),
    "Melbourne":           (-37.8136, 144.9631),
}

CRUISE_SPEED_KMH = 850   # average commercial jet cruise speed
GROUND_BUFFER_MIN = 30   # taxi + takeoff + approach + landing buffer


def haversine_km(city1: str, city2: str) -> float:
    """Return great-circle distance in km between two named cities.
    Returns -1 if either city is unknown."""
    c1 = CITY_COORDS.get(city1)
    c2 = CITY_COORDS.get(city2)
    if not c1 or not c2:
        return -1.0

    lat1, lon1 = map(math.radians, c1)
    lat2, lon2 = map(math.radians, c2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return 6371 * c   # Earth radius ≈ 6371 km


def flight_duration_minutes(city1: str, city2: str) -> int:
    """Return estimated flight duration in minutes for a city pair.
    Returns 90 as a safe default if cities are unknown."""
    dist = haversine_km(city1, city2)
    if dist < 0:
        return 90   # unknown route fallback
    flight_time_min = (dist / CRUISE_SPEED_KMH) * 60
    return max(45, int(flight_time_min + GROUND_BUFFER_MIN))
