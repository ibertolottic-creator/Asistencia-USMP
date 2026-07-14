import pandas as pd
import os
from datetime import datetime

def load_data(base_path):
    presencial_path = os.path.join(base_path, 'Asistencia USMP Virtual - Nuevo registro de asistencia.csv')
    virtual_path = os.path.join(base_path, 'Asistencia USMP Virtual - Nuevo registro de asistencia virtuales.csv')
    colab_path = os.path.join(base_path, 'Asistencia USMP Virtual - COLABORADORES UVA.csv')
    
    # Ambos archivos CSV tienen sus cabeceras reales en la fila 2 (índice 1)
    df_presencial = pd.read_csv(presencial_path, header=1) if os.path.exists(presencial_path) else pd.DataFrame()
    df_virtual = pd.read_csv(virtual_path, header=1) if os.path.exists(virtual_path) else pd.DataFrame()
    df_colab = pd.read_csv(colab_path) if os.path.exists(colab_path) else pd.DataFrame()
    
    return df_presencial, df_virtual, df_colab

def unify_data(df_presencial, df_virtual):
    records = []
    
    if not df_presencial.empty:
        for _, row in df_presencial.iterrows():
            nombre = row.get('Nombre')
            if pd.isna(nombre): continue
            
            alerta_ing = row.get('Tarzanza') # La cabecera en el CSV dice Tarzanza
            alerta_alm = row.get('Sobre extensión de horario de almuerzo')
            alerta_sal = row.get('Salida antes del horario estipulado ')
            
            records.append({
                'Origen': 'Presencial',
                'Fecha': row.get('Fecha '),
                'Nombre': nombre,
                'Área': row.get('Área'),
                'Ingreso': row.get('Ingreso'),
                'Salida': row.get('Salida'),
                'Alerta Ingreso': alerta_ing if pd.notna(alerta_ing) else '',
                'Alerta Almuerzo': alerta_alm if pd.notna(alerta_alm) else '',
                'Alerta Salida': alerta_sal if pd.notna(alerta_sal) else ''
            })
            
    if not df_virtual.empty:
        for _, row in df_virtual.iterrows():
            nombre = row.get('B1: Nombre')
            if pd.isna(nombre): continue
            
            alerta_ing = row.get('I1: Alerta Ingreso')
            alerta_alm = row.get('J1: Alerta Almuerzo')
            alerta_sal = row.get('K1: Alerta Salida')
            
            records.append({
                'Origen': 'Virtual',
                'Fecha': row.get('D1: Fecha'),
                'Nombre': nombre,
                'Área': row.get('A1: Área'),
                'Ingreso': row.get('E1: Ingreso'),
                'Salida': row.get('H1: Salida'),
                'Alerta Ingreso': alerta_ing if pd.notna(alerta_ing) else '',
                'Alerta Almuerzo': alerta_alm if pd.notna(alerta_alm) else '',
                'Alerta Salida': alerta_sal if pd.notna(alerta_sal) else ''
            })
            
    return pd.DataFrame(records)

def detect_anomalies(df_unificado, df_colab):
    print("Iniciando análisis de anomalías ampliadas...")
    anomalies = []
    
    if not df_unificado.empty and not df_colab.empty:
        # Hacemos merge para cruzar con la base de datos de empleados
        merged = df_unificado.merge(df_colab[['Apellidos y Nombres', 'Condición']], left_on='Nombre', right_on='Apellidos y Nombres', how='left')
        
        for _, row in merged.iterrows():
            nombre = row['Nombre']
            fecha = row['Fecha']
            
            # 1. Trabajador presencial usando plataforma virtual
            if row['Origen'] == 'Virtual' and str(row.get('Condición', '')).strip().lower() == 'presencial':
                anomalies.append({
                    'Nombre': nombre,
                    'Fecha': fecha,
                    'Problema': 'Presencial marcó en plataforma Virtual'
                })
                
            # 2. Tardanzas
            alerta_ing = str(row['Alerta Ingreso']).lower()
            if 'tardanza' in alerta_ing:
                anomalies.append({
                    'Nombre': nombre,
                    'Fecha': fecha,
                    'Problema': f'Tardanza registrada a las {row.get("Ingreso")}'
                })
                
            # 3. Salida Anticipada
            alerta_sal = str(row['Alerta Salida']).lower()
            if 'anticipada' in alerta_sal or 'antes del horario' in alerta_sal:
                anomalies.append({
                    'Nombre': nombre,
                    'Fecha': fecha,
                    'Problema': f'Salida anticipada a las {row.get("Salida")}'
                })
                
            # 4. Exceso de Almuerzo
            alerta_alm = str(row['Alerta Almuerzo']).lower()
            if 'exceso' in alerta_alm or 'sobre extensión' in alerta_alm:
                anomalies.append({
                    'Nombre': nombre,
                    'Fecha': fecha,
                    'Problema': 'Exceso de tiempo de refrigerio'
                })
                
    return pd.DataFrame(anomalies)

if __name__ == "__main__":
    base_path = r'c:\antigravity proyectos\Registro de asitenci  USMP Virtual'
    print(f"Cargando datos desde: {base_path}")
    
    df_p, df_v, df_c = load_data(base_path)
    print(f"Presencial: {len(df_p)} registros, Virtual: {len(df_v)} registros, Colaboradores: {len(df_c)}")
    
    df_unificado = unify_data(df_p, df_v)
    print(f"Total registros unificados: {len(df_unificado)}")
    
    df_anomalies = detect_anomalies(df_unificado, df_c)
    if not df_anomalies.empty:
        print("\n¡Se encontraron las siguientes anomalías!")
        # Mostrar todas las columnas bien formateadas
        pd.set_option('display.max_rows', None)
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 1000)
        print(df_anomalies)
        
        # Guardar anomalías en CSV
        anom_path = os.path.join(base_path, 'reporte_anomalias.csv')
        df_anomalies.to_csv(anom_path, index=False, encoding='utf-8-sig')
        print(f"\nReporte de anomalías guardado en: {anom_path}")
    else:
        print("\nNo se detectaron anomalías.")
        
    # Guardar el unificado
    output_path = os.path.join(base_path, 'analisis_unificado_python.csv')
    df_unificado.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"Datos unificados guardados en: {output_path}")
