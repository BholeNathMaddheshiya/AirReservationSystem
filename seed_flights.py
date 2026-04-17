"""
Seed script: Populates the database with Indian city flights starting from TODAY
for the next 15 days.
Run with: python seed_flights.py
"""

import os
import django
import random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'airline_reservation.settings')
django.setup()

from django.utils import timezone
from reservations.models import Flight

INDIAN_CITIES = [
    "Delhi", "Mumbai", "Goa", "Bangalore", "Chennai",
    "Kolkata", "Hyderabad", "Jaipur", "Ahmedabad", "Pune",
    "Kochi", "Lucknow", "Srinagar", "Varanasi", "Amritsar",
    "Udaipur", "Bhopal", "Nagpur", "Indore", "Coimbatore",
]

INTERNATIONAL_CITIES = [
    "Dubai", "Singapore", "London", "Bangkok", "Kuala Lumpur",
    "Doha", "Abu Dhabi", "Muscat", "Colombo", "Kathmandu",
]

ALL_CITIES = INDIAN_CITIES + INTERNATIONAL_CITIES

AIRLINES = [
    "IndiGo", "Air India", "SpiceJet", "Vistara", "GoAir", "AirAsia India",
]

INDIAN_SET = set(INDIAN_CITIES)


def get_price(origin, destination):
    """Realistic price: domestic cheap, international premium."""
    if origin in INDIAN_SET and destination in INDIAN_SET:
        return random.choice(range(2500, 8500, 100))   # INR domestic
    else:
        return random.choice(range(15000, 55000, 500)) # INR international


def seed():
    today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    created = 0
    flight_counter = 1

    for day_offset in range(15):  # Today + next 14 days = 15 days total
        flight_date = today + timedelta(days=day_offset)

        for i, origin in enumerate(ALL_CITIES):
            for j, destination in enumerate(ALL_CITIES):
                if origin == destination:
                    continue

                # Generate select routes (roughly every 3rd combination)
                if (i + j + day_offset) % 3 != 0:
                    continue

                airline = AIRLINES[(i + j) % len(AIRLINES)]
                flight_number = f"{airline[:2].upper()}{2000 + flight_counter}"
                flight_counter += 1

                # Random departure hour between 5am and 10pm
                hour = random.randint(5, 22)
                minute = random.choice([0, 15, 30, 45])
                departure = flight_date + timedelta(hours=hour, minutes=minute)

                # Calculate real-world flight duration
                from reservations.city_coords import flight_duration_minutes
                duration_mins = flight_duration_minutes(origin, destination)
                arrival = departure + timedelta(minutes=duration_mins)

                seats = random.choice([120, 150, 180, 200, 220])
                price = get_price(origin, destination)

                if Flight.objects.filter(flight_number=flight_number).exists():
                    continue

                Flight.objects.create(
                    flight_number=flight_number,
                    airline=airline,
                    origin=origin,
                    destination=destination,
                    departure_time=departure,
                    arrival_time=arrival,
                    seats_available=seats,
                    total_seats=seats,
                    price=price,
                    status='scheduled',
                )
                created += 1

    print(f"Done! Created {created} flights covering {15} days from today.")
    print(f"Date range: {today.date()} to {(today + timedelta(days=14)).date()}")
    print(f"Indian cities: {len(INDIAN_CITIES)}, International cities: {len(INTERNATIONAL_CITIES)}")


if __name__ == '__main__':
    print("Seeding flights from today for the next 15 days...")
    seed()
