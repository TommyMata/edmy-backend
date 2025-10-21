from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Tour, TourSchedule, Booking
from .serializers import TourListSerializer, TourDetailSerializer, SimpleBookingSerializer


@api_view(['GET'])
def available_tours(request):
    """
    Get all available rafting tours with next available schedules
    """
    tours = Tour.objects.filter(is_active=True).order_by('price_adult')
    
    tours_data = []
    for tour in tours:
        # Get next available schedule for each tour
        next_schedule = tour.schedules.filter(
            date__gte=timezone.now().date(),
            is_available=True,
            available_spots__gt=0
        ).first()
        
        tour_data = {
            'id': tour.id,
            'title': tour.title,
            'short_description': tour.short_description,
            'category': tour.category.name,
            'difficulty': tour.difficulty,
            'duration_hours': tour.duration_hours,
            'location': tour.location,
            'price_adult': tour.price_adult,
            'price_child': tour.price_child,
            'price_senior': tour.price_senior,
            'main_image': tour.main_image,
            'max_participants': tour.max_participants,
            'next_available': {
                'schedule_id': next_schedule.id,
                'date': next_schedule.date,
                'start_time': next_schedule.start_time,
                'available_spots': next_schedule.available_spots
            } if next_schedule else None
        }
        tours_data.append(tour_data)
    
    return Response({
        'count': len(tours_data),
        'tours': tours_data
    })


@api_view(['GET'])
def tour_availability(request, tour_id):
    """
    Check availability for a specific tour in the next 30 days
    """
    try:
        tour = Tour.objects.get(id=tour_id, is_active=True)
    except Tour.DoesNotExist:
        return Response(
            {'error': 'Tour not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get participants from query params
    participants = int(request.query_params.get('participants', 1))
    
    # Get available schedules for next 30 days
    start_date = timezone.now().date()
    end_date = start_date + timezone.timedelta(days=30)
    
    available_schedules = TourSchedule.objects.filter(
        tour=tour,
        date__range=[start_date, end_date],
        is_available=True,
        available_spots__gte=participants
    ).order_by('date', 'start_time')
    
    schedules_data = []
    for schedule in available_schedules:
        schedules_data.append({
            'schedule_id': schedule.id,
            'date': schedule.date,
            'start_time': schedule.start_time,
            'end_time': schedule.end_time,
            'available_spots': schedule.available_spots,
            'price_override': schedule.price_override
        })
    
    return Response({
        'tour_id': tour.id,
        'tour_title': tour.title,
        'participants_requested': participants,
        'available_schedules': schedules_data,
        'total_available_dates': len(schedules_data)
    })


@api_view(['POST'])
def simulate_booking(request):
    """
    Simulate a booking without payment (for testing purposes)
    """
    serializer = SimpleBookingSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            booking = serializer.save()
            
            # Calculate pricing details
            tour = booking.tour_schedule.tour
            pricing_breakdown = {
                'adults': {
                    'count': booking.adults,
                    'price_per_person': tour.price_adult,
                    'subtotal': booking.adults * tour.price_adult
                },
                'children': {
                    'count': booking.children,
                    'price_per_person': tour.price_child or 0,
                    'subtotal': booking.children * (tour.price_child or 0)
                },
                'seniors': {
                    'count': booking.seniors,
                    'price_per_person': tour.price_senior or 0,
                    'subtotal': booking.seniors * (tour.price_senior or 0)
                },
                'total_price': booking.total_price
            }
            
            return Response({
                'success': True,
                'message': 'Booking simulation successful!',
                'booking_details': {
                    'booking_id': booking.booking_id,
                    'tour_title': tour.title,
                    'date': booking.tour_schedule.date,
                    'time': booking.tour_schedule.start_time,
                    'customer_name': booking.customer_name,
                    'customer_email': booking.customer_email,
                    'total_participants': booking.total_participants,
                    'status': booking.status,
                    'pricing': pricing_breakdown,
                    'remaining_spots': booking.tour_schedule.available_spots
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': f'Booking creation failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'error': 'Invalid booking data',
        'details': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def booking_status(request, booking_id):
    """
    Check the status of a booking by booking_id
    """
    try:
        booking = Booking.objects.get(booking_id=booking_id)
        
        return Response({
            'booking_id': booking.booking_id,
            'tour_title': booking.tour_schedule.tour.title,
            'customer_name': booking.customer_name,
            'date': booking.tour_schedule.date,
            'time': booking.tour_schedule.start_time,
            'total_participants': booking.total_participants,
            'total_price': booking.total_price,
            'status': booking.status,
            'created_at': booking.created_at
        })
        
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )