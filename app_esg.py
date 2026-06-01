import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. CONFIGURACIÓN DE LA PÁGINA (Layout)
st.set_page_color = "dark" # Streamlit adapta el tema según el sistema
st.set_page_config(
    page_title="ESG Data Explorer",
    page_icon="🌍",
    layout="wide"  # Aprovecha toda la pantalla
)

# 2. GENERACIÓN DE DATASET SIMULADO (ESG)
@st.cache_data # Para que no se recargue la data a cada rato
def cargar_datos():
    paises = ['México', 'Estados Unidos', 'Canadá', 'Brasil', 'España', 'Francia', 'China', 'Japón', 'Alemania', 'India']
    continentes = {
        'México': 'América', 'Estados Unidos': 'América', 'Canadá': 'América', 'Brasil': 'América',
        'España': 'Europa', 'Francia': 'Europa', 'Alemania': 'Europa',
        'China': 'Asia', 'Japón': 'Asia', 'India': 'Asia'
    }
    iso_codes = {
        'México': 'MEX', 'Estados Unidos': 'USA', 'Canadá': 'CAN', 'Brasil': 'BRA',
        'España': 'ESP', 'Francia': 'FRA', 'Alemania': 'DEU',
        'China': 'CHN', 'Japón': 'JPN', 'India': 'IND'
    }
    
    años = list(range(2000, 2025))
    data = []
    
    np.random.seed(42) # Para datos consistentes
    for pais in paises:
        pib_base = np.random.uniform(10, 150)
        co2_base = np.random.uniform(2, 20)
        for año in años:
            pib = pib_base * (1.03 ** (año - 2000)) + np.random.normal(0, 2)
            co2 = co2_base * (1.01 ** (año - 2000)) + np.random.normal(0, 0.5)
            data.append({
                'País': pais,
                'Continente': continentes[pais],
                'ISO': iso_codes[pais],
                'Año': año,
                'PIB (Billones USD)': round(pib, 2),
                'Emisiones CO2 (Toneladas per cápita)': round(co2, 2)
            })
            
    return pd.DataFrame(data)

df_esg = cargar_datos()

# 3. DISEÑO DE LA BARRA LATERAL (Sidebar Filters)
st.sidebar.header(" Filtros del Tablero")

# Filtro por Continente
lista_continentes = ['Todos'] + list(df_esg['Continente'].unique())
continente_sel = st.sidebar.selectbox("Selecciona un Continente:", lista_continentes)

# Filtrar países según continente seleccionado
if continente_sel != 'Todos':
    df_filtrado = df_esg[df_esg['Continente'] == continente_sel]
else:
    df_filtrado = df_esg.copy()

lista_paises = ['Todos'] + list(df_filtrado['País'].unique())
pais_sel = st.sidebar.selectbox("Selecciona un País:", lista_paises)

if pais_sel != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['País'] == pais_sel]

# Filtro Slider de Rango de Años
año_min, año_max = int(df_esg['Año'].min()), int(df_esg['Año'].max())
rango_años = st.sidebar.slider("Rango de Años:", año_min, año_max, (2010, 2024))

# Aplicar filtro de años final
df_final = df_filtrado[(df_filtrado['Año'] >= rango_años[0]) & (df_filtrado['Año'] <= rango_años[1])]

# 4. CUERPO PRINCIPAL DEL DASHBOARD
st.title(" ESG Data Explorer: Tablero de Sostenibilidad Global")
st.markdown("Bienvenido al centro de control analítico para la toma de decisiones ecológicas y financieras.")

st.markdown("---")

# --- SECCIÓN DE METRICAS (KPIs) ---
st.subheader(" Indicadores Clave de Desempeño (KPIs) en el Rango Seleccionado")
col1, col2, col3 = st.columns(3)

promedio_co2 = df_final['Emisiones CO2 (Toneladas per cápita)'].mean()
promedio_pib = df_final['PIB (Billones USD)'].mean()

