from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('perfil/', views.perfil_view, name='perfil'),
    path('registrar-vehiculo/', views.registrar_vehiculo_view, name='registrar_vehiculo'),
    path('registrar-persona/', views.registrar_persona_view, name='registrar_persona'),
    path('buscar/', views.buscar_view, name='buscar'),
    path('buscar-ajax/', views.buscar_ajax, name='buscar_ajax'),
    path('panel-consulta/', views.panel_consulta_view, name='panel_consulta'),
    path('exportar-excel/', views.exportar_excel_view, name='exportar_excel'),
    path('exportar-csv/', views.exportar_csv_view, name='exportar_csv'),
    path('exportar-pdf/', views.exportar_pdf_view, name='exportar_pdf'),
]