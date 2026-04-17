from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path('flights/', views.flight_list_view, name='flight_list'),
    path('flights/available-dates/', views.available_dates_api, name='available_dates'),
    path('flights/create-mock/', views.create_mock_flight_view, name='create_mock_flight'),
    path('flights/<int:flight_id>/book/', views.book_flight_view, name='book_flight'),
    path('bookings/', views.my_bookings_view, name='my_bookings'),
    path('bookings/<int:pk>/', views.booking_detail_view, name='booking_detail'),
    path('bookings/<int:pk>/cancel/', views.booking_cancel_view, name='booking_cancel'),
    path('bookings/<int:pk>/delete/', views.booking_delete_view, name='booking_delete'),
    path('flights/<int:flight_id>/rate/', views.submit_review_view, name='submit_review'),
]
