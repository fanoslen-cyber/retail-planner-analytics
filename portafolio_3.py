import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go



#& C:\Users\nelson\AppData\Local\Python\pythoncore-3.14-64\python.exe 
# -m streamlit run "C:\Users\nelson\Documents\PORTAFOLIO\PORTAFOLIO_3\portafolio_3.py"

# configuración interfaz
st.set_page_config(
    page_title="Retail Planner Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.title("📦Analisis y Proyeccion de ventas")
st.caption("Desarrollado por fabio Robayo")

# carga de datos 
@st.cache_data
def cargar_datos_locales():
    ruta_archivo = "DTV_OCT_25.xlsx"
    df = pd.read_excel(ruta_archivo, sheet_name="DATA MASTER")
    df['REFERENCIA'] = df['REFERENCIA'].astype(str)
    df['FECHA'] = pd.to_datetime(df["FECHA"])
    df['AÑO'] = df['FECHA'].dt.year
    df['MES_NUM'] = df['FECHA'].dt.month
    df['MES_NOMBRE'] = df['FECHA'].dt.strftime('%B')

    return df

# Mensaje de carga 
with st.spinner("Cargando Base de datos...."):
    try:
        df_ventas = cargar_datos_locales()
        st.success("Datos cargados con exito")
    except FileNotFoundError:
        st.error("❌No se encuentra el archivo")
        st.stop()

# Barra lateral 
st.sidebar.header("🎯 Filtros de negocio")

# filtro por equipo de ventas
lista_equipos = ["Todos"] + sorted(list(df_ventas['EQUIPO DE VENTAS'].dropna().unique()))
equipo_sel = st.sidebar.selectbox("Seleccionar Equipo de ventas", lista_equipos, key="f_equipo")

# filtro por año
lista_anios = ["Todos"] + sorted(list(df_ventas['AÑO'].dropna().unique()))
anio_sel = st.sidebar.selectbox("Seleccionar año", lista_anios, key="f_anio")

# filtro por departamento
lista_dptos = ["Todos"] + sorted(list(df_ventas['DEPARTAMENTO'].dropna().unique()))
depto_sel = st.sidebar.selectbox("Seleccionar departamento", lista_dptos, key="f_depto")

# Filtro por marca
lista_marcas = ["Todas"]+ sorted(list(df_ventas['MARCA'].dropna().unique()))
marca_sel = st.sidebar.selectbox("Seleccionar Marca", lista_marcas, key="f_marca")

# Aplicar logica de filtro
df_filtrado = df_ventas.copy()
if equipo_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado['EQUIPO DE VENTAS'] == equipo_sel]

if anio_sel !="Todos":
    df_filtrado = df_filtrado[df_filtrado['AÑO'] == anio_sel]

if depto_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado['DEPARTAMENTO'] == depto_sel]

if marca_sel !="Todas":
    df_filtrado = df_filtrado[df_filtrado['MARCA'] == (marca_sel)]

# Metricas Dinamicas 

col1, col2, col3, col4 = st.columns(4)

# Total transacciones
col1.metric("Transacciones de venta", f"{df_filtrado.shape[0]:,}")

# Productos unicos
col2.metric("Referencias unicas", f"{df_filtrado['REFERENCIA'].nunique():,}")

# cantidad total unidades vendidas
col3.metric("Total unidades vendidas", f"{int(df_filtrado['CANTIDAD'].sum()):,}")

# Monto total facturado
monto_total = df_filtrado['SUBTOTAL'].sum()
col4.metric("Monto total facturado", f"${monto_total/ 1e6:,.2f} M")

st.divider()


# validar estructura
st.subheader("📊 Analisis de ventas")
col_graf1, col_graf2 = st.columns(2)

# Grafico 1: Top 10 marcas
with col_graf1:
    top_marcas = (
        df_filtrado.groupby('MARCA')['SUBTOTAL']
        .sum()
        .reset_index()
        .sort_values(by='SUBTOTAL', ascending=True)
        .tail(10)
    )

    fig_marcas = px.bar(
        top_marcas,
        x='SUBTOTAL',
        y='MARCA',
        orientation='h',
        title="<b> Top 10 Marcas por Venta ($) </b>",
        text_auto='.2s',
        color='SUBTOTAL',
        color_continuous_scale='blues'
    )
    fig_marcas.update_layout(showlegend=False, xaxis_title="Venta Total ($)", yaxis_title="")
    st.plotly_chart(fig_marcas, width="stretch")

# grafico 2 tendencia temporal
with col_graf2:
    ventas_mes = (
        df_filtrado.groupby(['AÑO', 'MES_NUM', 'MES_NOMBRE'])['SUBTOTAL']
        .sum()
        .reset_index()
        .sort_values(by=['AÑO','MES_NUM'])
        )

