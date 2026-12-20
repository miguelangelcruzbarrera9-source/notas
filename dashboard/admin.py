from django.contrib import admin
from .models import Estudiante, Materia, Calificacion

# Register your models here.

@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ('identificacion', 'nombres', 'apellidos', 'grado', 'grupo')
    search_fields = ('identificacion', 'nombres', 'apellidos')
    list_filter = ('grado', 'grupo')

@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'grado')
    list_filter = ('grado',)

@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ('estudiante', 'materia', 'periodo', 'concepto', 'nota')
    list_filter = ('periodo', 'materia')
    search_fields = ('estudiante__nombres', 'estudiante__apellidos')
