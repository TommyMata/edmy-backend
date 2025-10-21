from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    """Tour categories (e.g: Adventure, Cultural, Gastronomic, etc.)"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Tour(models.Model):
    """Main model for tours"""
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('moderate', 'Moderate'),
        ('hard', 'Hard'),
        ('extreme', 'Extreme'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    short_description = models.CharField(max_length=300)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='tours')
    
    # Basic information
    duration_days = models.PositiveIntegerField(default=1)
    duration_hours = models.PositiveIntegerField(default=8)
    max_participants = models.PositiveIntegerField()
    min_participants = models.PositiveIntegerField(default=1)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    
    # Location
    location = models.CharField(max_length=200)
    meeting_point = models.CharField(max_length=300)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Pricing
    price_adult = models.DecimalField(max_digits=10, decimal_places=2)
    price_child = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_senior = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Images and multimedia
    main_image = models.URLField()
    gallery_images = models.JSONField(default=list, blank=True)  # List of image URLs
    
    # Includes/Excludes
    includes = models.JSONField(default=list, blank=True)  # List of what's included
    not_includes = models.JSONField(default=list, blank=True)  # List of what's NOT included
    
    # Additional information
    requirements = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    cancellation_policy = models.TextField(blank=True)
    
    # Status and dates
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def rating_average(self):
        """Calculate average rating"""
        reviews = self.reviews.all()
        if reviews:
            return sum(review.rating for review in reviews) / len(reviews)
        return 0

    @property
    def total_reviews(self):
        """Count total reviews"""
        return self.reviews.count()


class TourSchedule(models.Model):
    """Available schedules for each tour"""
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='schedules')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    available_spots = models.PositiveIntegerField()
    price_override = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['tour', 'date', 'start_time']
        ordering = ['date', 'start_time']

    def __str__(self):
        return f"{self.tour.title} - {self.date} {self.start_time}"

    @property
    def is_full(self):
        """Check if tour is full"""
        return self.available_spots <= 0


class Booking(models.Model):
    """Tour bookings"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    # Booking information
    booking_id = models.CharField(max_length=20, unique=True)
    tour_schedule = models.ForeignKey(TourSchedule, on_delete=models.CASCADE, related_name='bookings')
    
    # Customer information
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    customer_document = models.CharField(max_length=50, blank=True)
    
    # Participants
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    seniors = models.PositiveIntegerField(default=0)
    
    # Pricing and payments
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Status and dates
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    special_requests = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking {self.booking_id} - {self.customer_name}"

    @property
    def total_participants(self):
        """Total participants"""
        return self.adults + self.children + self.seniors

    @property
    def is_paid(self):
        """Check if fully paid"""
        return self.paid_amount >= self.total_price

    def save(self, *args, **kwargs):
        if not self.booking_id:
            # Generate unique ID for booking
            import uuid
            import random
            self.booking_id = f"EDM{random.randint(1000, 9999)}{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)


class Review(models.Model):
    """Tour reviews"""
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='reviews')
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, null=True, blank=True)
    
    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200)
    comment = models.TextField()
    
    is_verified = models.BooleanField(default=False)  # Verified review (real customer)
    is_approved = models.BooleanField(default=True)   # Approved review for display
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review {self.rating}⭐ - {self.tour.title}"


class FAQ(models.Model):
    """Frequently asked questions per tour"""
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='faqs')
    question = models.CharField(max_length=300)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"FAQ: {self.question}"
