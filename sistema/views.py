from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import json

from .utils_excel import (
    crear_excel_inicial, validar_usuario, 
    registrar_vehiculo, registrar_persona,
    buscar_registros, obtener_ingresos_del_dia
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
    
    return render(request, 'dashboard.html', {'usuario': usuario})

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
                'descripcion': form.cleaned_data['descripcion'],
                'guardia': usuario['nombre'],
                'tipo_registro': form.cleaned_data['tipo_registro']
            }
            
            if registrar_vehiculo(data):
                return render(request, 'registro_exitoso.html', {
                    'usuario': usuario,
                    'tipo': 'Vehículo',
                    'patente': data['patente']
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
        'usuario': usuario
    })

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
    
    ingresos_del_dia = obtener_ingresos_del_dia()
    
    return render(request, 'panel_consulta.html', {
        'usuario': usuario,
        'ingresos': ingresos_del_dia,
        'fecha_hoy': datetime.now().strftime('%d/%m/%Y')
    })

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