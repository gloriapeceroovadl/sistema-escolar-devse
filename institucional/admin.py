from django.contrib import admin
from .models import Sede, Maestro, Grupo, Alumno

@admin.register(Sede)
class SedeAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cuenta_bancaria')

@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'sede', 'maestro_en_cargo')
    list_filter = ('sede',) 

@admin.register(Alumno)
class AlumnoAdmin(admin.ModelAdmin):
    list_display = ('user', 'grupo', 'adeudo_pendiente')
    list_filter = ('grupo__sede', 'grupo') 
    search_fields = ('user__first_name', 'user__last_name')
    
@admin.register(Maestro)
class MaestroAdmin(admin.ModelAdmin):
    list_display = ('user', 'sede')