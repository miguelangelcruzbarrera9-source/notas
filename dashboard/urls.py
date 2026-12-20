from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("login/", views.login_view, name="login"),
    path("estudiantes/", views.estudiantes_view, name="estudiantes"),
    path("grados-materias/", views.grados_materias_view, name="grados_materias"),
    path("calificaciones/", views.calificaciones_view, name="calificaciones"),
    path("analisis/", views.analisis_view, name="analisis"),
    path("boletin/", views.boletin_view, name="boletin"),
    path("estudiantes/<int:estudiante_id>/editar/", views.editar_estudiante_view, name="editar_estudiante"),
    path("estudiantes/<int:estudiante_id>/eliminar/", views.eliminar_estudiante_view, name="eliminar_estudiante"),
    path("logout/", views.logout_view, name="logout"),
]