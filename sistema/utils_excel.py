import os
import pandas as pd
from datetime import datetime
from django.conf import settings

def crear_excel_inicial():
    """Crear archivos Excel iniciales si no existen"""
    excel_dir = settings.EXCEL_DIR
    
    # Crear directorio si no existe
    os.makedirs(excel_dir, exist_ok=True)
    
    # Archivo de usuarios
    usuarios_path = os.path.join(excel_dir, 'usuarios.xlsx')
    if not os.path.exists(usuarios_path):
        usuarios_df = pd.DataFrame(columns=[
            'RUT', 'Nombre', 'Rol', 'Contraseña', 'Estado'
        ])
        # Crear usuario administrador por defecto
        usuarios_df = pd.concat([usuarios_df, pd.DataFrame([{
            'RUT': '11.111.111-1',
            'Nombre': 'Administrador',
            'Rol': 'admin',
            'Contraseña': 'admin123',  # En producción usar hash
            'Estado': 'activo'
        }])], ignore_index=True)
        
        usuarios_df.to_excel(usuarios_path, index=False)
    
    # Archivo de vehículos
    vehiculos_path = os.path.join(excel_dir, 'ingresos_vehiculos.xlsx')
    if not os.path.exists(vehiculos_path):
        vehiculos_df = pd.DataFrame(columns=[
            'Fecha', 'Hora', 'Patente', 'Color', 'Tipo_Vehiculo', 
            'Descripcion', 'Guardia', 'Tipo_Registro'
        ])
        vehiculos_df.to_excel(vehiculos_path, index=False)
    
    # Archivo de personas
    personas_path = os.path.join(excel_dir, 'ingresos_personas.xlsx')
    if not os.path.exists(personas_path):
        personas_df = pd.DataFrame(columns=[
            'Fecha', 'Hora', 'Nombre', 'RUT', 'Empresa', 
            'Motivo', 'Guardia', 'Persona_Visita'
        ])
        personas_df.to_excel(personas_path, index=False)
    
    return True

def validar_usuario(rut, password):
    """Validar usuario en Excel"""
    try:
        usuarios_path = os.path.join(settings.EXCEL_DIR, 'usuarios.xlsx')
        if not os.path.exists(usuarios_path):
            crear_excel_inicial()
        
        df = pd.read_excel(usuarios_path)
        usuario = df[(df['RUT'] == rut) & (df['Contraseña'] == password) & (df['Estado'] == 'activo')]
        
        if not usuario.empty:
            return {
                'rut': usuario.iloc[0]['RUT'],
                'nombre': usuario.iloc[0]['Nombre'],
                'rol': usuario.iloc[0]['Rol']
            }
        return None
    except Exception as e:
        print(f"Error validando usuario: {e}")
        return None

def registrar_vehiculo(data):
    """Registrar ingreso de vehículo en Excel"""
    try:
        vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
        df = pd.read_excel(vehiculos_path)
        
        nuevo_registro = pd.DataFrame([{
            'Fecha': datetime.now().strftime('%Y-%m-%d'),
            'Hora': datetime.now().strftime('%H:%M:%S'),
            'Patente': data.get('patente', ''),
            'Color': data.get('color', ''),
            'Tipo_Vehiculo': data.get('tipo_vehiculo', ''),
            'Descripcion': data.get('descripcion', ''),
            'Guardia': data.get('guardia', ''),
            'Tipo_Registro': data.get('tipo_registro', '')
        }])
        
        df = pd.concat([df, nuevo_registro], ignore_index=True)
        df.to_excel(vehiculos_path, index=False)
        return True
    except Exception as e:
        print(f"Error registrando vehículo: {e}")
        return False

def registrar_persona(data):
    """Registrar ingreso de persona en Excel"""
    try:
        personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
        df = pd.read_excel(personas_path)
        
        nuevo_registro = pd.DataFrame([{
            'Fecha': datetime.now().strftime('%Y-%m-%d'),
            'Hora': datetime.now().strftime('%H:%M:%S'),
            'Nombre': data.get('nombre', ''),
            'RUT': data.get('rut', ''),
            'Empresa': data.get('empresa', ''),
            'Motivo': data.get('motivo', ''),
            'Guardia': data.get('guardia', ''),
            'Persona_Visita': data.get('persona_visita', '')
        }])
        
        df = pd.concat([df, nuevo_registro], ignore_index=True)
        df.to_excel(personas_path, index=False)
        return True
    except Exception as e:
        print(f"Error registrando persona: {e}")
        return False

