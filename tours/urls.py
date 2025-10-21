from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, rafting_views

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet)
router.register(r'tours', views.TourViewSet)
router.register(r'bookings', views.BookingViewSet)

urlpatterns = [
    path('api/v1/', include(router.urls)),
    
    # Specific rafting endpoints
    path('api/v1/rafting/tours/', rafting_views.available_tours, name='available-tours'),
    path('api/v1/rafting/tours/<int:tour_id>/availability/', rafting_views.tour_availability, name='tour-availability'),
    path('api/v1/rafting/book/', rafting_views.simulate_booking, name='simulate-booking'),
    path('api/v1/rafting/booking/<str:booking_id>/', rafting_views.booking_status, name='booking-status'),
]