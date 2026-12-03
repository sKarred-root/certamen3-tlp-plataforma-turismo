from django.shortcuts import render, get_object_or_404, redirect    #get_object_or_404: busca un registro en la base de datos si no existe, muestra error 404, redirect: envía al usuario a otra URL
from .models import Categoria, Experiencia, Reserva                     
from django.contrib import messages                                 #guarda avisos temporales de éxito o error
from django.contrib.auth.decorators import login_required           #sirve para exigir que el usuario haya iniciado sesion

from experiencia import API_control
from rest_framework import viewsets, permissions
from .serializer import ExperienciaSerializer

# Create your views here.
def inicio_view(request): #index.html
    return render(request, "experiencia/index.html")

def catalogo_view(request): 
    #categoriaSelected = request.GET.get("categoria")
    experiencias = Experiencia.objects.filter(publicada=True)   #Datos de experiencias que esten publicadas
    categorias = Categoria.objects.all()                        #Datos de Categoria
    contexto = {    
        "experiencias": experiencias,
        "categorias": categorias,
    }
    return render(request, "experiencia/catalogo.html", contexto) #Se muestra en catalogo.html, contexto son los datos que se usaran en el html

def detalle_view(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, publicada=True) #Busca la experiencia con ese pk, solo si esta publicada
    
    if request.method == "POST":                #Procesa el envío del formulario de reserva cuando llega una petición POST
        if not request.user.is_authenticated:   #No se puede reservar si el usuario no ha iniciado sesión
            messages.error(request, "Inicie sesion para realizar reserva.")
            return redirect("detalle", pk=experiencia.pk)
        
        if not experiencia.es_futura:       #No se puede reservar si la experiencia ya pasó
            messages.error(request, "No se pueden reservar en experiencias expiradas")
            return redirect("detalle", pk=experiencia.pk)
        
        valor = request.POST.get("cantidad_participantes", "")  #Obtiene la cantidad ingresada y verifica que solo contenga dígitos positivos
        
        if not valor.isdigit():             #Verifica que se ingrese un valor valido (numero entero positivo)
            messages.error(request, "Ingresa una cantidad válida de participantes.")
            return redirect("detalle", pk=experiencia.pk)
        
        cantidad = int(valor)   #Guarda la cantidad de participantes para hacer calculos
        
        if cantidad <= 0:                                #verificar si ingreso uina cantidad valida (mayor o igual a cero)
            messages.error(request, "La cantidad de participantes debe ser mayor que cero")
        elif cantidad > experiencia.cupos_disponibles:   #verificar si ingreso uina cantidad valida (que no sobrepase los cupos)
            messages.error(request, f"No hay suficientes cupos. Disponibles: {experiencia.cupos_disponibles}.",)
    
        else:
            costo_total = experiencia.precio_por_persona * cantidad #sacar el valor total por cantidad de personas
            Reserva.objects.create(     #guarda todo en una nueva fila en la tabla Reserva con el cliente 
                cliente=request.user,
                experiencia=experiencia,
                cantidad_participantes=cantidad,
                costo_total=costo_total,
            )
            messages.success(request, "Reserva realizada con éxito")
            return redirect("reservas")
        
    contexto = {                #muestra la ficha completa de la experiencia, el pronóstico y los mensajes generados
        "experiencia": experiencia,
        "data": API_control.obtener_pronostico(experiencia)
    }
    return render(request, "experiencia/detalle.html", contexto)

@login_required     #exige sesión iniciada para ver la lista de reservas
def reservas_view(request):
    reservas = Reserva.objects.filter(cliente=request.user)  #trae solo las reservas cuyo cliente sea el usuario actualmente autenticado
    return render(request, "experiencia/reservas.html", {"reservas": reservas})

@login_required     #exige sesion iniciada para cancelar reserva
def cancelar_reserva_view(request, pk):
    if request.method == "POST":    #solo procesa la cancelación si viene por POST
        reserva = get_object_or_404(Reserva, pk=pk, cliente=request.user)   #busca la reserva con pk que pertenezca a request.user, si no existe o es de otro usuario error 404.
        if not reserva.cancelada:   #si la reserva no esta cancelada la marca como True (se liberan cupos)
            reserva.cancelada = True
            reserva.save()          #guarda el cambio
            messages.success(request, "Reserva cancelada")  #mensaje de exito
    return redirect("reservas")



class ExperienciaViewSet(viewsets.ReadOnlyModelViewSet):  # ReadOnlyModeViewSet, para que herede la configuración de solo lectura.
    serializer_class = ExperienciaSerializer              # Serializador para las instancia de Experiencia.
    permission_classes = [permissions.AllowAny]           # Indica que cualquier usuario puede usar la API sin necesidad de token ni email.
    http_method_names = ["get"]                           # Límita los HTTP utilizables, solo get en este caso.
    
    def get_queryset(self):                               # Django REST utiliza este método para obtener los datos.
        # Se inicializa queryset, se filtra para las Exppericnias publicadas, que correspondan a categoría y ordenada por nombre.
        queryset = Experiencia.objects.filter(publicada = True).prefetch_related("categorias").order_by("id")
        
        # Para obtener la categoría si se elige el filtro.
        categoria_param = self.request.query_params.get("categoria")
        
        # Comprueba que se haya escrito un filtro, si no, se lo salta.
        if categoria_param:
            # Filtra según el nombre de la categoría ignorando entre mayúsculas y minúsculas.
            queryset = queryset.filter(categorias__nombre__iexact=categoria_param.strip()).distinct()
        
        return queryset
    