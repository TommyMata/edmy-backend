# Edmy Backend - Rafting Tours API

A Django REST API for managing rafting tours, bookings, and availability.

## 🚀 Features

- **Tour Management**: List available rafting tours with detailed information
- **Real-time Availability**: Check tour schedules and available spots
- **Booking System**: Simple booking simulation without authentication
- **Multi-participant Support**: Adult, child, and senior pricing
- **RESTful API**: Clean, well-documented endpoints

## 🏗️ Tech Stack

- **Backend**: Django 5.2.7
- **API**: Django REST Framework
- **Database**: MySQL (production) / SQLite (development)
- **Language**: Python 3.13

## 📋 API Endpoints

### Rafting Tours API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/rafting/tours/` | List all available tours |
| `GET` | `/api/v1/rafting/tours/{id}/availability/` | Check tour availability |
| `POST` | `/api/v1/rafting/book/` | Create a booking simulation |
| `GET` | `/api/v1/rafting/booking/{booking_id}/` | Get booking status |

### Example Usage

```bash
# Get all tours
curl http://localhost:8000/api/v1/rafting/tours/

# Check availability for 4 participants
curl "http://localhost:8000/api/v1/rafting/tours/6/availability/?participants=4"

# Create a booking
curl -X POST http://localhost:8000/api/v1/rafting/book/ \
  -H "Content-Type: application/json" \
  -d '{
    "tour_schedule_id": 314,
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "+1234567890",
    "adults": 2,
    "children": 1,
    "seniors": 0,
    "special_requests": "First time rafting"
  }'
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.13+
- MySQL (optional, uses SQLite by default)
- Git

### Local Development Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/edmy-backend.git
   cd edmy-backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Load sample data**:
   ```bash
   python manage.py load_rafting_data
   ```

6. **Create superuser** (optional):
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server**:
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/api/v1/rafting/`

## 📊 Sample Data

The project includes 5 rafting tours:
- **Beginner Rapids Adventure** - Class I-II rapids, perfect for beginners
- **Family Fun Float** - Gentle waters ideal for families with children
- **Adrenaline Rush** - Class IV rapids for experienced rafters
- **Two-Day River Expedition** - Multi-day adventure with camping
- **Sunset Rapids Experience** - Evening rafting with sunset views

Each tour has 30 days of available schedules with varying time slots and capacity.

## 🗄️ Database Models

- **Category**: Tour categories (White Water, Family, Extreme, Multi-Day)
- **Tour**: Tour information, pricing, and details
- **TourSchedule**: Available dates, times, and capacity
- **Booking**: Customer reservations and participant details
- **Review**: Customer feedback and ratings
- **FAQ**: Frequently asked questions

## 🔧 Configuration

### MySQL Setup (Optional)

Update `backend/settings.py` for MySQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'edmy_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

## 📖 Documentation

- **API Documentation**: [RAFTING_API.md](RAFTING_API.md)
- **Complete Backend Guide**: [EXPLICACION_COMPLETA_BACKEND.txt](EXPLICACION_COMPLETA_BACKEND.txt) (Spanish)

## 🧪 Testing

Test the API using tools like:
- **Postman**: Import the provided collection
- **curl**: Use the examples above
- **Browser**: Visit the endpoints directly

## 🚀 Deployment

This API is ready for deployment on platforms like:
- **Heroku**
- **DigitalOcean**
- **AWS**
- **Railway**

Make sure to:
1. Set environment variables for database
2. Configure static files serving
3. Update `ALLOWED_HOSTS` in settings
4. Use a production WSGI server

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 📧 Contact

- **Project**: Edmy Tourism Platform
- **API Version**: v1.0
- **Maintained by**: Tourism Development Team

---

Built with ❤️ using Django and Django REST Framework