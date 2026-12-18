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
    grado = models.CharField(max_length=1, choices=GRADOS)
    grupo = models.CharField(max_length=5)

    def __str__(self):
        return self.nombres + " " + self.apellidos


class Materia(models.Model):

    GRADOS = [
        ('1', 'Grado 1'),
        ('2', 'Grado 2'),
    ]

    nombre = models.CharField(max_length=100)
    grado = models.CharField(max_length=1, choices=GRADOS)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['nombre', 'grado'],
                name='materia_unica_por_grado'
            )
        ]

    def __str__(self):
        return self.nombre


class Calificacion(models.Model):

    PERIODOS = [
        ('1', 'Periodo 1'),
        ('2', 'Periodo 2'),
    ]

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE
    )

    materia = models.ForeignKey(
        Materia,
        on_delete=models.CASCADE
    )

    periodo = models.CharField(max_length=1, choices=PERIODOS)
    concepto = models.CharField(max_length=100)

    nota = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(5)
        ]
    )

    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['estudiante', 'materia', 'periodo', 'concepto'],
                name='calificacion_unica_por_concepto'
            )
        ]

    def __str__(self):
        return f"{self.estudiante} - {self.materia} - {self.nota}"