from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse

from .models import Flight, Booking
from .forms import FlightSearchForm, BookingForm


def flight_list_view(request):
    """Browse and search available flights."""
    form = FlightSearchForm(request.GET or None)

    # Use today's local date (not UTC datetime) so all flights on today are shown
    from django.utils.timezone import localdate
    today = localdate()

    flights = Flight.objects.filter(
        status='scheduled',
        departure_time__date__gte=today,
        seats_available__gt=0
    ).order_by('departure_time')


    if form.is_valid():
        origin = form.cleaned_data.get('origin')
        destination = form.cleaned_data.get('destination')
        date = form.cleaned_data.get('date')

        if origin:
            flights = flights.filter(origin__icontains=origin)
        if destination:
            flights = flights.filter(destination__icontains=destination)
        if date:
            flights = flights.filter(departure_time__date=date)

        # Dynamic mock generation for searched routes if empty
        if not flights.exists() and origin and destination and date:
            import random
            from datetime import datetime, timedelta
            from django.utils.timezone import make_aware

            mock_flights = []
            airlines = ["IndiGo", "Air India", "Vistara", "Emirates", "Qatar Airways"]
            
            # Combine the searched date with random times
            dt = datetime.combine(date, datetime.min.time())
            
            for i in range(3):
                h = random.randint(6, 22)
                m = random.choice([0, 15, 30, 45])
                dep = make_aware(dt + timedelta(hours=h, minutes=m))
                dur = random.uniform(2.0, 6.0)
                arr = dep + timedelta(hours=dur)
                price = random.choice(range(3500, 15500, 500))
                airline = random.choice(airlines)
                
                # Unsaved Flight object!
                mf = Flight(
                    flight_number=f"{airline[:2].upper()}{random.randint(1000, 9999)}",
                    airline=airline,
                    origin=origin.title(),
                    destination=destination.title(),
                    departure_time=dep,
                    arrival_time=arr,
                    price=price,
                    seats_available=180,
                    total_seats=180,
                    status='scheduled'
                )
                mock_flights.append(mf)
            
            mock_flights.sort(key=lambda x: x.departure_time)
            # Override flights QuerySet with this list of mock flights
            flights = mock_flights

    context = {
        'flights': flights,
        'form': form,
        'search_performed': bool(request.GET),
    }
    return render(request, 'reservations/flight_list.html', context)


@login_required
def book_flight_view(request, flight_id):
    """Show booking form for a given flight and process submission."""
    flight = get_object_or_404(Flight, pk=flight_id, status='scheduled', seats_available__gt=0)

    SEAT_MULTIPLIERS = {'economy': 1.0, 'business': 1.8, 'first': 2.8}

    if request.method == 'POST':
        form = BookingForm(request.POST, is_international=flight.is_international)
        if form.is_valid():
            seat_class = form.cleaned_data['seat_class']
            num_passengers = form.cleaned_data['num_passengers']
            special_requests = form.cleaned_data.get('special_requests', '')

            if num_passengers > flight.seats_available:
                messages.error(request, f'Only {flight.seats_available} seats are available.')
                return render(request, 'reservations/book_flight.html', {'flight': flight, 'form': form})

            multiplier = SEAT_MULTIPLIERS.get(seat_class, 1.0)
            total_price = round(float(flight.price) * multiplier * num_passengers, 2)

            booking = Booking.objects.create(
                user=request.user,
                flight=flight,
                seat_class=seat_class,
                num_passengers=num_passengers,
                total_price=total_price,
                special_requests=special_requests,
                status='confirmed',
            )

            # Deduct seats
            flight.seats_available = max(0, flight.seats_available - num_passengers)
            flight.save(update_fields=['seats_available'])

            # Extract dynamic passenger data and validate
            from .models import Passenger
            passenger_data = []
            for i in range(1, num_passengers + 1):
                fname = request.POST.get(f'first_name_{i}', '').strip()
                lname = request.POST.get(f'last_name_{i}', '').strip()
                passport = request.POST.get(f'passport_number_{i}', '').strip() if flight.is_international else ''

                if flight.is_international and not passport:
                    messages.error(request, f'Passport ID is required for all passengers on international flights.')
                    return render(request, 'reservations/book_flight.html', {
                        'flight': flight, 'form': form,
                        'seat_multipliers': SEAT_MULTIPLIERS, 'base_price': float(flight.price),
                    })

                passenger_data.append((fname, lname, passport))

            for i, (fname, lname, passport) in enumerate(passenger_data, 1):
                Passenger.objects.create(
                    booking=booking,
                    first_name=fname,
                    last_name=lname,
                    passport_number=passport
                )
                if i == 1 and flight.is_international and passport and not request.user.passport_number:
                    request.user.passport_number = passport
                    request.user.save(update_fields=['passport_number'])

            messages.success(request, f'Booking confirmed! Reference: {booking.booking_reference}')
            return redirect('reservations:booking_detail', pk=booking.pk)
    else:
        initial_data = {}
        if flight.is_international and request.user.passport_number:
            initial_data['passport_number'] = request.user.passport_number
        form = BookingForm(initial=initial_data, is_international=flight.is_international)

    SEAT_MULTIPLIERS_JS = {'economy': 1.0, 'business': 1.8, 'first': 2.8}
    context = {
        'flight': flight,
        'form': form,
        'seat_multipliers': SEAT_MULTIPLIERS_JS,
        'base_price': float(flight.price),
    }
    return render(request, 'reservations/book_flight.html', context)


