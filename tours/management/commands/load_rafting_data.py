from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from tours.models import Category, Tour, TourSchedule
import random


class Command(BaseCommand):
    help = 'Load sample data for rafting tours'

    def handle(self, *args, **options):
        # Clear existing data first
        TourSchedule.objects.all().delete()
        Tour.objects.all().delete()
        Category.objects.all().delete()
        
        self.stdout.write('Creating rafting sample data...')

        # Create rafting categories
        categories_data = [
            {
                'name': 'White Water Rafting',
                'description': 'Exciting white water rafting adventures for all skill levels',
                'image': 'https://example.com/whitewater-rafting.jpg'
            },
            {
                'name': 'Family Rafting',
                'description': 'Gentle rafting experiences perfect for families with children',
                'image': 'https://example.com/family-rafting.jpg'
            },
            {
                'name': 'Extreme Rafting',
                'description': 'High-intensity rafting for adrenaline seekers',
                'image': 'https://example.com/extreme-rafting.jpg'
            },
            {
                'name': 'Multi-Day Rafting',
                'description': 'Extended rafting expeditions with camping',
                'image': 'https://example.com/multiday-rafting.jpg'
            }
        ]

        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories.append(category)
            if created:
                self.stdout.write(f'✓ Category created: {category.name}')

        # Create rafting tours
        tours_data = [
            {
                'title': 'Beginner Rapids Adventure',
                'short_description': 'Perfect introduction to white water rafting with Class I-II rapids',
                'description': 'Experience the thrill of white water rafting on this beginner-friendly adventure. Navigate through gentle Class I-II rapids while enjoying stunning canyon scenery. Our expert guides ensure safety while maximizing fun for first-time rafters.',
                'category': 'White Water Rafting',
                'duration_days': 1,
                'duration_hours': 4,
                'max_participants': 8,
                'min_participants': 4,
                'difficulty': 'easy',
                'location': 'Rio Aventura Canyon',
                'meeting_point': 'Adventure Base Camp - Main Parking Lot',
                'price_adult': 85.00,
                'price_child': 60.00,
                'price_senior': 75.00,
                'main_image': 'https://example.com/beginner-rafting.jpg',
                'includes': ['Professional guide', 'Safety equipment', 'Wetsuit', 'Helmet', 'Life jacket', 'Light snacks'],
                'not_includes': ['Transportation to base', 'Lunch', 'Photos', 'Gratuities'],
                'requirements': 'Must be able to swim, minimum age 12, maximum weight 250lbs',
                'recommendations': 'Bring water shoes, change of clothes, waterproof camera',
            },
            {
                'title': 'Family Fun Float',
                'short_description': 'Gentle rafting experience designed for families with children',
                'description': 'Enjoy a peaceful float down calm waters perfect for families. This tour features gentle currents, beautiful wildlife viewing opportunities, and safe conditions for children as young as 6 years old.',
                'category': 'Family Rafting',
                'duration_days': 1,
                'duration_hours': 3,
                'max_participants': 12,
                'min_participants': 6,
                'difficulty': 'easy',
                'location': 'Peaceful River Valley',
                'meeting_point': 'Family Adventure Center',
                'price_adult': 65.00,
                'price_child': 45.00,
                'price_senior': 60.00,
                'main_image': 'https://example.com/family-float.jpg',
                'includes': ['Certified family guide', 'Safety gear', 'Life jackets for all ages', 'Snacks', 'Wildlife guide'],
                'not_includes': ['Transportation', 'Meals', 'Souvenirs'],
                'requirements': 'Children must be 6+ years old, supervised by adult, basic swimming ability',
                'recommendations': 'Sun protection, comfortable clothes that can get wet, water bottle',
            },
            {
                'title': 'Adrenaline Rush - Class IV Rapids',
                'short_description': 'High-intensity rafting through challenging Class IV rapids',
                'description': 'For experienced rafters seeking maximum adrenaline! Navigate through intense Class IV rapids with names like "The Washing Machine" and "Devils Drop". This advanced tour requires previous rafting experience and excellent physical condition.',
                'category': 'Extreme Rafting',
                'duration_days': 1,
                'duration_hours': 6,
                'max_participants': 6,
                'min_participants': 4,
                'difficulty': 'extreme',
                'location': 'Wild Rapids Gorge',
                'meeting_point': 'Extreme Sports Outpost',
                'price_adult': 150.00,
                'price_child': 0.00,
                'price_senior': 0.00,
                'main_image': 'https://example.com/extreme-rafting.jpg',
                'includes': ['Expert guide', 'Premium safety equipment', 'Professional wetsuit', 'Action photos', 'Energy lunch'],
                'not_includes': ['Transportation', 'Insurance', 'Personal gear'],
                'requirements': 'Previous rafting experience required, age 18-50, excellent physical condition, sign waiver',
                'recommendations': 'High-energy breakfast, secure all personal items, prepare for intense workout',
            },
            {
                'title': 'Two-Day River Expedition',
                'short_description': 'Multi-day rafting adventure with riverside camping',
                'description': 'Embark on a two-day rafting expedition featuring diverse rapids, pristine wilderness, and overnight camping under the stars. Includes all meals, camping gear, and unforgettable memories.',
                'category': 'Multi-Day Rafting',
                'duration_days': 2,
                'duration_hours': 16,
                'max_participants': 10,
                'min_participants': 6,
                'difficulty': 'moderate',
                'location': 'Wilderness River Corridor',
                'meeting_point': 'Expedition Base Camp',
                'price_adult': 320.00,
                'price_child': 250.00,
                'price_senior': 290.00,
                'main_image': 'https://example.com/multiday-expedition.jpg',
                'includes': ['Experienced guides', 'All camping equipment', 'All meals', 'Safety gear', 'Transportation during tour'],
                'not_includes': ['Transportation to/from base', 'Sleeping bag', 'Personal items', 'Alcoholic beverages'],
                'requirements': 'Age 14+, moderate fitness level, camping experience helpful',
                'recommendations': 'Pack light, bring personal medications, comfortable camping clothes',
            },
            {
                'title': 'Sunset Rapids Experience',
                'short_description': 'Evening rafting adventure with spectacular sunset views',
                'description': 'Experience the magic of rafting during golden hour. Navigate exciting Class II-III rapids while enjoying breathtaking sunset views over the canyon. Perfect for photographers and adventure seekers.',
                'category': 'White Water Rafting',
                'duration_days': 1,
                'duration_hours': 3,
                'max_participants': 8,
                'min_participants': 4,
                'difficulty': 'moderate',
                'location': 'Sunset Canyon',
                'meeting_point': 'Canyon View Lodge',
                'price_adult': 95.00,
                'price_child': 70.00,
                'price_senior': 85.00,
                'main_image': 'https://example.com/sunset-rafting.jpg',
                'includes': ['Professional guide', 'Safety equipment', 'Waterproof bag for camera', 'Hot chocolate after'],
                'not_includes': ['Dinner', 'Transportation', 'Photography services'],
                'requirements': 'Age 12+, comfortable in water, suitable for intermediate swimmers',
                'recommendations': 'Bring camera with strap, warm layers for after sunset, headlamp',
            }
        ]

        tours = []
        for tour_data in tours_data:
            category = Category.objects.get(name=tour_data['category'])
            tour_data['category'] = category
            
            tour, created = Tour.objects.get_or_create(
                title=tour_data['title'],
                defaults=tour_data
            )
            tours.append(tour)
            if created:
                self.stdout.write(f'✓ Tour created: {tour.title}')

        # Create schedules for the next 30 days
        self.stdout.write('Creating schedules...')
        start_date = timezone.now().date()
        
        for tour in tours:
            for i in range(30):  # Next 30 days
                date = start_date + timedelta(days=i)
                
                # Create 1-3 schedules per day for each tour
                num_schedules = random.randint(1, 3)
                times = ['09:00', '14:00', '16:00']
                
                for j in range(num_schedules):
                    start_time = datetime.strptime(times[j], '%H:%M').time()
                    
                    # Calculate end time
                    start_hour = start_time.hour
                    end_hour = min(23, start_hour + tour.duration_hours)
                    end_time = datetime.strptime(f'{end_hour}:00', '%H:%M').time()
                    
                    # Random available spots between min and max participants
                    available_spots = random.randint(
                        tour.min_participants, 
                        tour.max_participants
                    )
                    
                    schedule, created = TourSchedule.objects.get_or_create(
                        tour=tour,
                        date=date,
                        start_time=start_time,
                        defaults={
                            'end_time': end_time,
                            'available_spots': available_spots,
                            'is_available': True
                        }
                    )
                    
                    if created and i < 5:  # Only show first 5 days
                        self.stdout.write(
                            f'  ✓ Schedule: {tour.title} - {date} {start_time}'
                        )

        self.stdout.write(
            self.style.SUCCESS('Rafting sample data created successfully!')
        )
        self.stdout.write(f'Categories: {Category.objects.count()}')
        self.stdout.write(f'Tours: {Tour.objects.count()}')
        self.stdout.write(f'Schedules: {TourSchedule.objects.count()}')