# CERTAMEN 3 EIN082B - Plataforma Turismo
### Integrantes:  
- Kate Drolett (sKarred-root)  
- Monserrat Lopez (Moonbat-cave)  
- Florencia Salgado (fsalgado-143)  

## INSTRUCCIONES DE INSTALACIÓN
### 1. Descargar o clonar repositorio
### 2. Crear o activar entorno virtual
```bash
python -m .venv venv
.venv\Scripts\activate
```
### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```
### 4. Aplicar migraciones
- Aplicar migraciones a la base de datos:
```bash
python manage.py migrate
```
- Crear un superusuario (administrador):
```bash
python manage.py createsuperuser
```
### 5. Ejecutar servidor
```bash
python manage.py runserver
```
___
# Documentación API Django REST Framework
## Instalación de Django REST Framework  
### Endpoint  
http://127.0.0.1:8000/api/experiencias/
### Hay un único parámetro que recibe nuestra, por la aplicación del filtro por categoría. El formato del parámetro debe ser el siguiente:
``` python
parámetros = {
    "categoria" : "categoriaAElección"
    }
```
### Solo se permite el uso del método get() ya que la API es únicamente de lectura. La API también es pública, no requiere de autenticación ni token.  
### A continuación se muestran un par de pruebas de que la API funciona:  
<img width="1677" height="862" alt="image" src="https://github.com/user-attachments/assets/7aecd15d-66a1-47a2-aef7-b3f23548d869" />
<img width="1773" height="997" alt="image" src="https://github.com/user-attachments/assets/e33bfedf-273d-4fc9-bb3f-049d098fe227" />
Si no se entregan parámetros se obtiene todo el listado de experiencias
