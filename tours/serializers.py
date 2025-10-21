from rest_framework import serializers
from .models import Category, Tour, TourSchedule, Booking, Review, FAQ


class CategorySerializer(serializers.ModelSerializer):
    tours_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'image', 'tours_count', 'created_at']

    def get_tours_count(self, obj):
        return obj.tours.filter(is_active=True).count()


class TourScheduleSerializer(serializers.ModelSerializer):
    is_full = serializers.ReadOnlyField()
    available_spots = serializers.IntegerField(read_only=True)

    class Meta:
        model = TourSchedule
        fields = [
            'id', 'date', 'start_time', 'end_time', 
            'available_spots', 'price_override', 'is_available', 
            'is_full'
        ]


class TourListSerializer(serializers.ModelSerializer):
    """Serializer for tour listing (less information)"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    rating_average = serializers.ReadOnlyField()
    total_reviews = serializers.ReadOnlyField()
    next_schedule = serializers.SerializerMethodField()

    class Meta:
        model = Tour
        fields = [
            'id', 'title', 'short_description', 'category_name',
            'duration_days', 'duration_hours', 'difficulty', 'location',
            'price_adult', 'main_image', 'rating_average', 'total_reviews',
            'next_schedule'
        ]

    def get_next_schedule(self, obj):
        """Get next available schedule"""
        from django.utils import timezone
        next_schedule = obj.schedules.filter(
            date__gte=timezone.now().date(),
            is_available=True,
            available_spots__gt=0
        ).first()
        
        if next_schedule:
            return {
                'date': next_schedule.date,
                'start_time': next_schedule.start_time,
                'available_spots': next_schedule.available_spots
            }
        return None


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = [
            'id', 'customer_name', 'rating', 'title', 'comment',
            'is_verified', 'created_at'
        ]


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'order']


class TourDetailSerializer(serializers.ModelSerializer):
    """Complete serializer for tour details"""
    category = CategorySerializer(read_only=True)
    schedules = TourScheduleSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    faqs = FAQSerializer(many=True, read_only=True)
    rating_average = serializers.ReadOnlyField()
    total_reviews = serializers.ReadOnlyField()

    class Meta:
        model = Tour
        fields = [
            'id', 'title', 'description', 'short_description', 'category',
            'duration_days', 'duration_hours', 'max_participants', 'min_participants',
            'difficulty', 'location', 'meeting_point', 'latitude', 'longitude',
            'price_adult', 'price_child', 'price_senior', 'main_image', 'gallery_images',
            'includes', 'not_includes', 'requirements', 'recommendations', 
            'cancellation_policy', 'rating_average', 'total_reviews',
            'schedules', 'reviews', 'faqs', 'created_at'
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            'tour_schedule', 'customer_name', 'customer_email', 'customer_phone',
            'customer_document', 'adults', 'children', 'seniors', 'special_requests'
        ]

    def validate(self, attrs):
        """Custom validations"""
        tour_schedule = attrs['tour_schedule']
        total_participants = attrs['adults'] + attrs['children'] + attrs['seniors']

        # Check availability
        if tour_schedule.available_spots < total_participants:
            raise serializers.ValidationError(
                f"Only {tour_schedule.available_spots} spots available"
            )

        # Check if tour is available
        if not tour_schedule.is_available:
            raise serializers.ValidationError("This schedule is not available")

        # Check that date is not in the past
        from django.utils import timezone
        if tour_schedule.date < timezone.now().date():
            raise serializers.ValidationError("Cannot book for past dates")

        return attrs

    def create(self, validated_data):
        # Calculate total price
        tour_schedule = validated_data['tour_schedule']
        tour = tour_schedule.tour
        
        adults = validated_data['adults']
        children = validated_data['children']
        seniors = validated_data['seniors']

        total_price = adults * tour.price_adult
        if tour.price_child and children > 0:
            total_price += children * tour.price_child
        if tour.price_senior and seniors > 0:
            total_price += seniors * tour.price_senior

        # If there's price override in schedule, use it
        if tour_schedule.price_override:
            total_price = (adults + children + seniors) * tour_schedule.price_override

        validated_data['total_price'] = total_price

        # Create booking
        booking = super().create(validated_data)

        # Reduce available spots
        total_participants = adults + children + seniors
        tour_schedule.available_spots -= total_participants
        tour_schedule.save()

        return booking


class BookingSerializer(serializers.ModelSerializer):
    tour_title = serializers.CharField(source='tour_schedule.tour.title', read_only=True)
    tour_date = serializers.DateField(source='tour_schedule.date', read_only=True)
    tour_time = serializers.TimeField(source='tour_schedule.start_time', read_only=True)
    total_participants = serializers.ReadOnlyField()
    is_paid = serializers.ReadOnlyField()

    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'tour_title', 'tour_date', 'tour_time',
            'customer_name', 'customer_email', 'customer_phone',
            'adults', 'children', 'seniors', 'total_participants',
            'total_price', 'paid_amount', 'is_paid', 'status',
            'special_requests', 'created_at'
        ]


class SimpleBookingSerializer(serializers.Serializer):
    """Simple serializer for booking simulation (no authentication required)"""
    tour_schedule_id = serializers.IntegerField()
    customer_name = serializers.CharField(max_length=200)
    customer_email = serializers.EmailField()
    customer_phone = serializers.CharField(max_length=20)
    adults = serializers.IntegerField(min_value=1, default=1)
    children = serializers.IntegerField(min_value=0, default=0)
    seniors = serializers.IntegerField(min_value=0, default=0)
    special_requests = serializers.CharField(max_length=500, required=False, allow_blank=True)

    def validate(self, attrs):
        """Validate booking data"""
        try:
            tour_schedule = TourSchedule.objects.get(id=attrs['tour_schedule_id'])
        except TourSchedule.DoesNotExist:
            raise serializers.ValidationError("Tour schedule not found")
        
        total_participants = attrs['adults'] + attrs['children'] + attrs['seniors']
        
        # Check availability
        if tour_schedule.available_spots < total_participants:
            raise serializers.ValidationError(
                f"Only {tour_schedule.available_spots} spots available, you requested {total_participants}"
            )
        
        # Check if tour is available
        if not tour_schedule.is_available:
            raise serializers.ValidationError("This schedule is not available")
        
        # Check that date is not in the past
        from django.utils import timezone
        if tour_schedule.date < timezone.now().date():
            raise serializers.ValidationError("Cannot book for past dates")
        
        attrs['tour_schedule'] = tour_schedule
        return attrs

    def create(self, validated_data):
        """Create a simulated booking"""
        tour_schedule = validated_data.pop('tour_schedule')
        validated_data.pop('tour_schedule_id')
        
        # Calculate total price
        tour = tour_schedule.tour
        adults = validated_data['adults']
        children = validated_data['children']
        seniors = validated_data['seniors']

        total_price = adults * tour.price_adult
        if tour.price_child and children > 0:
            total_price += children * tour.price_child
        if tour.price_senior and seniors > 0:
            total_price += seniors * tour.price_senior

        # If there's price override in schedule, use it
        if tour_schedule.price_override:
            total_price = (adults + children + seniors) * tour_schedule.price_override

        # Create booking
        booking = Booking.objects.create(
            tour_schedule=tour_schedule,
            total_price=total_price,
            status='pending',  # Start as pending for simulation
            **validated_data
        )

        # Reduce available spots
        total_participants = adults + children + seniors
        tour_schedule.available_spots -= total_participants
        tour_schedule.save()

        return booking


class AvailabilitySerializer(serializers.Serializer):
    """Serializer for availability queries"""
    tour_id = serializers.IntegerField()
    date_from = serializers.DateField()
    date_to = serializers.DateField()
    participants = serializers.IntegerField(default=1)

    def validate(self, attrs):
        from django.utils import timezone
        
        if attrs['date_from'] < timezone.now().date():
            raise serializers.ValidationError("Start date cannot be before today")
        
        if attrs['date_to'] < attrs['date_from']:
            raise serializers.ValidationError("End date must be after start date")
        
        if attrs['participants'] < 1:
            raise serializers.ValidationError("Must have at least 1 participant")

        return attrs