from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('login/', views.login, name='login'),
    path('registro/', views.registro, name='registro'),
    path('salir/', views.salir, name='salir'),
    path('panel/', views.panel, name='panel'),
    path('evaluar/', views.evaluar, name='evaluar'),
    path('resultado/<int:pk>/', views.resultado, name='resultado'),
    path('historial/', views.historial, name='historial'),
    path('aprende/', views.educacion, name='educacion'),
]
