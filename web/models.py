from django.conf import settings
from django.db import models

GRUPOS = [
    ('Pecho', 'Pecho'),
    ('Espalda', 'Espalda'),
    ('Hombros', 'Hombros'),
    ('B\u00edceps', 'B\u00edceps'),
    ('Tr\u00edceps', 'Tr\u00edceps'),
    ('Cu\u00e1driceps', 'Cu\u00e1driceps'),
    ('Isquiotibiales', 'Isquiotibiales'),
    ('Gl\u00fateos', 'Gl\u00fateos'),
    ('Pantorrillas', 'Pantorrillas'),
    ('Abdomen', 'Abdomen'),
]


class Evaluacion(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='evaluaciones')
    grupo_muscular = models.CharField(max_length=30, choices=GRUPOS)
    fatiga = models.PositiveSmallIntegerField()
    recuperacion = models.PositiveSmallIntegerField()
    intensidad = models.PositiveSmallIntegerField()
    series_recomendadas = models.PositiveSmallIntegerField()
    categoria = models.CharField(max_length=20)
    explicacion = models.TextField()
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return '%s - %s (%s series)' % (self.usuario, self.grupo_muscular, self.series_recomendadas)
