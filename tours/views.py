from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from .models import Category, Tour, TourSchedule, Booking, Review
from .serializers import (
    CategorySerializer, TourListSerializer, TourDetailSerializer,
    TourScheduleSerializer, BookingCreateSerializer, BookingSerializer,
    ReviewSerializer, AvailabilitySerializer
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for tour categories"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']


class TourViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for tours"""
    queryset = Tour.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'difficulty', 'location']
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['price_adult', 'duration_days', 'created_at', 'rating_average']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TourDetailSerializer
        return TourListSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by price range
        price_min = self.request.query_params.get('price_min')
        price_max = self.request.query_params.get('price_max')
        
        if price_min:
            queryset = queryset.filter(price_adult__gte=price_min)
        if price_max:
            queryset = queryset.filter(price_adult__lte=price_max)

        # Filter by duration
        duration_min = self.request.query_params.get('duration_min')
        duration_max = self.request.query_params.get('duration_max')
        
        if duration_min:
            queryset = queryset.filter(duration_days__gte=duration_min)
        if duration_max:
            queryset = queryset.filter(duration_days__lte=duration_max)

        # Filter by availability on specific dates
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        
        if date_from and date_to:
            queryset = queryset.filter(
                schedules__date__range=[date_from, date_to],
                schedules__is_available=True,
                schedules__available_spots__gt=0
            ).distinct()

        return queryset

    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        """Check availability for a specific tour"""
        tour = self.get_object()
        serializer = AvailabilitySerializer(data=request.query_params)
        
        if serializer.is_valid():
            date_from = serializer.validated_data['date_from']
            date_to = serializer.validated_data['date_to']
            participants = serializer.validated_data['participants']
            
            schedules = TourSchedule.objects.filter(
                tour=tour,
                date__range=[date_from, date_to],
                is_available=True,
                available_spots__gte=participants
            ).order_by('date', 'start_time')
            
            availability_data = TourScheduleSerializer(schedules, many=True).data
            
            return Response({
                'tour_id': tour.id,
                'tour_title': tour.title,
                'participants_requested': participants,
                'available_schedules': availability_data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def reviews(self, request, pk=None):
        """Get reviews for a specific tour"""
        tour = self.get_object()
        reviews = Review.objects.filter(tour=tour, is_approved=True)
        serializer = ReviewSerializer(reviews, many=True)
        
        return Response({
            'tour_id': tour.id,
            'rating_average': tour.rating_average,
            'total_reviews': tour.total_reviews,
            'reviews': serializer.data
        })


class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet for bookings"""
    queryset = Booking.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        return BookingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by customer email (so they can see their bookings)
        email = self.request.query_params.get('email')
        if email:
            queryset = queryset.filter(customer_email=email)
        
        # Filter by booking_id
        booking_id = self.request.query_params.get('booking_id')
        if booking_id:
            queryset = queryset.filter(booking_id=booking_id)

        return queryset

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a booking"""
        booking = self.get_object()
        
        if booking.status == 'cancelled':
            return Response(
                {'error': 'This booking is already cancelled'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if booking.status == 'completed':
            return Response(
                {'error': 'Cannot cancel a completed booking'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if cancellation is allowed (e.g: at least 24h before)
        from datetime import timedelta
        cancellation_deadline = timezone.datetime.combine(
            booking.tour_schedule.date, 
            booking.tour_schedule.start_time
        ) - timedelta(hours=24)
        
        if timezone.now() > cancellation_deadline:
            return Response(
                {'error': 'Cannot cancel with less than 24 hours notice'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        # Cancel and return available spots
        booking.status = 'cancelled'
        booking.save()
        
        # Return available spots
        booking.tour_schedule.available_spots += booking.total_participants
        booking.tour_schedule.save()

        return Response({
            'message': 'Booking cancelled successfully',
            'booking_id': booking.booking_id
        })

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search booking by booking_id or email"""
        booking_id = request.query_params.get('booking_id')
        email = request.query_params.get('email')
        
        if not booking_id and not email:
            return Response(
                {'error': 'Must provide booking_id or email'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset()
        
        if booking_id:
            queryset = queryset.filter(booking_id=booking_id)
        elif email:
            queryset = queryset.filter(customer_email=email)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
