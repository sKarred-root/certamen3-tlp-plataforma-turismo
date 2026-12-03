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
