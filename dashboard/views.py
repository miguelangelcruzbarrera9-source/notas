from urllib.parse import urlencode

from django.contrib import messages
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Calificacion, Estudiante, Materia



def _limpiar_texto(valor):
    return (
        str(valor or "")
        .replace("Grado", "")
        .replace("grado", "")
        .replace("Periodo", "")
        .replace("periodo", "")
        .strip()
        .lower()
    )


def login_view(request):

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            if usuario.is_active:
                login(request, usuario)
                return redirect("dashboard")
            else:
                messages.error(request, "Tu cuenta está desactivada.")
        else:
            messages.error(
                request,
                "Usuario o contraseña incorrectos."
            )

    return render(request, "login.html")

@login_required(login_url="login")


def dashboard_view(request):
    total_estudiantes = Estudiante.objects.count()

    return render(request, "dashboard.html", {
        "total_estudiantes": total_estudiantes,
    })

@login_required(login_url="login")
def grados_materias_view(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")
        grado = request.POST.get("grado")

        if nombre and grado:
            Materia.objects.create(
                nombre=nombre,
                grado=grado,
            )

        return redirect("grados_materias")

    materias = Materia.objects.all()
    return render(request, "grados_materias.html", {
        "materias": materias,
    })

@login_required(login_url="login")
def calificaciones_view(request):
    if request.method == "POST":
        grado = _limpiar_texto(request.POST.get("grado") or request.GET.get("grado") or "1")
        grupo = (request.POST.get("grupo") or request.GET.get("grupo") or "A").strip()
        materia_id = request.POST.get("materia") or ""
        periodo = _limpiar_texto(request.POST.get("periodo") or request.GET.get("periodo") or "1")

        estudiantes_post = Estudiante.objects.filter(grado=grado, grupo=grupo)
        if materia_id:
            materia = get_object_or_404(Materia, id=materia_id)
            for est in estudiantes_post:
                concepto = request.POST.get(f"concepto_{est.id}", "").strip()
                nota_str = request.POST.get(f"nota_{est.id}", "").strip()
                if nota_str:
                    Calificacion.objects.update_or_create(
                        estudiante=est,
                        materia=materia,
                        periodo=periodo,
                        defaults={"concepto": concepto, "nota": float(nota_str)},
                    )
            messages.success(request, f"Calificaciones guardadas para el Periodo {periodo}.")

        query = urlencode({
            "grado": grado,
            "grupo": grupo,
            "materia": materia_id,
            "periodo": periodo,
        })
        return redirect(f"/calificaciones/?{query}")

    grado = _limpiar_texto(request.GET.get("grado", "1")) or "1"
    grupo = (request.GET.get("grupo", "A") or "A").strip()
    materia_id = request.GET.get("materia", "")
    periodo = _limpiar_texto(request.GET.get("periodo", "1")) or "1"

    materias = Materia.objects.filter(grado=grado)
    if not materia_id and materias.exists():
        materia_id = str(materias.first().id)

    estudiantes = Estudiante.objects.filter(grado=grado, grupo=grupo)

    notas_map = {}
    if materia_id:
        for c in Calificacion.objects.filter(materia_id=materia_id, periodo=periodo):
            notas_map[c.estudiante_id] = c

    filas = []
    for est in estudiantes:
        cal = notas_map.get(est.id)
        nota = float(cal.nota) if cal else None
        filas.append({
            "estudiante": est,
            "concepto": cal.concepto if cal else "",
            "nota": cal.nota if cal else "",
            "aprobado": nota >= 3.0 if nota is not None else None,
        })

    return render(request, "calificaciones.html", {
        "grado": grado,
        "grupo": grupo,
        "materia_id": materia_id,
        "periodo": periodo,
        "materias": materias,
        "filas": filas,
    })

@login_required(login_url="login")
def analisis_view(request):
    calificaciones = Calificacion.objects.select_related("estudiante", "materia")
    total = calificaciones.count()

    prom_g1 = calificaciones.filter(estudiante__grado="1").aggregate(p=Avg("nota"))["p"]
    prom_g2 = calificaciones.filter(estudiante__grado="2").aggregate(p=Avg("nota"))["p"]

    grado1_prom = f"{prom_g1:.2f}" if prom_g1 is not None else "-"
    grado2_prom = f"{prom_g2:.2f}" if prom_g2 is not None else "-"
    grado1_ancho = int((float(prom_g1) / 5) * 100) if prom_g1 is not None else 0
    grado2_ancho = int((float(prom_g2) / 5) * 100) if prom_g2 is not None else 0

    aprobados = calificaciones.filter(nota__gte=3.0).count()
    aprob_pct = int((aprobados / total) * 100) if total > 0 else 0
    reprob_pct = 100 - aprob_pct if total > 0 else 0

    ranking = (
        Estudiante.objects.filter(calificacion__isnull=False)
        .annotate(promedio=Avg("calificacion__nota"))
        .order_by("-promedio")[:5]
    )

    materias_bajas = (
        Materia.objects.filter(calificacion__isnull=False)
        .annotate(promedio=Avg("calificacion__nota"))
        .order_by("promedio")[:5]
    )

    return render(request, "analisis.html", {
        "grado1_prom": grado1_prom,
        "grado2_prom": grado2_prom,
        "grado1_ancho": grado1_ancho,
        "grado2_ancho": grado2_ancho,
        "aprob_pct": aprob_pct,
        "reprob_pct": reprob_pct,
        "ranking": ranking,
        "materias_bajas": materias_bajas,
    })

@login_required(login_url="login")
def boletin_view(request):
    estudiantes = Estudiante.objects.order_by("apellidos", "nombres")
    estudiante_id = request.GET.get("estudiante", "")
    periodo = request.GET.get("periodo", "1")

    if not estudiante_id and estudiantes.exists():
        estudiante_id = str(estudiantes.first().id)

    estudiante = Estudiante.objects.filter(id=estudiante_id).first() if estudiante_id else None

    filas_boletin = []
    promedio_general = None
    aprobado_general = None
    observacion = "Aún no hay calificaciones registradas para este periodo."

    if estudiante:
        grado_est = _limpiar_texto(estudiante.grado)
        periodo_sel = _limpiar_texto(periodo)

        materias = [
            m for m in Materia.objects.order_by("nombre")
            if _limpiar_texto(m.grado) == grado_est
        ]

        calificaciones_est = Calificacion.objects.filter(estudiante=estudiante).select_related("materia")

        cal_por_materia = {}
        for c in calificaciones_est:
            if _limpiar_texto(c.periodo) == periodo_sel:
                cal_por_materia.setdefault(c.materia_id, []).append(c)

        if not materias and cal_por_materia:
            materias = [c.materia for c in calificaciones_est if c.materia_id in cal_por_materia]

        todas_las_notas = []

        for mat in materias:
            notas_mat_objs = cal_por_materia.get(mat.id, [])
            if notas_mat_objs:
                valores = [float(c.nota) for c in notas_mat_objs]
                todas_las_notas.extend(valores)

                prom_mat_num = sum(valores) / len(valores)
                partes = []
                for c in notas_mat_objs:
                    txt = f"{float(c.nota):.1f}"
                    if c.concepto:
                        txt += f" ({c.concepto})"
                    partes.append(txt)

                notas_texto = " · ".join(partes)
                prom_mat = f"{prom_mat_num:.2f}"
                aprobado_mat = prom_mat_num >= 3.0
            else:
                notas_texto = "Sin nota registrada"
                prom_mat = "-"
                aprobado_mat = None

            filas_boletin.append({
                "materia": mat.nombre,
                "notas_texto": notas_texto,
                "promedio": prom_mat,
                "aprobado": aprobado_mat,
            })

        if todas_las_notas:
            prom_gen = sum(todas_las_notas) / len(todas_las_notas)
            promedio_general = f"{prom_gen:.2f}"
            aprobado_general = prom_gen >= 3.0

            if aprobado_general and prom_gen >= 4.0:
                observacion = "Excelente desempeño académico en el periodo, con constancia y cumplimiento en sus actividades."
            elif aprobado_general:
                observacion = "Buen desempeño general en el periodo. Se recomienda mantener el ritmo de estudio."
            else:
                observacion = "Rendimiento por debajo del mínimo esperado (3.0). Se sugiere plan de refuerzo y acompañamiento académico."

    return render(request, "boletin.html", {
        "estudiantes": estudiantes,
        "estudiante_id": str(estudiante_id),
        "periodo": periodo,
        "estudiante": estudiante,
        "filas_boletin": filas_boletin,
        "promedio_general": promedio_general,
        "aprobado_general": aprobado_general,
        "observacion": observacion,
    })

@login_required(login_url="login")
def estudiantes_view(request):
    if request.method == "POST":
        nombres = request.POST.get("nombres", "").strip()
        apellidos = request.POST.get("apellidos", "").strip()
        identificacion = request.POST.get("identificacion", "").strip()
        grado = request.POST.get("grado", "").strip()
        grupo = request.POST.get("grupo", "").strip()

        if not nombres or not apellidos or not identificacion:
            messages.error(request, "Completa nombres, apellidos y número de identificación.")
            return redirect("estudiantes")

        if Estudiante.objects.filter(identificacion=identificacion).exists():
            messages.error(request, f"Ya existe un estudiante registrado con la identificación {identificacion}.")
            return redirect("estudiantes")

        Estudiante.objects.create(
            nombres=nombres,
            apellidos=apellidos,
            identificacion=identificacion,
            grado=grado,
            grupo=grupo,
        )
        messages.success(request, "Estudiante registrado correctamente.")
        return redirect("estudiantes")

    q = request.GET.get("q", "").strip()
    grado_filtro = request.GET.get("grado", "").strip()
    grupo_filtro = request.GET.get("grupo", "").strip()

    estudiantes = Estudiante.objects.all().order_by("apellidos", "nombres")
    if q:
        estudiantes = estudiantes.filter(
            Q(nombres__icontains=q) | Q(apellidos__icontains=q) | Q(identificacion__icontains=q)
        )
    if grado_filtro:
        estudiantes = estudiantes.filter(grado=grado_filtro)
    if grupo_filtro:
        estudiantes = estudiantes.filter(grupo__iexact=grupo_filtro)

    return render(request, "estudiantes.html", {
        "estudiantes": estudiantes,
        "estudiante_editar": None,
        "q": q,
        "grado_filtro": grado_filtro,
        "grupo_filtro": grupo_filtro,
    })

@login_required(login_url="login")
def editar_estudiante_view(request, estudiante_id):
    estudiante_editar = get_object_or_404(Estudiante, id=estudiante_id)

    if request.method == "POST":
        nombres = request.POST.get("nombres", "").strip()
        apellidos = request.POST.get("apellidos", "").strip()
        identificacion = request.POST.get("identificacion", "").strip()
        grado = request.POST.get("grado", "").strip()
        grupo = request.POST.get("grupo", "").strip()

        if not nombres or not apellidos or not identificacion:
            messages.error(request, "Completa nombres, apellidos y número de identificación.")
            return redirect("editar_estudiante", estudiante_id=estudiante_editar.id)

        if Estudiante.objects.filter(identificacion=identificacion).exclude(id=estudiante_editar.id).exists():
            messages.error(request, f"Ya existe otro estudiante con la identificación {identificacion}.")
            return redirect("editar_estudiante", estudiante_id=estudiante_editar.id)

        estudiante_editar.nombres = nombres
        estudiante_editar.apellidos = apellidos
        estudiante_editar.identificacion = identificacion
        estudiante_editar.grado = grado
        estudiante_editar.grupo = grupo
        estudiante_editar.save()

        messages.success(request, "Estudiante actualizado correctamente.")
        return redirect("estudiantes")

    estudiantes = Estudiante.objects.all().order_by("apellidos", "nombres")
    return render(request, "estudiantes.html", {
        "estudiantes": estudiantes,
        "estudiante_editar": estudiante_editar,
    })

@login_required(login_url="login")
def eliminar_estudiante_view(request, estudiante_id):
    estudiante = get_object_or_404(Estudiante, id=estudiante_id)
    if request.method == "POST":
        estudiante.delete()
        messages.success(request, "Estudiante eliminado correctamente.")
    return redirect("estudiantes")



def logout_view(request):
    logout(request)
    return redirect("login")