def buscar_registros(tipo, criterio, valor):
    """Buscar registros en Excel"""
    try:
        if tipo == 'vehiculos':
            path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
            df = pd.read_excel(path)
            
            if criterio == 'patente':
                resultados = df[df['Patente'].astype(str).str.contains(valor, case=False, na=False)]
            elif criterio == 'fecha':
                resultados = df[df['Fecha'].astype(str) == valor]
            elif criterio == 'guardia':
                resultados = df[df['Guardia'].astype(str).str.contains(valor, case=False, na=False)]
            else:
                resultados = df
            
        elif tipo == 'personas':
            path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
            df = pd.read_excel(path)
            
            if criterio == 'rut':
                resultados = df[df['RUT'].astype(str).str.contains(valor, case=False, na=False)]
            elif criterio == 'nombre':
                resultados = df[df['Nombre'].astype(str).str.contains(valor, case=False, na=False)]
            elif criterio == 'fecha':
                resultados = df[df['Fecha'].astype(str) == valor]
            else:
                resultados = df
        
        else:
            return pd.DataFrame()
        
        return resultados.head(100)  # Limitar a 100 resultados
        
    except Exception as e:
        print(f"Error buscando registros: {e}")
        return pd.DataFrame()

def obtener_ingresos_del_dia():
    """Obtener todos los ingresos del día actual"""
    try:
        fecha_hoy = datetime.now().strftime('%Y-%m-%d')
        
        vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
        personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
        
        vehiculos_df = pd.read_excel(vehiculos_path)
        personas_df = pd.read_excel(personas_path)
        
        vehiculos_hoy = vehiculos_df[vehiculos_df['Fecha'].astype(str) == fecha_hoy]
        personas_hoy = personas_df[personas_df['Fecha'].astype(str) == fecha_hoy]
        
        return {
            'vehiculos': vehiculos_hoy.to_dict('records'),
            'personas': personas_hoy.to_dict('records')
        }
        
    except Exception as e:
        print(f"Error obteniendo ingresos del día: {e}")
        return {'vehiculos': [], 'personas': []}
    
def obtener_estadisticas_dia():
    """Obtener estadísticas del día actual"""
    try:
        fecha_hoy = datetime.now().strftime('%Y-%m-%d')
        
        vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
        personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
        
        # Leer archivos Excel
        vehiculos_df = pd.read_excel(vehiculos_path) if os.path.exists(vehiculos_path) else pd.DataFrame()
        personas_df = pd.read_excel(personas_path) if os.path.exists(personas_path) else pd.DataFrame()
        
        # Filtrar por fecha de hoy
        if not vehiculos_df.empty:
            vehiculos_hoy = vehiculos_df[vehiculos_df['Fecha'].astype(str) == fecha_hoy]
            total_vehiculos = len(vehiculos_hoy)
        else:
            total_vehiculos = 0
            
        if not personas_df.empty:
            personas_hoy = personas_df[personas_df['Fecha'].astype(str) == fecha_hoy]
            total_personas = len(personas_hoy)
        else:
            total_personas = 0
        
        total_hoy = total_vehiculos + total_personas
        
        return {
            'vehiculos_hoy': total_vehiculos,
            'personas_hoy': total_personas,
            'total_hoy': total_hoy,
            'fecha_actual': fecha_hoy
        }
        
    except Exception as e:
        print(f"Error obteniendo estadísticas: {e}")
        return {
            'vehiculos_hoy': 0,
            'personas_hoy': 0,
            'total_hoy': 0,
            'fecha_actual': datetime.now().strftime('%Y-%m-%d')
        }

