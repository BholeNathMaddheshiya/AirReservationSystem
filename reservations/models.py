from django.db import models
from django.conf import settings


class Flight(models.Model):
    """Represents an available flight."""

    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    flight_number = models.CharField(max_length=20, unique=True)
    airline = models.CharField(max_length=100, default='AirLine Co.')
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    seats_available = models.PositiveIntegerField(default=150)
    total_seats = models.PositiveIntegerField(default=150)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reservations_flight'
        ordering = ['departure_time']

    def __str__(self):
        return f"{self.flight_number}: {self.origin} → {self.destination}"

    @property
    def seats_booked(self):
        return self.total_seats - self.seats_available

    @property
    def is_available(self):
        return self.seats_available > 0 and self.status == 'scheduled'

    @property
    def is_international(self):
        INDIAN_CITIES = {
            # Tier 1 metros
            "Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata",
            "Hyderabad", "Ahmedabad", "Pune",
            # Tier 2 cities from seed data
            "Goa", "Jaipur", "Kochi", "Lucknow", "Srinagar",
            "Varanasi", "Amritsar", "Udaipur", "Bhopal", "Nagpur",
            "Indore", "Coimbatore",
            # Additional Tier 2/3 cities commonly searched
            "Gorakhpur", "Patna", "Ranchi", "Raipur", "Chandigarh",
            "Dehradun", "Jammu", "Leh", "Jodhpur", "Agra",
            "Aurangabad", "Guwahati", "Bhubaneswar", "Visakhapatnam",
            "Thiruvananthapuram", "Mangalore", "Hubli", "Belgaum",
            "Madurai", "Tiruchirappalli", "Vijayawada", "Rajahmundry",
            "Mysore", "Shimla", "Kullu", "Imphal", "Dibrugarh", "Dimapur",
        }
        return self.origin not in INDIAN_CITIES or self.destination not in INDIAN_CITIES

    @property
    def distance_km(self):
        """Great-circle distance between origin and destination in km."""
        from .city_coords import haversine_km
        dist = haversine_km(self.origin, self.destination)
        return round(dist) if dist >= 0 else None

    @property
    def duration_minutes(self):
        """Estimated flight duration in minutes based on real distance."""
        from .city_coords import flight_duration_minutes
        return flight_duration_minutes(self.origin, self.destination)

    @property
    def duration_display(self):
        """Human-readable duration: e.g. '2h 15m'"""
        mins = self.duration_minutes
        return f"{mins // 60}h {mins % 60:02d}m"

    @property
    def average_rating(self):
        from django.db.models import Avg
        reviews = self.reviews.all()
        if not reviews:
            return 0
        avg = reviews.aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0

    @property
    def review_count(self):
        return self.reviews.count()

class Booking(models.Model):
    """Represents a flight booking made by a user."""

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ]

    SEAT_CLASS_CHOICES = [
        ('economy', 'Economy'),
        ('business', 'Business'),
        ('first', 'First Class'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    booking_reference = models.CharField(max_length=10, unique=True)
    booking_date = models.DateTimeField(auto_now_add=True)
    seat_class = models.CharField(max_length=20, choices=SEAT_CLASS_CHOICES, default='economy')
    num_passengers = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    special_requests = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'reservations_booking'
        ordering = ['-booking_date']

    def __str__(self):
        return f"Booking {self.booking_reference} - {self.user.username} → {self.flight.flight_number}"

    @property
    def is_cancellable(self):
        from django.utils import timezone
        return self.status == 'confirmed' and self.flight.departure_time > timezone.now()

    def save(self, *args, **kwargs):
        if not self.booking_reference:
            import random
            import string
            self.booking_reference = ''.join(
                random.choices(string.ascii_uppercase + string.digits, k=8)
            )
        super().save(*args, **kwargs)


class Passenger(models.Model):
    """Stores individual passenger data linked to a specific booking."""
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='passengers'
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    passport_number = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'reservations_passenger'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Review(models.Model):
    """User review and rating for a flight."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    from django.core.validators import MinValueValidator, MaxValueValidator
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reservations_review'
        ordering = ['-created_at']
        unique_together = ('user', 'flight')

    def __str__(self):
        return f"Review by {self.user.username} for {self.flight.flight_number} ({self.rating} stars)"

