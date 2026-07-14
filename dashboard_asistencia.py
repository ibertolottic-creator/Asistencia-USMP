import streamlit as st
import pandas as pd
import os
import plotly.express as px

# Configuración de página
st.set_page_config(page_title="Dashboard Asistencia USMP", page_icon="📊", layout="wide")

st.title("📊 Dashboard Analítico de Asistencia - USMP Virtual")
st.markdown("Visualización unificada y detección de anomalías para asistencias presenciales y virtuales.")

@st.cache_data
def load_and_unify_data():
    base_path = r'c:\antigravity proyectos\Registro de asitenci  USMP Virtual'
    presencial_path = os.path.join(base_path, 'Asistencia USMP Virtual - Nuevo registro de asistencia.csv')
    virtual_path = os.path.join(base_path, 'Asistencia USMP Virtual - Nuevo registro de asistencia virtuales.csv')
    colab_path = os.path.join(base_path, 'Asistencia USMP Virtual - COLABORADORES UVA.csv')
    
    df_presencial = pd.read_csv(presencial_path, header=1) if os.path.exists(presencial_path) else pd.DataFrame()
    df_virtual = pd.read_csv(virtual_path, header=1) if os.path.exists(virtual_path) else pd.DataFrame()
    df_colab = pd.read_csv(colab_path) if os.path.exists(colab_path) else pd.DataFrame()
    
    records = []
    
    # Procesar Presencial
    if not df_presencial.empty:
        for _, row in df_presencial.iterrows():
            nombre = row.get('Nombre')
            if pd.isna(nombre): continue
            
            alerta_ing = str(row.get('Tarzanza', ''))
            alerta_alm = str(row.get('Sobre extensión de horario de almuerzo', ''))
            alerta_sal = str(row.get('Salida antes del horario estipulado ', ''))
            
            records.append({
                'Origen': 'Presencial',
                'Fecha': str(row.get('Fecha ')).strip(),
                'Nombre': nombre,
                'Área': row.get('Área'),
                'Ingreso': row.get('Ingreso'),
                'Salida': row.get('Salida'),
                'Alerta Ingreso': alerta_ing if alerta_ing != 'nan' else '',
                'Alerta Almuerzo': alerta_alm if alerta_alm != 'nan' else '',
                'Alerta Salida': alerta_sal if alerta_sal != 'nan' else ''
            })
            
    # Procesar Virtual
    if not df_virtual.empty:
        for _, row in df_virtual.iterrows():
            nombre = row.get('B1: Nombre')
            if pd.isna(nombre): continue
            
            alerta_ing = str(row.get('I1: Alerta Ingreso', ''))
            alerta_alm = str(row.get('J1: Alerta Almuerzo', ''))
            alerta_sal = str(row.get('K1: Alerta Salida', ''))
            
            records.append({
                'Origen': 'Virtual',
                'Fecha': str(row.get('D1: Fecha')).strip(),
                'Nombre': nombre,
                'Área': row.get('A1: Área'),
                'Ingreso': row.get('E1: Ingreso'),
                'Salida': row.get('H1: Salida'),
                'Alerta Ingreso': alerta_ing if alerta_ing != 'nan' else '',
                'Alerta Almuerzo': alerta_alm if alerta_alm != 'nan' else '',
                'Alerta Salida': alerta_sal if alerta_sal != 'nan' else ''
            })
            
    df_unificado = pd.DataFrame(records)
    
    anomalies = []
    if not df_unificado.empty and not df_colab.empty:
        merged = df_unificado.merge(df_colab[['Apellidos y Nombres', 'Condición']], left_on='Nombre', right_on='Apellidos y Nombres', how='left')
        
        for _, row in merged.iterrows():
            nombre = row['Nombre']
            fecha = row['Fecha']
            area = row['Área']
            
            # Modalidad
            if row['Origen'] == 'Virtual' and str(row.get('Condición', '')).strip().lower() == 'presencial':
                anomalies.append({'Área': area, 'Fecha': fecha, 'Nombre': nombre, 'Tipo': 'Marcó Virtual siendo Presencial'})
                
            # Tardanzas
            if 'tardanza' in str(row['Alerta Ingreso']).lower():
                anomalies.append({'Área': area, 'Fecha': fecha, 'Nombre': nombre, 'Tipo': 'Tardanza'})
                
            # Salida Anticipada
            alerta_sal = str(row['Alerta Salida']).lower()
            if 'anticipada' in alerta_sal or 'antes del horario' in alerta_sal:
                anomalies.append({'Área': area, 'Fecha': fecha, 'Nombre': nombre, 'Tipo': 'Salida Anticipada'})
                
            # Exceso de Almuerzo
            alerta_alm = str(row['Alerta Almuerzo']).lower()
            if 'exceso' in alerta_alm or 'sobre extensión' in alerta_alm:
                anomalies.append({'Área': area, 'Fecha': fecha, 'Nombre': nombre, 'Tipo': 'Exceso Almuerzo'})
                
    df_anomalias = pd.DataFrame(anomalies)
    return df_unificado, df_anomalias

