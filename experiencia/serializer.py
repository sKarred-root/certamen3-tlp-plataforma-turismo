from rest_framework import serializers
from .models import Experiencia

# Serializador: Componenten de software que transforma datos en memoria a un formato portátil
#               para almacenarlo o transmitirlo. Necesario para crear una API ya que necesitamos
#               transmitir datos que tengamoss guardados a otros dispositivos con otros lenguajes.

class ExperienciaSerializer(serializers.ModelSerializer):
    categorias = serializers.SlugRelatedField(slug_field="nombre", many=True, read_only=True)
    class Meta:                           # Se configura "la tabla".
        model = Experiencia               # El modelo es Experiencia.
        fields = ["nombre",                # Todas las características que queremos mostrar.
                 "ubicacion",
                 "descripcion",
                 "fecha",
                 "precio_por_persona",
                 "capacidad_max",
                 "latitud",
                 "longitud",
                 "duracion_horas",
                 "categorias"]
    
