from django.shortcuts import render
from .models import Categoria, Experiencia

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