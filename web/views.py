from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EvaluacionForm, RegistroForm
from .fuzzy import recomendar, SERIES_MIN, SERIES_MAX
from .models import Evaluacion


def inicio(request):
    return render(request, 'web/index.html')


def login(request):
    if request.user.is_authenticated:
        return redirect('panel')

    error = None
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        password = request.POST.get('password')
        user = authenticate(request, username=usuario, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('panel')
        error = 'Usuario o contrase\u00f1a incorrectos.'

    return render(request, 'web/login.html', {'error': error})


def registro(request):
    if request.user.is_authenticated:
        return redirect('panel')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('panel')
    else:
        form = RegistroForm()
    return render(request, 'web/registro.html', {'form': form})


def salir(request):
    auth_logout(request)
    return redirect('login')


@login_required
def panel(request):
    evaluaciones = request.user.evaluaciones.all()
    contexto = {
        'total': evaluaciones.count(),
        'ultima': evaluaciones.first(),
    }
    return render(request, 'web/panel.html', contexto)


@login_required
def evaluar(request):
    if request.method == 'POST':
        form = EvaluacionForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            series, cat, explicacion = recomendar(d['fatiga'], d['recuperacion'])
            ev = Evaluacion.objects.create(
                usuario=request.user,
                grupo_muscular=d['grupo_muscular'],
                fatiga=d['fatiga'],
                recuperacion=d['recuperacion'],
                intensidad=d['intensidad'],
                series_recomendadas=series,
                categoria=cat,
                explicacion=explicacion,
            )
            return redirect('resultado', pk=ev.pk)
    else:
        inicial = {}
        editar = request.GET.get('editar')
        if editar and editar.isdigit():
            previa = get_object_or_404(Evaluacion, pk=editar, usuario=request.user)
            inicial = {
                'grupo_muscular': previa.grupo_muscular,
                'fatiga': previa.fatiga,
                'recuperacion': previa.recuperacion,
                'intensidad': previa.intensidad,
            }
        form = EvaluacionForm(initial=inicial)
    return render(request, 'web/evaluar.html', {'form': form})


@login_required
def resultado(request, pk):
    ev = get_object_or_404(Evaluacion, pk=pk, usuario=request.user)
    porcentaje = round((ev.series_recomendadas - SERIES_MIN) / (SERIES_MAX - SERIES_MIN) * 100)
    return render(request, 'web/resultado.html', {'ev': ev, 'porcentaje': porcentaje})


@login_required
def historial(request):
    paginador = Paginator(request.user.evaluaciones.all(), 5)
    pagina = paginador.get_page(request.GET.get('page'))
    return render(request, 'web/historial.html', {'pagina': pagina})


@login_required
def educacion(request):
    return render(request, 'web/educacion.html')
