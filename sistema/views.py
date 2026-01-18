from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import json
import pandas as pd
from django.conf import settings
from django.http import HttpResponse
import csv
from django.utils import timezone
import os

from .utils_excel import (
    crear_excel_inicial, validar_usuario, 
    registrar_vehiculo, registrar_persona,
    buscar_registros, obtener_ingresos_del_dia,
    obtener_estadisticas_dia, obtener_actividad_reciente,
    obtener_ingresos_ultima_semana, obtener_resumen_guardia
)
from .forms import LoginForm, VehiculoForm, PersonaForm

# Vista de login
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            rut = form.cleaned_data['rut']
            password = form.cleaned_data['password']
            
            usuario = validar_usuario(rut, password)
            
            if usuario:
                # Guardar usuario en sesión
                request.session['usuario'] = usuario
                request.session['login_time'] = datetime.now().isoformat()
                return redirect('dashboard')
            else:
                return render(request, 'login.html', {
                    'form': form,
                    'error': 'RUT o contraseña incorrectos'
                })
    else:
        form = LoginForm()
    
    crear_excel_inicial()  # Asegurar que existan los archivos Excel
    return render(request, 'login.html', {'form': form})

# Vista de logout
def logout_view(request):
    request.session.flush()
    return redirect('login')

# Dashboard principal
def dashboard_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    # Obtener estadísticas del día
    estadisticas = obtener_estadisticas_dia()
    
    # Obtener actividad reciente
    actividad_reciente = obtener_actividad_reciente(usuario['nombre'], limite=5)
    
    # Obtener resumen del guardia
    resumen_guardia = obtener_resumen_guardia(usuario['nombre'])
    
    # Obtener datos de la semana
    datos_semana = obtener_ingresos_ultima_semana()
    
    # Preparar datos para el dashboard
    datos_dashboard = {
        'usuario': usuario,
        'vehiculos_hoy': estadisticas['vehiculos_hoy'],
        'personas_hoy': estadisticas['personas_hoy'],
        'total_hoy': estadisticas['total_hoy'],
        'fecha_actual': datetime.now().strftime('%d/%m/%Y'),
        'hora_actual': datetime.now().strftime('%H:%M'),
        'actividad_reciente': actividad_reciente,
        'registros_hoy': resumen_guardia['hoy'],
        'registros_semana': resumen_guardia['semana'],
        'registros_mes': resumen_guardia['mes'],
        'datos_semana': datos_semana
    }
    
    return render(request, 'dashboard.html', datos_dashboard)

# Registrar vehículo
def registrar_vehiculo_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    if request.method == 'POST':
        form = VehiculoForm(request.POST)
        if form.is_valid():
            data = {
                'patente': form.cleaned_data['patente'],
                'color': form.cleaned_data['color'],
                'tipo_vehiculo': form.cleaned_data['tipo_vehiculo'],
                'descripcion': form.cleaned_data.get('descripcion', ''),
                'guardia': usuario['nombre'],
                'tipo_registro': form.cleaned_data['tipo_registro']
            }
            
            if registrar_vehiculo(data):
                # En lugar de redirect, renderiza directamente la página de éxito
                return render(request, 'registro_exitoso.html', {
                    'usuario': usuario,
                    'tipo': 'Vehículo',
                    'patente': data['patente']  # Puedes cambiar esto según lo que quieras mostrar
                })
            else:
                return render(request, 'registrar_vehiculo.html', {
                    'form': form,
                    'usuario': usuario,
                    'error': 'Error al registrar el vehículo'
                })
    else:
        form = VehiculoForm()
    
    return render(request, 'registrar_vehiculo.html', {
        'form': form,
        'usuario': usuario,
        'fecha_actual': datetime.now().strftime('%d/%m/%Y'),
        'hora_actual': datetime.now().strftime('%H:%M')
    })

def registrar_persona_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    if request.method == 'POST':
        form = PersonaForm(request.POST)
        if form.is_valid():
            data = {
                'nombre': form.cleaned_data['nombre'],
                'rut': form.cleaned_data['rut'],
                'empresa': form.cleaned_data.get('empresa', ''),
                'motivo': form.cleaned_data['motivo'],
                'persona_visita': form.cleaned_data.get('persona_visita', ''),
                'guardia': usuario['nombre']
            }
            
            if registrar_persona(data):
                return redirect('registro_exitoso')
            else:
                return render(request, 'registrar_persona.html', {
                    'form': form,
                    'usuario': usuario,
                    'error': 'Error al registrar la persona'
                })
    else:
        form = PersonaForm()
    
    return render(request, 'registrar_persona.html', {
        'form': form,
        'usuario': usuario,
        'fecha_actual': datetime.now().strftime('%d/%m/%Y'),
        'hora_actual': datetime.now().strftime('%H:%M')
    })

def registro_exitoso_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    return render(request, 'registro_exitoso.html', {'usuario': usuario})

# Registrar persona
def registrar_persona_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    if request.method == 'POST':
        form = PersonaForm(request.POST)
        if form.is_valid():
            data = {
                'nombre': form.cleaned_data['nombre'],
                'rut': form.cleaned_data['rut'],
                'empresa': form.cleaned_data['empresa'],
                'motivo': form.cleaned_data['motivo'],
                'persona_visita': form.cleaned_data['persona_visita'],
                'guardia': usuario['nombre']
            }
            
            if registrar_persona(data):
                return render(request, 'registro_exitoso.html', {
                    'usuario': usuario,
                    'tipo': 'Persona',
                    'nombre': data['nombre']
                })
            else:
                return render(request, 'registrar_persona.html', {
                    'form': form,
                    'usuario': usuario,
                    'error': 'Error al registrar la persona'
                })
    else:
        form = PersonaForm()
    
    return render(request, 'registrar_persona.html', {
        'form': form,
        'usuario': usuario
    })