fig_tendencia = px.line(
      ventas_mes,
      x='MES_NOMBRE',
      y='SUBTOTAL',
      color='AÑO',
      markers=True,
      title="<b> Comportamiento Mensual de Ventas ($)</b>",
      line_shape='spline'
)
fig_tendencia.update_layout(xaxis_title="Mes", yaxis_title="Venta Total ($)")
st.plotly_chart(fig_tendencia, width="stretch")

st.divider()

# Top 10 productos mas vedidos
st.subheader("🏅 Top 10 productos más Vendidos")

col_prod1, col_prod2 = st.columns(2)

# top 10 por $$$
with col_prod1:
    top_prod_monto = (
        df_filtrado.groupby(['REFERENCIA','DESCRIPCION'])['SUBTOTAL']
        .sum()
        .reset_index()
        .sort_values(by='SUBTOTAL', ascending=True)
        .tail(10)
    )

    fig_prod_monto = px.bar(
        top_prod_monto,
        x='SUBTOTAL',
        y='DESCRIPCION',
        orientation='h',
        title="<b> Top 10 productos por venta ($)<b>",
        text_auto='.2s',
        color='SUBTOTAL',
        color_continuous_scale='Greens',
        hover_data=['REFERENCIA']
    )
    fig_prod_monto.update_layout(showlegend=False, xaxis_title="Venta Total ($)", yaxis_title="")
    st.plotly_chart(fig_prod_monto, width= "stretch")


# Top 10 Unidades vendidas

with col_prod2:
    top_prod_cant = (
        df_filtrado.groupby(['REFERENCIA', 'DESCRIPCION'])['CANTIDAD']
        .sum()
        .reset_index()
        .sort_values(by='CANTIDAD', ascending=True)
        .tail(10)
    )

    fig_prod_cant = px.bar(
        top_prod_cant,
        x='CANTIDAD',
        y='DESCRIPCION',
        orientation='h',
        title= "<b> Top 10 productos por unidades <b>",
        text_auto=',.0f',
        color='CANTIDAD',
        color_continuous_scale='Oranges',
        hover_data=['REFERENCIA']
    )


fig_prod_cant.update_layout(showlegend=False, xaxis_title="Unidades Vendidas", yaxis_title="")
st.plotly_chart(fig_prod_cant, width="stretch")

st.divider()



# Proyeccion de ventas 
st.subheader("📉 Proyeccion de Ventas (6 meses)")

# Preparar datos 
df_prophet = (
    df_filtrado.groupby(pd.Grouper(key='FECHA', freq='ME'))['SUBTOTAL']
    .sum()
    .reset_index()
 )

# columnas segun las pide prophet
df_prophet = df_prophet.rename(columns={'FECHA':'ds', 'SUBTOTAL':'y'})

# Entrenar modelo
with st.spinner("Entrenando Modelo..."):
  from prophet import Prophet 

# configurar y entrenar
modelo = Prophet( 
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False
) 

modelo.fit(df_prophet)

# marco temporal 6 meses
futuro = modelo.make_future_dataframe(periods=6, freq='ME')
pronostico = modelo.predict(futuro)

# separar Historico para prafica
df_prophet['TIPO'] = 'Venta Real (Historica)'

# predicciones futuras
pronostico_futuro = pronostico.tail(6)[['ds', 'yhat']].rename(columns={'yhat': 'y'})
pronostico_futuro['TIPO'] = 'Proyeccion prophet (6 meses)'

# unir datos 
df_grafico_forecast = pd.concat([df_prophet,pronostico_futuro], ignore_index=True)

# Graficar en plotly
fig_forecast = px.line(
     df_grafico_forecast,
     x='ds',
     y='y',
     color='TIPO',
     markers=True,
     title="<b>Pronóstico de Ventas (prophet)<b>",
     color_discrete_map={
        'Venta Real (Historica)':'#1f77b4',
        'Proyeccion Prophet (6 meses)':'#ff7f0e'
    }
    )

fig_forecast.update_layout(
     xaxis_title="Fecha",
     yaxis_title="Venta Total ($)",
     hovermode="x unified"
 )

st.plotly_chart(fig_forecast, width="stretch")

# Metricas de la proyección 
total_proyectado = pronostico_futuro['y'].sum()
st.info(f"Venta estimada acumulada proximos 6 meses: ${total_proyectado / 1e6:,.2f} M")



st.subheader("🔍 Muestra base de datos")
st.dataframe(df_filtrado.head(10), width="stretch")