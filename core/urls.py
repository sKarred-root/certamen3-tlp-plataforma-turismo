"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from experiencia import views 
from django.contrib.auth import views as auth_views 
from rest_framework.routers import DefaultRouter
from experiencia.views import ExperienciaViewSet

router = DefaultRouter()
router.register(
    r"experiencias",
    ExperienciaViewSet,
    basename="experiencia"
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.inicio_view, name="index"),                          #Inicio
    path("experiencias/", views.catalogo_view, name="catalogo"),        #Catalogo
    path("experiencias/<int:pk>/", views.detalle_view, name="detalle"), #Detalle
    path("reservas/", views.reservas_view, name="reservas"),            # Mostrar las reservas del cliente autenticado
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva_view, name="cancelar_reserva"),                      #Procesa la cancelación de una reserva específica por su id
    path("iniciar-sesion/", auth_views.LoginView.as_view(template_name="experiencia/login.html"),name="login",),    #Formulario de inicio de sesión usando login.html
    path("cerrar-sesion/", auth_views.LogoutView.as_view(), name="logout"),                                         #cierra la sesión activa del usuario
    
    path("api/", include(router.urls), name="servicio"),                                  #API
]
