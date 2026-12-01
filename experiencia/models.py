from django.db import models
from django.utils import timezone

# Create your models here.
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique = True) #"unique" impide que hayan 2 categorias con el mismo nombre exacto
    
    #Al consultar tabla los resultados se mostraran en orden alfabetico
    class Meta:
        ordering = ["nombre"]
    
    #Mostrar nombre de la categoria desde Django Admin
    def __str__(self):
        return self.nombre
    
class Experiencia(models.Model):
    nombre = models.CharField(max_length = 100)
    ubicacion = models.CharField(max_length = 100)
    descripcion = models.TextField()
    fecha = models.DateTimeField() 
    precio_por_persona = models.PositiveIntegerField()
    capacidad_max = models.PositiveIntegerField()
    
    latitud = models.DecimalField(max_digits=9, decimal_places=6)   #Horizontal, que tan arriba o abajo queda el punto
    longitud = models.DecimalField(max_digits=9, decimal_places=6)  #Vertical, que tan a la izquiera o derecha queda el punto
        #max_digits=9 ->total máximo de dígitos del número
        #decimal_places=6 -> Siempre 6 decimales
        
    duracion_horas = models.PositiveIntegerField(help_text="Duración aproximada en horas")
        #help_text ->agrega un texto orientativo en formularios y en Admin
        
    imagen = models.URLField(blank=True, null=True) 
        #blank=True ->permite dejar el campo vacío en formularios y en el panel de Django Admin
        #null=True ->permite guardar NULL en la base de datos cuando no se ingresa ninguna URL
        
    publicada = models.BooleanField(default = False) 
        #default = False -> la experiencia nueva parte sin publicar hasta que se active
        
    categorias = models.ManyToManyField(Categoria, related_name="experiencias", blank=True, help_text="MANTENER PRESIONADO CTRL PARA SELECCIONAR/") 
        #related_name="experiencias" ->permite consultar desde una categoría sus experiencias asociadas
        #blank=True ->permite crear una experiencia sin asignarle categorías todavía
    
    # CharField: Campo para cadenas de texto cortas
    # TextField: Campo para texto extenso sin un límite corto fijo de caracteres
    # DecimalFiel: Campo numérico para decimales exactos
    # URLField: Campo para guardar url para imagen
    # DateTimeField: Guarda una fecha y hora combinadas
    # PositiveIntegerField: Campo para números enteros positivos o cero, no admite valores negativos.
    # BooleanField: Guarda un valor lógico verdadero o falso. 
    # ManyToManyField: Define una relación de muchos a muchos entre Experiencia y Categoria
     
    
    #Al consultar tabla los resultados se mostraran por orden de fecha
    class Meta:
        ordering = ["fecha"]
    
    #Mostrar nombre de la Experiencia desde Django Admin
    def __str__(self):
        return self.nombre
    
    #Verificar si es una experiencia futuro y no pasada
    @property
    def es_futura(self):
        return self.fecha > timezone.now()