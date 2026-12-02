from django.shortcuts import render, get_object_or_404
from .models import Categoria, Experiencia
from experiencia import API_control
from rest_framework import viewsets, permissions
from .serializer import ExperienciaSerializer

# Create your views here.
def inicio_view(request): #index.html
    return render(request, "experiencia/index.html")

def catalogo_view(request): 
    experiencias = Experiencia.objects.filter(publicada=True) #Datos de experiencias que esten publicadas
    categorias = Categoria.objects.all()    #Datos de Categoria
    contexto = {    
        "experiencias": experiencias,
        "categorias": categorias,
    }
    return render(request, "experiencia/catalogo.html", contexto) #Se muestra en catalogo.html, contexto son los datos que se usaran en el html

def detalle_view(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True)
    contexto = {
        "experiencia": experiencia,
        "data": API_control.obtener_pronostico(experiencia)
    }
    return render(request, "experiencia/detalle.html", contexto)

class ExperienciaViewSet(viewsets.ReadOnlyModelViewSet):  # ReadOnlyModeViewSet, para que herede la configuración de solo lectura.
    serializer_class = ExperienciaSerializer              # Serializador para las instancia de Experiencia.
    permission_classes = [permissions.AllowAny]           # Indica que cualquier usuario puede usar la API sin necesidad de token ni email.
    http_method_names = ["get"]                           # Límita los HTTP utilizables, solo get en este caso.
    
    def get_queryset(self):                               # Django REST utiliza este método para obtener los datos.
        # Se inicializa queryset, se filtra para las Exppericnias publicadas, que correspondan a categoría y ordenada por nombre.
        queryset = Experiencia.objects.filter(publicada = True).select_related("categoria").order_by("nombre")
        
        # Para obtener la categoría si se elige el filtro.
        categoria_param = self.request.query_params.get("categoria")
        
        # Comprueba que se haya escrito un filtro, si no, se lo salta.
        if categoria_param:
            # Filtra según el nombre de la categoría ignorando entre mayúsculas y minúsculas.
            queryset = queryset.filter(categoria__nombre__iexact=categoria_param.strip())
        
        return queryset
    