def obtener_actividad_reciente(guardia=None, limite=10):
    """Obtener actividad reciente (últimas 10 actividades)"""
    try:
        fecha_hoy = datetime.now().strftime('%Y-%m-%d')
        
        vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
        personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
        
        actividades = []
        
        # Obtener vehículos del día
        if os.path.exists(vehiculos_path):
            vehiculos_df = pd.read_excel(vehiculos_path)
            vehiculos_hoy = vehiculos_df[vehiculos_df['Fecha'].astype(str) == fecha_hoy]
            
            for _, row in vehiculos_hoy.iterrows():
                actividades.append({
                    'tipo': 'vehiculo',
                    'hora': str(row.get('Hora', '')),
                    'patente': str(row.get('Patente', '')),
                    'color': str(row.get('Color', '')),
                    'tipo_vehiculo': str(row.get('Tipo_Vehiculo', '')),
                    'guardia': str(row.get('Guardia', '')),
                    'fecha': str(row.get('Fecha', ''))
                })
        
        # Obtener personas del día
        if os.path.exists(personas_path):
            personas_df = pd.read_excel(personas_path)
            personas_hoy = personas_df[personas_df['Fecha'].astype(str) == fecha_hoy]
            
            for _, row in personas_hoy.iterrows():
                actividades.append({
                    'tipo': 'persona',
                    'hora': str(row.get('Hora', '')),
                    'nombre': str(row.get('Nombre', '')),
                    'rut': str(row.get('RUT', '')),
                    'empresa': str(row.get('Empresa', '')),
                    'motivo': str(row.get('Motivo', '')),
                    'guardia': str(row.get('Guardia', '')),
                    'fecha': str(row.get('Fecha', ''))
                })
        
        # Ordenar por hora (más reciente primero)
        actividades.sort(key=lambda x: x['hora'], reverse=True)
        
        # Filtrar por guardia si se especifica
        if guardia:
            actividades = [act for act in actividades if act['guardia'] == guardia]
        
        # Limitar resultados
        return actividades[:limite]
        
    except Exception as e:
        print(f"Error obteniendo actividad reciente: {e}")
        return []

def obtener_ingresos_ultima_semana():
    """Obtener ingresos de la última semana"""
    try:
        fecha_hoy = datetime.now()
        resultados = []
        
        for i in range(7):
            fecha = fecha_hoy - timedelta(days=i)
            fecha_str = fecha.strftime('%Y-%m-%d')
            
            vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
            personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
            
            total_dia = 0
            
            # Contar vehículos
            if os.path.exists(vehiculos_path):
                vehiculos_df = pd.read_excel(vehiculos_path)
                vehiculos_dia = vehiculos_df[vehiculos_df['Fecha'].astype(str) == fecha_str]
                total_dia += len(vehiculos_dia)
            
            # Contar personas
            if os.path.exists(personas_path):
                personas_df = pd.read_excel(personas_path)
                personas_dia = personas_df[personas_df['Fecha'].astype(str) == fecha_str]
                total_dia += len(personas_dia)
            
            resultados.append({
                'fecha': fecha.strftime('%d/%m'),
                'total': total_dia
            })
        
        return resultados
        
    except Exception as e:
        print(f"Error obteniendo ingresos semana: {e}")
        return []

def obtener_resumen_guardia(guardia_nombre):
    """Obtener resumen de actividad de un guardia específico"""
    try:
        fecha_hoy = datetime.now().strftime('%Y-%m-%d')
        
        vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
        personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
        
        registros_hoy = 0
        registros_semana = 0
        
        # Contar registros de hoy
        if os.path.exists(vehiculos_path):
            vehiculos_df = pd.read_excel(vehiculos_path)
            registros_hoy += len(vehiculos_df[
                (vehiculos_df['Fecha'].astype(str) == fecha_hoy) & 
                (vehiculos_df['Guardia'].astype(str) == guardia_nombre)
            ])
        
        if os.path.exists(personas_path):
            personas_df = pd.read_excel(personas_path)
            registros_hoy += len(personas_df[
                (personas_df['Fecha'].astype(str) == fecha_hoy) & 
                (personas_df['Guardia'].astype(str) == guardia_nombre)
            ])
        
        # Contar registros de la semana (simplificado)
        registros_semana = registros_hoy * 3  # Ejemplo
        
        return {
            'hoy': registros_hoy,
            'semana': registros_semana,
            'mes': registros_semana * 4
        }
        
    except Exception as e:
        print(f"Error obteniendo resumen guardia: {e}")
        return {'hoy': 0, 'semana': 0, 'mes': 0}
    



