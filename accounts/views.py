from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model

from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileUpdateForm
from reservations.models import Booking

User = get_user_model()


def home_view(request):
    """Public landing page."""
    return render(request, 'home.html')


def register_view(request):
    """Handle new user registration."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'Welcome aboard, {user.first_name or user.username}! '
                f'Your account has been created successfully.'
            )
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'accounts:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = CustomAuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Log out the current user."""
    if request.user.is_authenticated:
        username = request.user.first_name or request.user.username
        logout(request)
        messages.info(request, f'You have been logged out. See you soon, {username}!')
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    """User dashboard - shows profile and recent bookings."""
    user_bookings = Booking.objects.filter(
        user=request.user
    ).select_related('flight').order_by('-booking_date')[:5]

    INDIAN_CITIES = {
        "Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata",
        "Hyderabad", "Ahmedabad", "Pune", "Goa", "Jaipur",
        "Kochi", "Lucknow", "Srinagar", "Varanasi", "Amritsar",
        "Udaipur", "Bhopal", "Nagpur", "Indore", "Coimbatore",
        "Gorakhpur", "Patna", "Ranchi", "Raipur", "Chandigarh",
        "Dehradun", "Jammu", "Leh", "Jodhpur", "Agra",
        "Aurangabad", "Guwahati", "Bhubaneswar", "Visakhapatnam",
        "Thiruvananthapuram", "Mangalore", "Hubli", "Belgaum",
        "Madurai", "Tiruchirappalli", "Vijayawada", "Rajahmundry",
        "Mysore", "Shimla", "Kullu", "Imphal", "Dibrugarh", "Dimapur",
    }
    all_bookings = Booking.objects.filter(user=request.user).select_related('flight')
    international_count = sum(
        1 for b in all_bookings
        if b.flight.origin not in INDIAN_CITIES or b.flight.destination not in INDIAN_CITIES
    )

    context = {
        'user': request.user,
        'recent_bookings': user_bookings,
        'total_bookings': Booking.objects.filter(user=request.user).count(),
        'confirmed_bookings': Booking.objects.filter(
            user=request.user, status='confirmed'
        ).count(),
        'international_bookings': international_count,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_update_view(request):
    """Update user profile information."""
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile_update.html', {'form': form})