# Cálculo de Tasa de variación anual (Fórmula de la rúbrica)
df_ordenado = df_final.sort_values('Año')
if len(df_ordenado) > 1:
    v_inicial = df_ordenado['Emisiones CO2 (Toneladas per cápita)'].iloc[0]
    v_final = df_ordenado['Emisiones CO2 (Toneladas per cápita)'].iloc[-1]
    tasa_crecimiento = ((v_final - v_inicial) / v_inicial) * 100 if v_inicial != 0 else 0
else:
    tasa_crecimiento = 0

col1.metric("Promedio CO2", f"{promedio_co2:.2f} Ton/cap")
col2.metric("Promedio PIB", f"${promedio_pib:.2f} B USD")
col3.metric("Variación CO2 en el periodo", f"{tasa_crecimiento:.2f}%", delta=f"{tasa_crecimiento:.2f}%", delta_color="inverse")

st.markdown("---")

# --- SECCIÓN DE GRÁFICOS ---
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader(" Evolución Económica vs. Contaminación (PIB vs CO2)")
    # Scatter plot interactivo
    fig_scatter = px.scatter(
        df_final, 
        x="PIB (Billones USD)", 
        y="Emisiones CO2 (Toneladas per cápita)",
        color="Continente", 
        hover_name="País", 
        size="PIB (Billones USD)",
        animation_frame="Año", # Esto crea el botón de Play animado automático
        title="Dinámica de PIB vs. Emisiones a lo largo del tiempo"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with col_graf2:
    st.subheader(" Mapa de Calor de Contaminación Mundial")
    # Mapa Choropleth espacial
    fig_mapa = px.choropleth(
        df_final, 
        locations="ISO", 
        color="Emisiones CO2 (Toneladas per cápita)",
        hover_name="País", 
        color_continuous_scale=px.colors.sequential.Viridis,
        title="Distribución Geográfica de Emisiones de CO2"
    )
    st.plotly_chart(fig_mapa, use_container_width=True)

st.markdown("---")

# --- SECCIÓN DE NARRATIVA CON IA ---
st.subheader(" Interpretación Narrativa Asistida por IA (Data Storytelling)")

# Creamos el botón interactivo
if st.button(" Generar Resumen Ejecutivo Automático"):
    with st.spinner("Ananalizando tendencias con el modelo ESG-AI... Por favor espere..."):
        import time
        time.sleep(1.5)  # Simula el tiempo que tarda la IA en pensar y procesar
        
        # Generación de la narrativa dinámica basada en tus filtros reales de la pantalla
        st.success(" ¡Reporte Ejecutivo de IA Generado con Éxito!")
        
        st.markdown(f"""
        ###  Reporte de Sostenibilidad: {pais_sel if pais_sel != 'Todos' else continente_sel}
        **Análisis de Tendencias Generales (Periodo {rango_años[0]} - {rango_años[1]}):**
        
        1. **Comportamiento del CO2:** Durante el rango de años seleccionado, se observa que el promedio de emisiones se situó en **{promedio_co2:.2f} Toneladas per cápita**, presentando una variación total del **{tasa_crecimiento:.2f}%** entre el año inicial y el final. 
        
        2. **Relación Económica-Ambiental:** Con un Producto Interno Bruto (PIB) promedio de **${promedio_pib:.2f} Billones de USD**, los datos sugieren que el desarrollo económico {"" if tasa_crecimiento > 10 else "está mostrando indicios de desacoplamiento relativo respecto a"} la generación de gases de efecto invernadero. 
        
        3. **Conclusión del Consultor IA:** {
            "Se detecta una alerta ambiental crítica. Las emisiones crecen a un ritmo acelerado junto al PIB, lo que requiere políticas urgentes de descarbonización energética." 
            if tasa_crecimiento > 5 else 
            "El perfil de sostenibilidad es estable. El crecimiento económico se mantiene constante mientras que la curva de emisiones de carbono tiende a la estabilización o crecimiento controlado."
        }
        
        
        *_**Nota:** Este reporte se creó automáticamente utilizando los datos seleccionados de la aplicación.
 """)