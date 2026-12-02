from django.contrib import admin

from .models import Evaluacion


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'grupo_muscular', 'fatiga', 'recuperacion', 'series_recomendadas', 'creado')
    list_filter = ('grupo_muscular', 'categoria')
