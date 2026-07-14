# Sistema Integrado de Control de Asistencia - USMP Virtual

Este repositorio contiene la arquitectura completa, flujos y scripts de análisis para el sistema de control de asistencia (modalidad presencial y virtual) de los colaboradores de la USMP Virtual.

## 🏗️ Arquitectura del Sistema

El proyecto está diseñado sobre una arquitectura híbrida que combina el ecosistema de Google Workspace (Apps Script y Google Sheets) con herramientas analíticas modernas en Python (Streamlit y Pandas).

1. **Capa de Frontend (Google Apps Script):**
   - Una SPA (Single Page Application) en React + Tailwind servida mediante Google Apps Script. 
   - Provee una interfaz amigable para que los trabajadores virtuales marquen sus horarios.

2. **Capa de Base de Datos (Google Sheets):**
   - Centraliza la información.
   - Consta de pestañas para la data de empleados (`COLABORADORES UVA`), registro de marcas presenciales y marcas virtuales.

3. **Capa de Sincronización y Validación:**
   - Validaciones estrictas directamente en Apps Script (`AsistenciaVirtual_Code.gs`) que evitan fraude y gestionan concurrencia (uso de `LockService`).
   - Unificador y sincronizador en GAS (`Sincronizador.gs`).

4. **Capa Analítica y Dashboard (Python):**
   - Análisis avanzado y cruce de datos con Pandas.
   - Dashboard web local construido con Streamlit para visualización de métricas de RRHH.

---

## ⚙️ Funcionalidades Principales

### 1. Registro de Asistencia y Validaciones en Tiempo Real (GAS)
- **Bloqueo por Dispositivo:** El sistema virtual impide registrar asistencias a través de dispositivos móviles leyendo el `User-Agent`.
- **Bloqueo por Modalidad:** Previene que un trabajador en modalidad presencial registre su asistencia a través del portal virtual (cruzando los datos con la pestaña `COLABORADORES UVA`).
- **Bloqueo de Horario:** Restringe los registros de llegada hasta un máximo de 15 minutos antes de la hora oficial (8:45 AM).
- **Justificaciones:** Sistema integrado en la UI para el envío de justificaciones académicas o médicas.

### 2. Sincronización de Datos (GAS)
- **Menú Interactivo:** Menú `⚙️ Sincronización` inyectado en el Google Sheet.
- **Unificación:** Toma los datos de las pestañas "Nuevo registro de asistencia" (Presencial) y "Nuevo registro de asistencia virtuales" y las unifica estandarizando formatos en la pestaña `ASISTENCIA_UNIFICADA`.

### 3. Auditoría de Datos y Detección de Anomalías (Python)
Mediante el script `analizador_asistencia.py`, el sistema:
- Extrae la data cruda y la unifica de forma robusta.
- Identifica 4 tipos de anomalías e infracciones:
  1. Tardanzas.
  2. Salidas Anticipadas.
  3. Excesos de tiempo en refrigerio.
  4. Suplantación/Fraude de modalidad (ej. "Presencial marcó en plataforma Virtual").
- Exporta reportes consolidados en archivos CSV (`reporte_anomalias.csv` y `analisis_unificado_python.csv`).

### 4. Dashboard Analítico de RRHH (Streamlit)
El script `dashboard_asistencia.py` sirve una aplicación web en el puerto local (`8501`) que incluye:
- **Tarjetas de Métricas:** KPIs inmediatos sobre registros totales y anomalías.
- **Filtros Interactivos:** Por área o fecha.
- **Gráficos Visuales:** Pie charts de modalidad y Bar charts de incidencias por área usando `Plotly`.
- **Descarga fácil:** Botones integrados para exportar la data cruda o las anomalías directamente desde la web.

---

## 📂 Flujo del Proyecto

1. **Ingreso:** El empleado ingresa a la URL de Apps Script.
2. **Control:** GAS valida IP, modalidad, dispositivo y horario. Si pasa, bloquea el thread con `LockService`, inscribe la data en el Sheet, y libera el thread.
3. **Consolidación (Opcional en GAS):** Un coordinador usa el menú "⚙️ Sincronización" en el Sheet.
4. **Análisis (Python):** El administrador o RRHH ejecuta el Dashboard en su máquina.
5. **Auditoría:** El Dashboard lee los archivos `.csv` exportados, detecta anomalías y muestra los gráficos para tomar decisiones.

---

## 🚀 Estado del Proyecto: FINALIZADO

Todas las funcionalidades y validaciones de seguridad han sido:
- Analizadas
- Implementadas exitosamente
- Verificadas (El entorno en Python demostró funcionar identificando de inmediato 146 anomalías históricas).

El sistema está listo para operar en Producción.

## 💻 Instrucciones de Despliegue (Analítica)

Para lanzar el Dashboard Analítico en Python:

```bash
# 1. Instalar requerimientos
pip install -r requirements.txt

# 2. Levantar el dashboard web
python -m streamlit run dashboard_asistencia.py
```
El servidor abrirá en `http://localhost:8501`.
