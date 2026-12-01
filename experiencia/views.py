from django.shortcuts import render, get_object_or_404
from .models import Categoria, Experiencia
from experiencia import API_control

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