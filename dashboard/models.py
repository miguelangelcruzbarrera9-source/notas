from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator




class Estudiante(models.Model):
    
    GRADOS = [
        ('1', 'Grado 1'),
        ('2', 'Grado 2'),
    ]

    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    identificacion = models.CharField(max_length=20, unique=True)
    grado = models.CharField(max_length=10)
    grupo = models.CharField(max_length=5)

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"

class Materia(models.Model):
        
    GRADOS = [
        ('1', 'Grado 1'),
        ('2', 'Grado 2'),
    ]

    nombre = models.CharField(max_length=100)
    grado = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.nombre} - Grado {self.grado}"


class Calificacion(models.Model):
     estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
     materia = models.ForeignKey(Materia, on_delete=models.CASCADE)
     periodo = models.CharField(max_length=10)
     concepto = models.CharField(max_length=150, blank=True, default="")
     nota = models.DecimalField(max_digits=3, decimal_places=1)

     def __str__(self):
        return f"{self.estudiante} - {self.materia} (P{self.periodo}): {self.nota}"