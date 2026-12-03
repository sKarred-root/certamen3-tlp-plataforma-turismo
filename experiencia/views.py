
from django.shortcuts import render, get_object_or_404, redirect
from .models import Categoria, Experiencia, Reserva
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from experiencia import API_control
from requests.exceptions import RequestException

from rest_framework import viewsets, permissions
from .serializer import ExperienciaSerializer


# Create your views here.
def inicio_view(request):  # index.html
    experiencias = Experiencia.objects.filter(
        publicada=True,
        fecha__gt=timezone.now()
    ).order_by("fecha")[:4]

    contexto = {
        "experiencias": experiencias,
    }

    return render(request, "experiencia/index.html", contexto)


from datetime import datetime
from django.shortcuts import render
from .models import Categoria, Experiencia


def catalogo_view(request):
    categorias = Categoria.objects.all()

    categoria_filtro = request.GET.get("categoria", "").strip()
    fecha_filtro = request.GET.get("fecha", "").strip()
    duracion_filtro = request.GET.get("duracion", "").strip()

    experiencias = (
        Experiencia.objects.filter(publicada=True)
        .prefetch_related("categorias")
        .order_by("id")
    )

    if categoria_filtro:
        experiencias = experiencias.filter(
            categorias__nombre__iexact=categoria_filtro
        ).distinct()

    if fecha_filtro:
        try:
            fecha_obj = datetime.strptime(fecha_filtro, "%Y-%m-%d").date()
            experiencias = experiencias.filter(fecha__date=fecha_obj)
        except ValueError:
            pass

    if duracion_filtro:
        try:
            horas_max = int(duracion_filtro)
            if horas_max > 0:
                experiencias = experiencias.filter(duracion_horas__lte=horas_max)
        except ValueError:
            pass

    contexto = {
        "experiencias": experiencias,
        "categorias": categorias,
        "categoria_actual": categoria_filtro,
        "fecha_actual": fecha_filtro,
        "duracion_actual": duracion_filtro,
    }
    return render(request, "experiencia/catalogo.html", contexto)


def detalle_view(request, pk):
    experiencia = get_object_or_404(
        Experiencia,
        pk=pk,
        publicada=True
    )

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Inicie sesion para realizar reserva.")
            return redirect("detalle", pk=experiencia.pk)

        if not experiencia.es_futura:
            messages.error(
                request,
                "No se pueden reservar en experiencias expiradas"
            )
            return redirect("detalle", pk=experiencia.pk)

        valor = request.POST.get("cantidad_participantes", "")

        if not valor.isdigit():
            messages.error(
                request,
                "Ingresa una cantidad válida de participantes."
            )
            return redirect("detalle", pk=experiencia.pk)

        cantidad = int(valor)

        if cantidad <= 0:
            messages.error(
                request,
                "La cantidad de participantes debe ser mayor que cero"
            )
        elif cantidad > experiencia.cupos_disponibles:
            messages.error(
                request,
                f"No hay suficientes cupos. Disponibles: {experiencia.cupos_disponibles}."
            )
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

    # Obtener el pronóstico del clima desde la API
    pronostico = []
    error_clima = False

    try:
        pronostico = API_control.obtener_pronostico(experiencia)

    except RequestException:
        # La página puede seguir funcionando si la API no responde
        error_clima = True

    # Fecha de la experiencia en la zona horaria local
    fecha_experiencia = timezone.localtime(
        experiencia.fecha
    ).date()

    contexto = {
        "experiencia": experiencia,
        "pronostico": pronostico,
        "fecha_experiencia": fecha_experiencia,
        "error_clima": error_clima,
    }

    return render(request, "experiencia/detalle.html", contexto)


@login_required
def reservas_view(request):
    reservas = Reserva.objects.filter(cliente=request.user)
    return render(
        request,
        "experiencia/reservas.html",
        {"reservas": reservas}
    )


@login_required
def cancelar_reserva_view(request, pk):
    if request.method == "POST":
        reserva = get_object_or_404(
            Reserva,
            pk=pk,
            cliente=request.user
        )

        if not reserva.cancelada:
            reserva.cancelada = True
            reserva.save()
            messages.success(request, "Reserva cancelada")

    return redirect("reservas")


class ExperienciaViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ExperienciaSerializer
    permission_classes = [permissions.AllowAny]
    http_method_names = ["get"]

    def get_queryset(self):
        queryset = Experiencia.objects.filter(
            publicada=True
        ).prefetch_related("categorias").order_by("nombre")

        categoria_param = self.request.query_params.get("categoria")

        if categoria_param:
            queryset = queryset.filter(
                categorias__nombre__iexact=categoria_param.strip()
            ).distinct()

        return queryset