# Buscador
def buscar_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    return render(request, 'buscar.html', {'usuario': usuario})

@csrf_exempt
def buscar_ajax(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            tipo = data.get('tipo')
            criterio = data.get('criterio')
            valor = data.get('valor')
            
            resultados = buscar_registros(tipo, criterio, valor)
            
            # Convertir DataFrame a lista de diccionarios
            if not resultados.empty:
                datos = resultados.to_dict('records')
                # Formatear datos para JSON
                for item in datos:
                    for key, value in item.items():
                        if pd.isna(value):
                            item[key] = ''
                        elif isinstance(value, (pd.Timestamp, datetime)):
                            item[key] = value.strftime('%Y-%m-%d %H:%M:%S')
            else:
                datos = []
            
            return JsonResponse({'success': True, 'datos': datos})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})

# Panel de consulta
def panel_consulta_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    # Obtener filtros del request
    fecha_filtro = request.GET.get('fecha', '')
    tipo_filtro = request.GET.get('tipo', 'todos')
    
    # Si no hay fecha, usar hoy
    if not fecha_filtro:
        fecha_filtro = datetime.now().strftime('%Y-%m-%d')
    
    vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
    personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
    
    vehiculos_hoy = []
    personas_hoy = []
    
    try:
        # Cargar vehículos
        if os.path.exists(vehiculos_path) and (tipo_filtro in ['vehiculos', 'todos']):
            vehiculos_df = pd.read_excel(vehiculos_path)
            if not vehiculos_df.empty:
                vehiculos_df['Fecha'] = vehiculos_df['Fecha'].astype(str)
                vehiculos_filtrados = vehiculos_df[vehiculos_df['Fecha'] == fecha_filtro]
                vehiculos_hoy = vehiculos_filtrados.fillna('').to_dict('records')
        
        # Cargar personas
        if os.path.exists(personas_path) and (tipo_filtro in ['personas', 'todos']):
            personas_df = pd.read_excel(personas_path)
            if not personas_df.empty:
                personas_df['Fecha'] = personas_df['Fecha'].astype(str)
                personas_filtrados = personas_df[personas_df['Fecha'] == fecha_filtro]
                personas_hoy = personas_filtrados.fillna('').to_dict('records')
                
    except Exception as e:
        print(f"Error en panel consulta: {e}")
    
    # Calcular estadísticas
    total_vehiculos = len(vehiculos_hoy)
    total_personas = len(personas_hoy)
    total_general = total_vehiculos + total_personas
    
    # Formatear fecha para mostrar
    try:
        fecha_display = datetime.strptime(fecha_filtro, '%Y-%m-%d').strftime('%d/%m/%Y')
    except:
        fecha_display = datetime.now().strftime('%d/%m/%Y')
    
    context = {
        'usuario': usuario,
        'ingresos': {
            'vehiculos': vehiculos_hoy,
            'personas': personas_hoy
        },
        'fecha_hoy': fecha_display,
        'fecha_filtro': fecha_filtro,
        'tipo_filtro': tipo_filtro,
        'estadisticas': {
            'total_vehiculos': total_vehiculos,
            'total_personas': total_personas,
            'total_general': total_general
        }
    }
    
    return render(request, 'panel_consulta.html', context)

# Perfil de usuario
def perfil_view(request):
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    return render(request, 'perfil.html', {'usuario': usuario})

# Página principal / index
def index_view(request):
    usuario = request.session.get('usuario')
    if usuario:
        return redirect('dashboard')
    return redirect('login')




def exportar_excel_view(request):
    """Vista para exportar a Excel"""
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    try:
        from .utils_excel import exportar_a_excel
        
        # Obtener filtros del request
        fecha = request.GET.get('fecha', '')
        tipo = request.GET.get('tipo', 'todos')
        
        filtros = {
            'fecha': fecha,
            'tipo': tipo
        }
        
        response = exportar_a_excel(filtros, request)
        
        if response:
            return response
        else:
            return HttpResponse("Error al generar el archivo Excel", status=500)
            
    except Exception as e:
        print(f"Error en exportar_excel_view: {e}")
        return HttpResponse(f"Error: {str(e)}", status=500)

def exportar_csv_view(request):
    """Vista para exportar a CSV"""
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    try:
        from .utils_excel import exportar_csv
        
        # Obtener filtros
        fecha = request.GET.get('fecha', '')
        tipo = request.GET.get('tipo', 'todos')
        
        filtros = {
            'fecha': fecha,
            'tipo': tipo
        }
        
        datos = exportar_csv(filtros)
        
        if not datos:
            return HttpResponse("No hay datos para exportar", status=404)
        
        # Crear respuesta CSV
        response = HttpResponse(content_type='text/csv')
        fecha_str = fecha if fecha else 'completo'
        filename = f'reporte_{fecha_str}_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        writer = csv.writer(response)
        
        # Escribir encabezados
        if datos:
            headers = datos[0].keys()
            writer.writerow(headers)
            
            # Escribir datos
            for item in datos:
                writer.writerow(item.values())
        
        return response
        
    except Exception as e:
        print(f"Error en exportar_csv_view: {e}")
        return HttpResponse(f"Error: {str(e)}", status=500)

def exportar_pdf_view(request):
    """Vista para exportar a PDF (simplificada)"""
    usuario = request.session.get('usuario')
    if not usuario:
        return redirect('login')
    
    # Por ahora solo mensaje, implementación real requeriría reportlab o similar
    return HttpResponse("Exportación a PDF en desarrollo", status=501)