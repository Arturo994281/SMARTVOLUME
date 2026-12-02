from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import GRUPOS


def _rango(minimo, maximo):
    return forms.NumberInput(attrs={'type': 'range', 'min': minimo, 'max': maximo,
                                    'step': 1, 'class': 'form-range'})


class EvaluacionForm(forms.Form):
    grupo_muscular = forms.ChoiceField(
        label='Grupo muscular', choices=GRUPOS,
        widget=forms.Select(attrs={'class': 'form-select dark-input'}))
    fatiga = forms.IntegerField(label='Fatiga muscular', min_value=0, max_value=10,
                                initial=5, widget=_rango(0, 10))
    recuperacion = forms.IntegerField(label='Recuperaci\u00f3n muscular', min_value=0, max_value=10,
                                      initial=5, widget=_rango(0, 10))
    intensidad = forms.IntegerField(label='Intensidad del entrenamiento', min_value=1, max_value=10,
                                    initial=5, widget=_rango(1, 10))


class RegistroForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        textos = {'username': 'Usuario', 'password1': 'Contrase\u00f1a',
                  'password2': 'Confirmar contrase\u00f1a'}
        for nombre, texto in textos.items():
            self.fields[nombre].widget.attrs['placeholder'] = texto
