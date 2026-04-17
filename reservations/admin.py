from django.contrib import admin
from .models import Flight, Booking


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = (
        'flight_number', 'airline', 'origin', 'destination',
        'departure_time', 'arrival_time', 'seats_available', 'price', 'status'
    )
    list_filter = ('status', 'airline', 'origin', 'destination')
    search_fields = ('flight_number', 'origin', 'destination', 'airline')
    ordering = ('departure_time',)
    list_editable = ('status', 'seats_available')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'booking_reference', 'user', 'flight', 'seat_class',
        'num_passengers', 'total_price', 'status', 'booking_date'
    )
    list_filter = ('status', 'seat_class')
    search_fields = ('booking_reference', 'user__username', 'user__email', 'flight__flight_number')
    ordering = ('-booking_date',)
    readonly_fields = ('booking_reference', 'booking_date')
