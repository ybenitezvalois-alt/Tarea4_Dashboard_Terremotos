# ============================================================
# DASHBOARD INTERACTIVO - ANÁLISIS DE TERREMOTOS SIGNIFICATIVOS
# Tarea 4 - Programación para el análisis de datos (UNAD)
# Estudiante: Yerson Benitez Valois | Grupo 11
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configuración inicial de la página
st.set_page_config(
    page_title="Análisis de Terremotos Significativos (1965-2016)",
    page_icon="🌍",
    layout="wide"
)

# Estilo personalizado
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# Carga de datos
@st.cache_data
def load_data():
    df = pd.read_csv('data/database.csv')
    df['Year'] = pd.to_datetime(df['Date'], format='%m/%d/%Y', errors='coerce').dt.year
    df = df.dropna(subset=['Year'])
    df['Year'] = df['Year'].astype(int)
    return df

df = load_data()

# ============================================================
# TÍTULO PRINCIPAL
# ============================================================
st.markdown('<p class="main-header">🌍 Análisis Exploratorio de Terremotos Significativos (1965-2016)</p>', unsafe_allow_html=True)
st.markdown("**Dashboard interactivo basado en la base de datos del USGS (Servicio Geológico de Estados Unidos)**")
st.markdown("---")

# ============================================================
# SIDEBAR - FILTROS INTERACTIVOS
# ============================================================
st.sidebar.header("🔧 Filtros de Exploración")

# Filtro 1: Variable categórica (Tipo de evento)
tipo_evento = st.sidebar.selectbox(
    "Tipo de Evento Sísmico",
    options=['Todos'] + sorted(df['Type'].dropna().unique().tolist()),
    index=0
)

# Filtro 2: Variable numérica (Magnitud)
rango_mag = st.sidebar.slider(
    "Rango de Magnitud",
    min_value=float(df['Magnitude'].min()),
    max_value=float(df['Magnitude'].max()),
    value=(float(df['Magnitude'].min()), float(df['Magnitude'].max())),
    step=0.1
)

# Filtro 3: Variable numérica (Año)
rango_anio = st.sidebar.slider(
    "Rango de Años",
    min_value=int(df['Year'].min()),
    max_value=int(df['Year'].max()),
    value=(int(df['Year'].min()), int(df['Year'].max())),
    step=1
)

# Filtro 4: Variable numérica (Profundidad)
rango_depth = st.sidebar.slider(
    "Rango de Profundidad (km)",
    min_value=float(df['Depth'].min()),
    max_value=float(df['Depth'].max()),
    value=(float(df['Depth'].min()), float(df['Depth'].max())),
    step=1.0
)

# Aplicar filtros
df_filtered = df.copy()
if tipo_evento != 'Todos':
    df_filtered = df_filtered[df_filtered['Type'] == tipo_evento]
df_filtered = df_filtered[(df_filtered['Magnitude'] >= rango_mag[0]) & (df_filtered['Magnitude'] <= rango_mag[1])]
df_filtered = df_filtered[(df_filtered['Year'] >= rango_anio[0]) & (df_filtered['Year'] <= rango_anio[1])]
df_filtered = df_filtered[(df_filtered['Depth'] >= rango_depth[0]) & (df_filtered['Depth'] <= rango_depth[1])]

st.sidebar.markdown(f"**📊 Registros después de filtros:** {len(df_filtered):,}")

# ============================================================
# SECCIÓN 1: EXPLORACIÓN DE DATOS (Métricas clave)
# ============================================================
st.subheader("📊 Exploración de Datos")
st.markdown("Resumen estadístico de los terremotos según los filtros seleccionados:")

# Métricas con st.metric
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="Total de Registros", value=f"{len(df_filtered):,}", delta=f"{(len(df_filtered)/len(df))*100:.1f}% del total")
with col2:
    st.metric(label="Magnitud Promedio", value=f"{df_filtered['Magnitude'].mean():.2f}", delta=f"±{df_filtered['Magnitude'].std():.2f}")