@login_required
def booking_detail_view(request, pk):
    """Show the details / confirmation of a specific booking."""
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    
    from .models import Review
    from .forms import ReviewForm
    # Check if user has already reviewed this flight
    try:
        user_review = Review.objects.get(user=request.user, flight=booking.flight)
        review_form = None
    except Review.DoesNotExist:
        user_review = None
        review_form = ReviewForm()
        
    context = {
        'booking': booking,
        'user_review': user_review,
        'review_form': review_form,
    }
    return render(request, 'reservations/booking_detail.html', context)


@login_required
def my_bookings_view(request):
    """List all bookings of the logged-in user."""
    bookings = Booking.objects.filter(user=request.user).select_related('flight').order_by('-booking_date')
    return render(request, 'reservations/my_bookings.html', {'bookings': bookings})


@login_required
def booking_cancel_view(request, pk):
    """Cancel a booking (POST only)."""
    from django.utils import timezone
    booking = get_object_or_404(Booking, pk=pk, user=request.user)

    if booking.flight.departure_time <= timezone.now():
        messages.error(request, 'This flight has already departed and cannot be cancelled.')
        return redirect('reservations:my_bookings')

    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        booking.save(update_fields=['status'])
        # Restore seats
        booking.flight.seats_available += booking.num_passengers
        booking.flight.save(update_fields=['seats_available'])
        messages.success(request, f'Booking {booking.booking_reference} has been cancelled.')
    else:
        messages.warning(request, 'This booking cannot be cancelled.')

    return redirect('reservations:my_bookings')


def available_dates_api(request):
    """JSON API: return list of dates that have available flights for origin/destination."""
    from django.utils.timezone import localdate
    from datetime import timedelta
    origin      = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()
    today       = localdate()

    if origin and destination:
        # Dynamic response: ALWAYS return today + next 14 days if searching specific route
        dates = [str(today + timedelta(days=i)) for i in range(15)]
        return JsonResponse({'dates': dates})

    qs = Flight.objects.filter(
        status='scheduled',
        seats_available__gt=0,
        departure_time__date__gte=today,
    )
    if origin:
        qs = qs.filter(origin__icontains=origin)
    if destination:
        qs = qs.filter(destination__icontains=destination)

    # Return unique departure dates as YYYY-MM-DD strings
    dates = (
        qs.values_list('departure_time__date', flat=True)
          .distinct()
          .order_by('departure_time__date')
    )
    return JsonResponse({'dates': [str(d) for d in dates]})


@login_required
def create_mock_flight_view(request):
    """Dynamically creates a DB flight from POST data and redirects to book."""
    if request.method == 'POST':
        import random
        from reservations.city_coords import flight_duration_minutes
        from datetime import datetime, timedelta
        from django.utils.dateparse import parse_datetime

        airline = request.POST.get('airline', 'AirLine')
        origin = request.POST.get('origin', 'Unknown')
        destination = request.POST.get('destination', 'Unknown')
        price = request.POST.get('price', '5000')
        
        # Parse departure time (assume ISO string from template)
        dep_str = request.POST.get('departure_time')
        if dep_str:
            departure_time = parse_datetime(dep_str)
        else:
            departure_time = datetime.now()

        # Calculate arrival time using real distance
        duration_mins = flight_duration_minutes(origin, destination)
        arrival_time = departure_time + timedelta(minutes=duration_mins)

        flight_number = f"{airline[:2].upper()}{random.randint(1000, 9999)}"
        while Flight.objects.filter(flight_number=flight_number).exists():
            flight_number = f"{airline[:2].upper()}{random.randint(1000, 9999)}"

        flight = Flight.objects.create(
            flight_number=flight_number,
            airline=airline,
            origin=origin,
            destination=destination,
            departure_time=departure_time,
            arrival_time=arrival_time,
            price=price,
            seats_available=180,
            total_seats=180,
            status='scheduled'
        )
        return redirect('reservations:book_flight', flight_id=flight.id)
    return redirect('reservations:flight_list')


@login_required
def booking_delete_view(request, pk):
    """Delete a past or cancelled booking (POST only)."""
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status == 'cancelled':
        # Safely remove entirely
        ref = booking.booking_reference
        booking.delete()
        messages.success(request, f'Booking {ref} has been removed from your history.')
    else:
        messages.warning(request, 'You can only delete cancelled bookings.')
    return redirect('reservations:my_bookings')


@login_required
def submit_review_view(request, flight_id):
    """Handle submission of a flight review."""
    if request.method == 'POST':
        flight = get_object_or_404(Flight, pk=flight_id)
        
        # Verify the user has a booking for this flight
        if not Booking.objects.filter(user=request.user, flight=flight).exists():
            messages.error(request, 'You can only review flights you have booked.')
            return redirect('reservations:flight_list')
        
        from .forms import ReviewForm
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.flight = flight
            from django.db import IntegrityError
            try:
                review.save()
                messages.success(request, 'Your review has been submitted successfully!')
            except IntegrityError:
                messages.error(request, 'You have already reviewed this flight.')
        else:
            messages.error(request, 'There was an error with your review submission.')
            
        referer = request.META.get('HTTP_REFERER')
        if referer:
            return redirect(referer)
        return redirect('reservations:my_bookings')
    
    return redirect('reservations:flight_list')

