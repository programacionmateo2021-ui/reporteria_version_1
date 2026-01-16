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