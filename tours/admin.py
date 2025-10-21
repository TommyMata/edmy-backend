from django.contrib import admin
from .models import Category, Tour, TourSchedule, Booking, Review, FAQ


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']


class TourScheduleInline(admin.TabularInline):
    model = TourSchedule
    extra = 1
    fields = ['date', 'start_time', 'end_time', 'available_spots', 'price_override', 'is_available']


class FAQInline(admin.TabularInline):
    model = FAQ
    extra = 1
    fields = ['question', 'answer', 'order', 'is_active']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'location', 'price_adult', 'difficulty', 'is_active', 'created_at']
    list_filter = ['category', 'difficulty', 'is_active', 'location']
    search_fields = ['title', 'location', 'description']
    readonly_fields = ['created_at', 'updated_at', 'rating_average', 'total_reviews']
    inlines = [TourScheduleInline, FAQInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'short_description', 'description', 'category', 'is_active')
        }),
        ('Tour Details', {
            'fields': ('duration_days', 'duration_hours', 'max_participants', 'min_participants', 'difficulty')
        }),
        ('Location', {
            'fields': ('location', 'meeting_point', 'latitude', 'longitude')
        }),
        ('Pricing', {
            'fields': ('price_adult', 'price_child', 'price_senior')
        }),
        ('Multimedia', {
            'fields': ('main_image', 'gallery_images')
        }),
        ('Includes/Excludes', {
            'fields': ('includes', 'not_includes')
        }),
        ('Additional Information', {
            'fields': ('requirements', 'recommendations', 'cancellation_policy')
        }),
        ('Statistics', {
            'fields': ('rating_average', 'total_reviews', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TourSchedule)
class TourScheduleAdmin(admin.ModelAdmin):
    list_display = ['tour', 'date', 'start_time', 'available_spots', 'is_available']
    list_filter = ['tour', 'date', 'is_available']
    search_fields = ['tour__title']
    date_hierarchy = 'date'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'customer_name', 'tour_schedule', 'total_participants', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'tour_schedule__tour', 'created_at']
    search_fields = ['booking_id', 'customer_name', 'customer_email']
    readonly_fields = ['booking_id', 'created_at', 'updated_at', 'total_participants', 'is_paid']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Booking Information', {
            'fields': ('booking_id', 'tour_schedule', 'status')
        }),
        ('Customer Information', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'customer_document')
        }),
        ('Participants', {
            'fields': ('adults', 'children', 'seniors', 'total_participants')
        }),
        ('Pricing and Payments', {
            'fields': ('total_price', 'paid_amount', 'is_paid')
        }),
        ('Additional Details', {
            'fields': ('special_requests', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['tour', 'customer_name', 'rating', 'is_verified', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_verified', 'is_approved', 'tour']
    search_fields = ['customer_name', 'title', 'tour__title']
    readonly_fields = ['created_at', 'updated_at']
    
    actions = ['approve_reviews', 'disapprove_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Approve selected reviews"
    
    def disapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_reviews.short_description = "Disapprove selected reviews"


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['tour', 'question', 'order', 'is_active']
    list_filter = ['tour', 'is_active']
    search_fields = ['question', 'answer', 'tour__title']
