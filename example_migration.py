# EJEMPLO: Cómo se vería una migración para agregar campos nuevos

# 1. Primero modificarías tours/models.py agregando:
"""
class Tour(models.Model):
    # ... campos existentes ...
    
    # Nuevos campos
    video_url = models.URLField(blank=True, null=True, help_text="URL del video promocional")
    min_age = models.PositiveIntegerField(default=0, help_text="Edad mínima requerida")
    max_group_size = models.PositiveIntegerField(default=20, help_text="Tamaño máximo del grupo")
    equipment_provided = models.JSONField(default=list, blank=True, help_text="Lista de equipamiento proporcionado")
    safety_level = models.CharField(
        max_length=20, 
        choices=[
            ('low', 'Low Risk'),
            ('medium', 'Medium Risk'), 
            ('high', 'High Risk')
        ],
        default='medium'
    )
"""

# 2. Ejecutar: python manage.py makemigrations
# 3. Ejecutar: python manage.py migrate

# 4. Actualizar serializers.py:
"""
class TourListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tour
        fields = [
            # ... campos existentes ...
            'video_url', 'min_age', 'max_group_size', 
            'equipment_provided', 'safety_level'
        ]

class TourDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tour
        fields = '__all__'  # O específicamente incluir los nuevos campos
"""

# 5. Los endpoints automáticamente mostrarían:
"""
GET /api/v1/rafting/tours/ 
Respuesta incluiría:
{
    "tours": [
        {
            "id": 6,
            "title": "Beginner Rapids Adventure",
            "video_url": "https://youtube.com/watch?v=example",
            "min_age": 12,
            "max_group_size": 8,
            "equipment_provided": ["helmet", "life_jacket", "wetsuit"],
            "safety_level": "medium",
            // ... otros campos
        }
    ]
}
"""

# 6. Para filtrar por nuevos campos en las vistas:
"""
# En rafting_views.py podrías agregar:
def available_tours(request):
    min_age = request.query_params.get('min_age')
    safety_level = request.query_params.get('safety_level')
    
    tours = Tour.objects.filter(is_active=True)
    
    if min_age:
        tours = tours.filter(min_age__lte=min_age)
    
    if safety_level:
        tours = tours.filter(safety_level=safety_level)
    
    # ... resto del código
"""