df_unificado, df_anomalias = load_and_unify_data()

if df_unificado.empty:
    st.warning("No se encontraron registros de asistencia. Verifica que los archivos CSV existan en el directorio.")
    st.stop()

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filtros")
areas = sorted(df_unificado['Área'].dropna().unique().tolist())
selected_area = st.sidebar.multiselect("Filtrar por Área", options=areas, default=[])

fechas = sorted(df_unificado['Fecha'].dropna().unique().tolist())
selected_date = st.sidebar.multiselect("Filtrar por Fecha", options=fechas, default=[])

# Apply filters
df_filtered = df_unificado.copy()
df_anom_filtered = df_anomalias.copy()

if selected_area:
    df_filtered = df_filtered[df_filtered['Área'].isin(selected_area)]
    if not df_anom_filtered.empty:
        df_anom_filtered = df_anom_filtered[df_anom_filtered['Área'].isin(selected_area)]
if selected_date:
    df_filtered = df_filtered[df_filtered['Fecha'].isin(selected_date)]
    if not df_anom_filtered.empty:
        df_anom_filtered = df_anom_filtered[df_anom_filtered['Fecha'].isin(selected_date)]

# --- METRICS ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Registros", len(df_filtered))
with col2:
    st.metric("Total Anomalías", len(df_anom_filtered) if not df_anom_filtered.empty else 0)
with col3:
    st.metric("Marcas Presenciales", len(df_filtered[df_filtered['Origen'] == 'Presencial']))
with col4:
    st.metric("Marcas Virtuales", len(df_filtered[df_filtered['Origen'] == 'Virtual']))

st.divider()

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["⚠️ Anomalías e Infracciones", "📈 Gráficos Analíticos", "📋 Datos Crudos (Unificado)"])

with tab1:
    st.subheader("Reporte de Infracciones")
    if not df_anom_filtered.empty:
        tipo_counts = df_anom_filtered['Tipo'].value_counts().reset_index()
        tipo_counts.columns = ['Tipo de Infracción', 'Cantidad']
        
        fig1 = px.bar(tipo_counts, x='Tipo de Infracción', y='Cantidad', color='Tipo de Infracción', title="Tipos de Anomalías")
        st.plotly_chart(fig1, use_container_width=True)
        
        st.dataframe(df_anom_filtered, use_container_width=True)
        
        csv = df_anom_filtered.to_csv(index=False).encode('utf-8-sig')
        st.download_button("Descargar Anomalías (CSV)", csv, "anomalias.csv", "text/csv")
    else:
        st.success("No se detectaron anomalías con los filtros seleccionados.")

with tab2:
    st.subheader("Análisis Visual")
    
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        if not df_filtered.empty:
            origen_counts = df_filtered['Origen'].value_counts().reset_index()
            origen_counts.columns = ['Origen', 'Cantidad']
            fig_origen = px.pie(origen_counts, values='Cantidad', names='Origen', title="Distribución de Modalidad de Asistencia", hole=0.4)
            st.plotly_chart(fig_origen, use_container_width=True)
            
    with col_g2:
        if not df_anom_filtered.empty:
            area_anom_counts = df_anom_filtered['Área'].value_counts().reset_index()
            area_anom_counts.columns = ['Área', 'Cantidad']
            fig_area = px.bar(area_anom_counts, x='Área', y='Cantidad', title="Anomalías por Área")
            st.plotly_chart(fig_area, use_container_width=True)

with tab3:
    st.subheader("Registro Unificado Completo")
    st.dataframe(df_filtered, use_container_width=True)
    
    csv_uni = df_filtered.to_csv(index=False).encode('utf-8-sig')
    st.download_button("Descargar Registro Unificado (CSV)", csv_uni, "registro_unificado.csv", "text/csv")
