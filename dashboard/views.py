from decimal import Decimal, InvalidOperation

from django.shortcuts import render
from django.core.exceptions import ValidationError
from django.db.models import Avg

from .models import Estudiante, Materia, Calificacion


def login_view(request):
    return render(request, "login.html")


def dashboard_view(request):
    return render(request, "dashboard.html")


def estudiantes_view(request):
    return render(request, "estudiantes.html")


def grados_materias_view(request):
    return render(request, "grados_materias.html")


def calificaciones_view(request):

    grado = request.POST.get("grado") or request.GET.get("grado", "1")
    grupo = request.POST.get("grupo") or request.GET.get("grupo", "")
    materia_id = request.POST.get("materia") or request.GET.get("materia", "")
    periodo = request.POST.get("periodo") or request.GET.get("periodo", "1")

    # Validar grado y periodo
    grados_validos = [valor for valor, nombre in Estudiante.GRADOS]
    periodos_validos = [valor for valor, nombre in Calificacion.PERIODOS]

    if grado not in grados_validos:
        grado = "1"

    if periodo not in periodos_validos:
        periodo = "1"

    # Consultar grupos disponibles
    grupos = list(
        Estudiante.objects.filter(grado=grado)
        .order_by("grupo")
        .values_list("grupo", flat=True)
        .distinct()
    )

    if grupo not in grupos:
        grupo = grupos[0] if grupos else ""

    # Consultar materias
    materias = Materia.objects.filter(grado=grado).order_by("nombre")

    materia = (
        materias.filter(id=materia_id).first()
        if materia_id
        else None
    )

    if materia is None and materias.exists():
        materia = materias.first()
        materia_id = str(materia.id)

    # Consultar estudiantes
    estudiantes = Estudiante.objects.filter(
        grado=grado,
        grupo=grupo
    ).order_by("apellidos", "nombres")

    mensaje = ""
    error = ""

    # Guardar calificaciones
    if request.method == "POST":

        if materia is None:
            error = "Primero debes registrar y seleccionar una materia."

        else:
            guardadas = 0
            errores = []

            for estudiante in estudiantes:

                concepto = request.POST.get(
                    f"concepto_{estudiante.id}", ""
                ).strip()

                nota_texto = request.POST.get(
                    f"nota_{estudiante.id}", ""
                ).strip()

                if not concepto and not nota_texto:
                    continue

                if not concepto or not nota_texto:
                    errores.append(
                        f"Completa el concepto y la nota de {estudiante}."
                    )
                    continue

                try:
                    nota = Decimal(nota_texto)

                    if not nota.is_finite():
                        raise InvalidOperation

                except InvalidOperation:
                    errores.append(
                        f"La nota de {estudiante} no es válida."
                    )
                    continue

                if nota < 0 or nota > 5:
                    errores.append(
                        f"La nota de {estudiante} debe estar entre 0 y 5."
                    )
                    continue

                # Buscar una nota existente para actualizarla
                calificacion = Calificacion.objects.filter(
                    estudiante=estudiante,
                    materia=materia,
                    periodo=periodo,
                    concepto=concepto
                ).first()

                if calificacion:
                    calificacion.nota = nota
                else:
                    calificacion = Calificacion(
                        estudiante=estudiante,
                        materia=materia,
                        periodo=periodo,
                        concepto=concepto,
                        nota=nota
                    )

                try:
                    calificacion.full_clean()
                    calificacion.save()
                    guardadas += 1

                except ValidationError:
                    errores.append(
                        f"No se pudo guardar la nota de {estudiante}."
                    )

            if guardadas:
                mensaje = (
                    f"Se guardaron o actualizaron "
                    f"{guardadas} calificaciones."
                )

            if errores:
                error = " ".join(errores)

    # Calcular promedios y consultar historial
    for estudiante in estudiantes:

        historial = Calificacion.objects.filter(
            estudiante=estudiante,
            materia=materia,
            periodo=periodo
        ).order_by("fecha_registro")

        estudiante.historial = historial

        estudiante.promedio = historial.aggregate(
            promedio=Avg("nota")
        )["promedio"]

        if estudiante.promedio is None:
            estudiante.estado = "Sin notas"

        elif estudiante.promedio >= Decimal("3.0"):
            estudiante.estado = "Aprobado"

        else:
            estudiante.estado = "Reprobado"

    context = {
        "grados": Estudiante.GRADOS,
        "grupos": grupos,
        "materias": materias,
        "periodos": Calificacion.PERIODOS,
        "estudiantes": estudiantes,
        "materia_seleccionada": str(materia_id),
        "grado_seleccionado": grado,
        "grupo_seleccionado": grupo,
        "periodo_seleccionado": periodo,
        "mensaje": mensaje,
        "error": error,
    }

    return render(request, "calificaciones.html", context)


def analisis_view(request):
    return render(request, "analisis.html")


def boletin_view(request):
    return render(request, "boletin.html")