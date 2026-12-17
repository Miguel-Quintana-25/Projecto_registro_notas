from django.shortcuts import render

def login_view(request):
    return render(request, "login.html")

def dashboard_view(request):
    return render(request, "dashboard.html")

def estudiantes_view(request):
    return render(request, "estudiantes.html")

def grados_materias_view(request):
    return render(request, "grados_materias.html")

def calificaciones_view(request):
    return render(request, "calificaciones.html")

def analisis_view(request):
    return render(request, "analisis.html")

def boletin_view(request):
    return render(request, "boletin.html")
