from django.shortcuts import render, get_object_or_404, redirect
from .models import Categoria, Experiencia, Reserva
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from experiencia import API_control
from rest_framework import viewsets, permissions
from .serializer import ExperienciaSerializer

# Create your views here.
def inicio_view(request): #index.html
    experiencias = Experiencia.objects.filter(
        publicada = True,
        fecha__gt=timezone.now()
    ).order_by("fecha")[:4] #Datos de experiencias que esten publicadas y que sean futuras, ordenadas por fecha y limitadas a 3

    contexto = {
        "experiencias": experiencias,
    }

    return render(request, "experiencia/index.html", contexto)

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
    
    if request.method == "POST":                #Procesa el envío del formulario de reserva cuando llega una petición POST
        if not request.user.is_authenticated:   #No se puede reservar si el usuario no ha iniciado sesión
            messages.error(request, "Inicie sesion para realizar reserva.")
            return redirect("detalle", pk=experiencia.pk)
        
        if not experiencia.es_futura:       #No se puede reservar si la experiencia ya pasó
            messages.error(request, "No se pueden reservar en experiencias expiradas")
            return redirect("detalle", pk=experiencia.pk)
        
        valor = request.POST.get("cantidad_participantes", "")
        
        if not valor.isdigit():
            messages.error(request, "Ingresa una cantidad válida de participantes.")
            return redirect("detalle", pk=experiencia.pk)
        
        cantidad = int(valor)
        
        if cantidad <= 0:
            messages.error(request, "La cantidad de participantes debe ser mayor que cero")
        elif cantidad > experiencia.cupos_disponibles:
            messages.error(request, f"No hay suficientes cupos. Disponibles: {experiencia.cupos_disponibles}.",)
    
        else:
            costo_total = experiencia.precio_por_persona * cantidad
            Reserva.objects.create(
                cliente=request.user,
                experiencia=experiencia,
                cantidad_participantes=cantidad,
                costo_total=costo_total,
            )
            messages.success(request, "Reserva realizada con éxito")
            return redirect("reservas")
        
    contexto = {
        "experiencia": experiencia,
        "data": API_control.obtener_pronostico(experiencia)
    }
    return render(request, "experiencia/detalle.html", contexto)

@login_required
def reservas_view(request):
    reservas = Reserva.objects.filter(cliente=request.user)
    return render(request, "experiencia/reservas.html", {"reservas": reservas})

@login_required
def cancelar_reserva_view(request, pk):
    if request.method == "POST":
        reserva = get_object_or_404(Reserva, pk=pk, cliente=request.user)
        if not reserva.cancelada:
            reserva.cancelada = True
            reserva.save()
            messages.success(request, "Reserva cancelada")
    return redirect("reservas")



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
    