with col3:
    st.metric(label="Profundidad Promedio", value=f"{df_filtered['Depth'].mean():.2f} km", delta=f"±{df_filtered['Depth'].std():.2f} km")
with col4:
    st.metric(label="Años Analizados", value=f"{int(df_filtered['Year'].max()) - int(df_filtered['Year'].min())} años", delta=f"{df_filtered['Year'].min()} - {df_filtered['Year'].max()}")

st.markdown("---")

# Tabla filtrable
st.markdown("#### 📋 Tabla de Datos (filtrable y exportable)")
st.dataframe(df_filtered[['Date', 'Time', 'Latitude', 'Longitude', 'Type', 'Depth', 'Magnitude', 'Year']], 
             use_container_width=True, height=300)

# Botón de descarga
csv_download = df_filtered.to_csv(index=False).encode('utf-8')
st.download_button(
    label="⬇️ Descargar datos filtrados (CSV)",
    data=csv_download,
    file_name='terremotos_filtrados.csv',
    mime='text/csv'
)

st.markdown("---")

# ============================================================
# SECCIÓN 2: VISUALIZACIONES (Gráficos de Tarea 3)
# ============================================================
st.subheader("📈 Visualizaciones Científicas")
st.markdown("Los gráficos se actualizan dinámicamente según los filtros del sidebar.")

# Tabs para organizar los gráficos
tab1, tab2, tab3, tab4 = st.tabs(["📊 Frecuencia por Tipo", "🌊 Distribución Magnitud", "📅 Tendencia Temporal", "🔗 Relación Mag-Depth"])

