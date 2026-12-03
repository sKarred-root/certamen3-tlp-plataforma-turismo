from django.db import models
from django.conf import settings
from django.utils import timezone
from django.db.models import Sum

# Create your models here.
class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique = True, primary_key=True) #"unique" impide que hayan 2 categorias con el mismo nombre exacto
    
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
        
    categorias = models.ManyToManyField(Categoria, related_name="experiencias", blank=True)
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
    def es_muy_futura(self):
        return (self.fecha - timezone.now()).days > 14
    
    #Verificar cupos disponibles
    @property
    def cupos_disponibles(self):
        ocupados = (self.reservas.filter(cancelada=False).aggregate(        #Cantidad de cupos tomados, busca en Reservas cuales no estan canceladas
                    total=Sum("cantidad_participantes")                     #le pide a la base de datos que sume el campo cantidad_participantes de esas reservas filtradas 
                    )["total"] or 0)                                        # Guarda la suma bajo la clave "total" (extrae el valor numerico) y devuelve un diccionario. "or 0:" si el resultado anterior fue None lo reemplaza por 0
        
        disponibles = self.capacidad_max - ocupados             #Resta los cupos ocupados a la capacidad máxima de la experiencia para obtener los cupos libres
        return disponibles if disponibles > 0 else 0            #Devuelve disponibles si es mayor que cero, si por algún motivo da negativo o cero devuelve 0 para nunca mostrar cupos negativos.
        
class Reserva(models.Model):
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL,                   #Apunta al modelo de usuario activo
                                on_delete=models.CASCADE,                   #Si se elimina ese usuario en el Admin, también se eliminan sus reservas.
                                related_name="reservas")                    #Permite acceder desde un usuario a sus reservas usando usuario.reservas.all()
    experiencia = models.ForeignKey(Experiencia, 
                                    on_delete=models.CASCADE,       #Si se borra la experiencia, se borran las reservas asociadas a ella.
                                    related_name="reservas")        #Permite hacer experiencia.reservas.all() o self.reservas.filter() desde la experiencia.
    
    cantidad_participantes = models.PositiveIntegerField()
    costo_total = models.PositiveIntegerField()
    cancelada = models.BooleanField(default=False)              #Indica si la reserva fue cancelada (True) o sigue activa (False), por defecto nace activa (False).
    fecha_reserva = models.DateTimeField(auto_now_add=True)     #Guarda automáticamente la fecha y hora exacta en que se crea la reserva
    
    #Ordena las reservas de la más reciente a la más antigua por defecto
    class Meta:
        ordering = ["-fecha_reserva"]
    
    #Define cómo se muestra cada reserva como texto
    def __str__(self):
        estado = "Cancelada" if self.cancelada else "Activa"                        #Elige el texto "Cancelada" si self.cancelada es True, o "Activa" si es False
        return f"{self.cliente.username} - {self.experiencia.nombre} ({estado})"    #Texto final con el nombre de usuario del cliente, el nombre de la experiencia y su estado entre parentesis