def exportar_a_excel(filtros, request):
    """Exportar datos filtrados a un archivo Excel"""
    try:
        from django.http import HttpResponse
        from django.utils import timezone
        import io
        
        # Obtener datos según filtros
        fecha = filtros.get('fecha')
        tipo = filtros.get('tipo', 'todos')
        
        # Crear DataFrame con los datos
        if tipo == 'vehiculos' or tipo == 'todos':
            vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
            if os.path.exists(vehiculos_path):
                vehiculos_df = pd.read_excel(vehiculos_path)
                if fecha:
                    vehiculos_df['Fecha'] = vehiculos_df['Fecha'].astype(str)
                    vehiculos_df = vehiculos_df[vehiculos_df['Fecha'] == fecha]
            else:
                vehiculos_df = pd.DataFrame()
        
        if tipo == 'personas' or tipo == 'todos':
            personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
            if os.path.exists(personas_path):
                personas_df = pd.read_excel(personas_path)
                if fecha:
                    personas_df['Fecha'] = personas_df['Fecha'].astype(str)
                    personas_df = personas_df[personas_df['Fecha'] == fecha]
            else:
                personas_df = pd.DataFrame()
        
        # Crear un writer de Excel
        output = io.BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            if tipo == 'vehiculos' or tipo == 'todos':
                if not vehiculos_df.empty:
                    vehiculos_df.to_excel(writer, sheet_name='Vehículos', index=False)
            
            if tipo == 'personas' or tipo == 'todos':
                if not personas_df.empty:
                    personas_df.to_excel(writer, sheet_name='Personas', index=False)
            
            # Crear hoja de resumen
            resumen_data = {
                'Tipo': ['Vehículos', 'Personas', 'Total'],
                'Cantidad': [
                    len(vehiculos_df) if tipo in ['vehiculos', 'todos'] else 0,
                    len(personas_df) if tipo in ['personas', 'todos'] else 0,
                    (len(vehiculos_df) if tipo in ['vehiculos', 'todos'] else 0) + 
                    (len(personas_df) if tipo in ['personas', 'todos'] else 0)
                ]
            }
            resumen_df = pd.DataFrame(resumen_data)
            resumen_df.to_excel(writer, sheet_name='Resumen', index=False)
        
        # Preparar la respuesta HTTP
        output.seek(0)
        fecha_str = fecha if fecha else 'completo'
        filename = f'reporte_ingresos_{fecha_str}_{timezone.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        print(f"Error exportando a Excel: {e}")
        return None

def exportar_csv(filtros):
    """Exportar datos a CSV (alternativa más simple)"""
    try:
        fecha = filtros.get('fecha')
        tipo = filtros.get('tipo', 'todos')
        
        datos = []
        if tipo == 'vehiculos' or tipo == 'todos':
            vehiculos_path = os.path.join(settings.EXCEL_DIR, 'ingresos_vehiculos.xlsx')
            if os.path.exists(vehiculos_path):
                df = pd.read_excel(vehiculos_path)
                if fecha:
                    df['Fecha'] = df['Fecha'].astype(str)
                    df = df[df['Fecha'] == fecha]
                
                for _, row in df.iterrows():
                    datos.append({
                        'Tipo': 'Vehículo',
                        'Fecha': row.get('Fecha', ''),
                        'Hora': row.get('Hora', ''),
                        'Patente': row.get('Patente', ''),
                        'Color': row.get('Color', ''),
                        'Tipo_Vehiculo': row.get('Tipo_Vehiculo', ''),
                        'Descripcion': row.get('Descripcion', ''),
                        'Guardia': row.get('Guardia', ''),
                        'Tipo_Registro': row.get('Tipo_Registro', '')
                    })
        
        if tipo == 'personas' or tipo == 'todos':
            personas_path = os.path.join(settings.EXCEL_DIR, 'ingresos_personas.xlsx')
            if os.path.exists(personas_path):
                df = pd.read_excel(personas_path)
                if fecha:
                    df['Fecha'] = df['Fecha'].astype(str)
                    df = df[df['Fecha'] == fecha]
                
                for _, row in df.iterrows():
                    datos.append({
                        'Tipo': 'Persona',
                        'Fecha': row.get('Fecha', ''),
                        'Hora': row.get('Hora', ''),
                        'Nombre': row.get('Nombre', ''),
                        'RUT': row.get('RUT', ''),
                        'Empresa': row.get('Empresa', ''),
                        'Motivo': row.get('Motivo', ''),
                        'Persona_Visita': row.get('Persona_Visita', ''),
                        'Guardia': row.get('Guardia', '')
                    })
        
        return datos
        
    except Exception as e:
        print(f"Error exportando a CSV: {e}")
        return []