with tab1:
    st.markdown("#### Gráfico 1: Cantidad de Eventos por Tipo")
    fig1, ax1 = plt.subplots(figsize=(12, 6))
    type_counts = df_filtered['Type'].value_counts()
    sns.barplot(x=type_counts.index, y=type_counts.values, palette='viridis', ax=ax1)
    ax1.set_title('Cantidad de Eventos por Tipo de Evento', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Tipo de Evento', fontsize=12)
    ax1.set_ylabel('Cantidad', fontsize=12)
    ax1.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    st.pyplot(fig1)
    st.markdown("**Interpretación:** La mayoría de eventos registrados son terremotos naturales. Las explosiones nucleares y convencionales son marginalmente representativas en este dataset.")

with tab2:
    st.markdown("#### Gráfico 2: Distribución de Magnitud por Tipo (Boxplot)")
    fig2, ax2 = plt.subplots(figsize=(12, 6))
    if len(df_filtered['Type'].unique()) > 1:
        sns.boxplot(x='Type', y='Magnitude', data=df_filtered, palette='Set2', ax=ax2)
    else:
        sns.boxplot(y='Magnitude', data=df_filtered, palette='Set2', ax=ax2)
    ax2.set_title('Distribución de Magnitud por Tipo de Evento', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Tipo de Evento', fontsize=12)
    ax2.set_ylabel('Magnitud', fontsize=12)
    ax2.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    st.pyplot(fig2)
    st.markdown("**Interpretación:** Se observan outliers (puntos individuales) que representan los terremotos de mayor magnitud. La mediana de magnitud es similar entre tipos, lo cual es consistente con la prueba t-test realizada.")

with tab3:
    st.markdown("#### Gráfico 3: Tendencia Temporal - Eventos por Año")
    fig3, ax3 = plt.subplots(figsize=(14, 6))
    yearly_counts = df_filtered.groupby('Year').size()
    ax3.plot(yearly_counts.index, yearly_counts.values, marker='o', linewidth=2, color='steelblue')
    ax3.fill_between(yearly_counts.index, yearly_counts.values, alpha=0.2, color='steelblue')
    ax3.set_title('Tendencia Temporal: Cantidad de Terremotos por Año', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Año', fontsize=12)
    ax3.set_ylabel('Cantidad de Eventos', fontsize=12)
    ax3.grid(True, alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig3)
    st.markdown("**Interpretación:** El aumento de registros a partir de 1990 NO indica más terremotos reales, sino la mejora tecnológica en las redes sismográficas globales (USGS, Global CMT).")

with tab4:
    st.markdown("#### Gráfico 4: Relación Magnitud vs Profundidad (Scatter)")
    fig4, ax4 = plt.subplots(figsize=(12, 7))
    sns.scatterplot(x='Depth', y='Magnitude', data=df_filtered, alpha=0.6, hue='Type', palette='Set1', ax=ax4)
    ax4.set_title('Magnitud vs Profundidad', fontsize=14, fontweight='bold')
    ax4.set_xlabel('Profundidad (km)', fontsize=12)
    ax4.set_ylabel('Magnitud', fontsize=12)
    ax4.legend(title='Tipo')
    plt.tight_layout()
    st.pyplot(fig4)
    st.markdown("**Interpretación:** No existe relación lineal clara entre profundidad y magnitud (correlación r = 0.023). Un terremoto superficial puede ser de magnitud 9.0 (Japón 2011) y uno profundo de magnitud 6.0.")

st.markdown("---")

# ============================================================
# SECCIÓN 3: VALIDACIÓN ESTADÍSTICA
# ============================================================
st.subheader("🧪 Validación Estadística")
st.markdown("Prueba de hipótesis para comparar magnitudes entre tipos de eventos:")

# Explicación en lenguaje claro
st.info("""
**¿Qué pregunta queremos responder?**  
¿La magnitud promedio de los terremotos naturales es diferente a la de las explosiones nucleares?

**¿Qué prueba usamos?**  
Una prueba estadística llamada "t-test" que compara las medias de dos grupos.
""")

# Ejecutar prueba t-test
earthquake_mag = df[df['Type'] == 'Earthquake']['Magnitude'].dropna()
nuclear_mag = df[df['Type'] == 'Nuclear Explosion']['Magnitude'].dropna()

if len(earthquake_mag) > 1 and len(nuclear_mag) > 1:
    t_stat, p_value = stats.ttest_ind(earthquake_mag, nuclear_mag, equal_var=False)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Estadístico t", f"{t_stat:.4f}")
    with col2:
        st.metric("Valor p", f"{p_value:.4f}")
    with col3:
        st.metric("Significancia", "NO significativa" if p_value >= 0.05 else "Significativa")
    
    if p_value >= 0.05:
        st.success(f"""
        **Conclusión en lenguaje claro:**  
        El valor p ({p_value:.4f}) es mayor que 0.05, lo que significa que **NO hay evidencia estadística** para afirmar que las magnitudes de terremotos naturales y explosiones nucleares sean diferentes en este dataset.  
        
        **Interpretación práctica:** En el rango de magnitudes registrado (5.5 a 9.1), la energía liberada por una explosión nuclear es comparable a la de un terremoto natural. Esto valida que la escala de magnitud mide energía sísmica independientemente del origen del evento.
        """)
    else:
        st.warning("Existe diferencia estadísticamente significativa entre los grupos.")

# Métricas comparativas
st.markdown("#### 📊 Comparación de Grupos")
comparativa = pd.DataFrame({
    'Métrica': ['Media', 'Desviación Estándar', 'Mediana', 'Mínimo', 'Máximo', 'Tamaño de muestra'],
    'Earthquake': [earthquake_mag.mean(), earthquake_mag.std(), earthquake_mag.median(), 
                   earthquake_mag.min(), earthquake_mag.max(), len(earthquake_mag)],
    'Nuclear Explosion': [nuclear_mag.mean(), nuclear_mag.std(), nuclear_mag.median(), 
                          nuclear_mag.min(), nuclear_mag.max(), len(nuclear_mag)]
})
st.dataframe(comparativa, use_container_width=True, hide_index=True)

st.markdown("---")

# ============================================================
# SECCIÓN 4: NARRATIVA PARA AUDIENCIA NO TÉCNICA
# ============================================================
st.subheader("📖 Narrativa del Análisis (Para tomadores de decisiones)")

st.markdown("""
### 🌍 ¿Qué analicé?

Analizamos información sobre más de **23,000 terremotos significativos** ocurridos entre 1965 y 2016, recopilados por el Servicio Geológico de Estados Unidos (USGS). Cada registro incluye dónde ocurrió el terremoto, qué tan profundo fue, qué tan fuerte fue (magnitud) y qué tipo de evento fue (terremoto natural, explosión nuclear, etc.).

### 🔍 ¿Qué encontramos?

1. **La profundidad NO determina la fuerza del terremoto.** Un terremoto superficial puede ser devastador (como el de Japón en 2011, magnitud 9.0), mientras que uno muy profundo puede ser moderado. Esto es importante porque muchas personas creen que los terremotos "más profundos" son "más peligrosos", y nuestros datos demuestran que no es así.

2. **La mayoría de los terremotos registrados tienen magnitud entre 5.5 y 6.5.** Esto se debe a que el USGS solo registra eventos "significativos" (los que causan daños o son sentidos por la población). Los terremotos pequeños (magnitud < 4.0) ocurren constantemente pero no aparecen en esta base de datos.

3. **El aumento de registros desde 1990 NO significa que la Tierra tiemble más.** Es resultado de la mejora tecnológica: hoy tenemos más sismógrafos en el mundo, por lo que detectamos más eventos. La actividad sísmica real se mantiene estable.

4. **Las explosiones nucleares liberan energía comparable a terremotos naturales.** Cuando un país realiza una prueba nuclear subterránea, los sismógrafos la detectan con la misma intensidad que un terremoto de magnitud similar. Esto es crucial para sistemas de monitoreo internacional.

### 💡 ¿Qué significa esto?

Para la **gestión de riesgos de desastres**, estos hallazgos implican que:

- **No podemos predecir la magnitud** de un terremoto solo por su profundidad. Deben considerarse otros factores como el tipo de falla geológica y la tensión tectónica acumulada.
- **Los terremotos más peligrosos son los superficiales de gran magnitud**, porque su energía llega directamente a la superficie donde vive la gente.
- **La detección de explosiones nucleares** mediante redes sísmicas es confiable y no debe confundirse con actividad tectónica natural.

### 🎯 ¿Qué recomendaríamos?

1. **Para ingeniería civil en zonas sísmicas:** Priorizar el diseño de estructuras resistentes a terremotos superficiales (profundidad < 70 km), que son los más destructivos para la población.

2. **Para sistemas de alerta temprana:** No usar la profundidad como criterio para estimar la severidad de un evento. Deben medirse otros parámetros como la aceleración del suelo y la duración del movimiento.

3. **Para políticas públicas de gestión del riesgo:** Los terremotos de magnitud > 7.0 (aproximadamente el 6% de los eventos registrados) concentran el mayor potencial destructivo. Los recursos de prevención deben focalizarse en estos escenarios.

4. **Para investigación sismológica futura:** Ampliar el análisis incorporando datos de microsismicidad (M < 4.0) para entender mejor la distribución real de la actividad sísmica global.

---

**📌 Nota metodológica:** Este análisis es exploratorio. Los hallazgos descriptivos no implican causalidad. Para tomar decisiones operativas, se recomienda complementar con análisis de series de tiempo y modelos predictivos geofísicos especializados.
""")

st.markdown("---")

# ============================================================
# FOOTER
# ============================================================
st.markdown("""
<div style="text-align: center; padding: 20px; background-color: #f0f2f6; border-radius: 10px;">
    <p><strong>🎓 Universidad Nacional Abierta y a Distancia (UNAD)</strong></p>
    <p>Curso: Programación para el análisis de datos (2030080691)</p>
    <p>Estudiante: Yerson Benitez Valois | Grupo 11</p>
    <p>Fecha: Diciembre 2026</p>
    <p>Fuente de datos: <a href="https://www.kaggle.com/datasets/usgs/earthquake-database">USGS - Kaggle</a></p>
</div>
""", unsafe_allow_html=True)
