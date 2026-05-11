import streamlit as st
st.title("Proyecto final")

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from influxdb_client import InfluxDBClient


# -----------------------------
# CONFIGURACIÓN DE LA PÁGINA
# -----------------------------

st.set_page_config(
    page_title="Monitoreo de Planta Productiva",
    layout="wide"
)

st.title("Monitoreo de Sensores en Tiempo Real")
st.write("Dashboard con datos de InfluxDB para DHT22 y MPU6050")


# -----------------------------
# DATOS DE CONEXIÓN A INFLUXDB
# -----------------------------

URL = "https://us-east-1-1.aws.cloud2.influxdata.com"
ORG = "miguelcmo"
BUCKET = "iot_telemetry_data"

TOKEN = "EJwrNIOrygCc52EJm-H0NVuHwUapDRTUdEiJ4rCwz3H_cwi_APdfpViMMc9bmzfzcfg9dub8uibJw0fpekAIVQ=="


# -----------------------------
# CREAR CLIENTE DE INFLUXDB
# -----------------------------

client = InfluxDBClient(
    url=URL,
    token=TOKEN.strip(),
    org=ORG
)

query_api = client.query_api()


# -----------------------------
# MENÚ LATERAL
# -----------------------------

st.sidebar.header("Configuración")

rango_tiempo = st.sidebar.selectbox(
    "Selecciona el rango de tiempo",
    ["-1h", "-6h", "-12h", "-24h", "-48h"]
)

limite_temperatura = st.sidebar.number_input(
    "Límite de temperatura °C",
    value=24.0
)

limite_vibracion = st.sidebar.number_input(
    "Límite de vibración",
    value=7.9
)


# -----------------------------
# CONSULTAR DATOS DHT22
# -----------------------------

st.header("Sensor DHT22: Temperatura y Humedad")

query_dht22 = f'''
from(bucket: "{BUCKET}")
  |> range(start: {rango_tiempo})
  |> filter(fn: (r) => r._measurement == "environment")
  |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
'''

try:
    df_dht22 = query_api.query_data_frame(query_dht22)

    if isinstance(df_dht22, list):
        df_dht22 = pd.concat(df_dht22)

    df_dht22 = df_dht22[["_time", "temperature", "humidity"]]
    df_dht22["_time"] = pd.to_datetime(df_dht22["_time"])

    st.success("Datos del DHT22 cargados correctamente")

    st.subheader("Tabla de datos DHT22")
    st.dataframe(df_dht22)

    # -----------------------------
    # MÉTRICAS DHT22
    # -----------------------------

    temperatura_actual = df_dht22["temperature"].iloc[-1]
    humedad_actual = df_dht22["humidity"].iloc[-1]

    temperatura_promedio = df_dht22["temperature"].mean()
    temperatura_maxima = df_dht22["temperature"].max()
    temperatura_minima = df_dht22["temperature"].min()

    humedad_promedio = df_dht22["humidity"].mean()
    humedad_maxima = df_dht22["humidity"].max()
    humedad_minima = df_dht22["humidity"].min()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Temperatura actual", f"{temperatura_actual:.2f} °C")
    col2.metric("Temperatura promedio", f"{temperatura_promedio:.2f} °C")
    col3.metric("Temperatura máxima", f"{temperatura_maxima:.2f} °C")
    col4.metric("Temperatura mínima", f"{temperatura_minima:.2f} °C")

    col5, col6, col7, col8 = st.columns(4)

    col5.metric("Humedad actual", f"{humedad_actual:.2f} %")
    col6.metric("Humedad promedio", f"{humedad_promedio:.2f} %")
    col7.metric("Humedad máxima", f"{humedad_maxima:.2f} %")
    col8.metric("Humedad mínima", f"{humedad_minima:.2f} %")

    # -----------------------------
    # GRÁFICA TEMPERATURA
    # -----------------------------

    st.subheader("Temperatura en el tiempo")

    fig1, ax1 = plt.subplots(figsize=(12, 5))
    ax1.plot(df_dht22["_time"], df_dht22["temperature"])
    ax1.set_title("Temperatura en el tiempo")
    ax1.set_xlabel("Tiempo")
    ax1.set_ylabel("Temperatura °C")
    ax1.tick_params(axis="x", rotation=45)
    ax1.grid(True)

    st.pyplot(fig1)

    # -----------------------------
    # GRÁFICA HUMEDAD
    # -----------------------------

    st.subheader("Humedad en el tiempo")

    fig2, ax2 = plt.subplots(figsize=(12, 5))
    ax2.plot(df_dht22["_time"], df_dht22["humidity"])
    ax2.set_title("Humedad en el tiempo")
    ax2.set_xlabel("Tiempo")
    ax2.set_ylabel("Humedad %")
    ax2.tick_params(axis="x", rotation=45)
    ax2.grid(True)

    st.pyplot(fig2)

except Exception as e:
    st.error("Error al consultar los datos del DHT22")
    st.write(e)


# -----------------------------
# CONSULTAR DATOS MPU6050
# -----------------------------

st.header("Sensor MPU6050: Aceleración y Vibración")

query_mpu = f'''
from(bucket: "{BUCKET}")
  |> range(start: {rango_tiempo})
  |> filter(fn: (r) => r._measurement == "mpu6050")
  |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
'''

try:
    df_mpu = query_api.query_data_frame(query_mpu)

    if isinstance(df_mpu, list):
        df_mpu = pd.concat(df_mpu)

    df_mpu = df_mpu[["_time", "accel_x", "accel_y", "accel_z", "gyro_x", "gyro_y", "gyro_z"]]
    df_mpu["_time"] = pd.to_datetime(df_mpu["_time"])

    st.success("Datos del MPU6050 cargados correctamente")

    # -----------------------------
    # CALCULAR MAGNITUD
    # -----------------------------

    df_mpu["magnitud"] = np.sqrt(
        df_mpu["accel_x"]**2 +
        df_mpu["accel_y"]**2 +
        df_mpu["accel_z"]**2
    )

    st.subheader("Tabla de datos MPU6050")
    st.dataframe(df_mpu)

    # -----------------------------
    # MÉTRICAS MPU6050
    # -----------------------------

    magnitud_actual = df_mpu["magnitud"].iloc[-1]
    magnitud_promedio = df_mpu["magnitud"].mean()
    magnitud_maxima = df_mpu["magnitud"].max()
    magnitud_minima = df_mpu["magnitud"].min()

    col9, col10, col11, col12 = st.columns(4)

    col9.metric("Magnitud actual", f"{magnitud_actual:.2f}")
    col10.metric("Magnitud promedio", f"{magnitud_promedio:.2f}")
    col11.metric("Magnitud máxima", f"{magnitud_maxima:.2f}")
    col12.metric("Magnitud mínima", f"{magnitud_minima:.2f}")

    # -----------------------------
    # GRÁFICA ACELERACIÓN
    # -----------------------------

    st.subheader("Aceleración en los tres ejes")

    fig3, ax3 = plt.subplots(figsize=(12, 5))
    ax3.plot(df_mpu["_time"], df_mpu["accel_x"], label="accel_x")
    ax3.plot(df_mpu["_time"], df_mpu["accel_y"], label="accel_y")
    ax3.plot(df_mpu["_time"], df_mpu["accel_z"], label="accel_z")
    ax3.set_title("Aceleración en los tres ejes")
    ax3.set_xlabel("Tiempo")
    ax3.set_ylabel("Aceleración")
    ax3.tick_params(axis="x", rotation=45)
    ax3.legend()
    ax3.grid(True)

    st.pyplot(fig3)

    # -----------------------------
    # GRÁFICA MAGNITUD
    # -----------------------------

    st.subheader("Magnitud total de vibración")

    fig4, ax4 = plt.subplots(figsize=(12, 5))
    ax4.plot(df_mpu["_time"], df_mpu["magnitud"])
    ax4.set_title("Magnitud total de vibración")
    ax4.set_xlabel("Tiempo")
    ax4.set_ylabel("Magnitud")
    ax4.tick_params(axis="x", rotation=45)
    ax4.grid(True)

    st.pyplot(fig4)

except Exception as e:
    st.error("Error al consultar los datos del MPU6050")
    st.write(e)


# -----------------------------
# DETECCIÓN DE ANOMALÍAS
# -----------------------------

st.header("Detección de Anomalías")

try:
    anomalias_temperatura = df_dht22[df_dht22["temperature"] > limite_temperatura]
    anomalias_vibracion = df_mpu[df_mpu["magnitud"] > limite_vibracion]

    col13, col14 = st.columns(2)

    col13.metric(
        "Anomalías por temperatura",
        len(anomalias_temperatura)
    )

    col14.metric(
        "Anomalías por vibración",
        len(anomalias_vibracion)
    )

    # -----------------------------
    # TABLAS DE ANOMALÍAS
    # -----------------------------

    st.subheader("Anomalías de temperatura")
    st.dataframe(anomalias_temperatura[["_time", "temperature", "humidity"]])

    st.subheader("Anomalías de vibración")
    st.dataframe(anomalias_vibracion[["_time", "accel_x", "accel_y", "accel_z", "magnitud"]])

    # -----------------------------
    # GRÁFICA ANOMALÍAS TEMPERATURA
    # -----------------------------

    st.subheader("Gráfica de anomalías de temperatura")

    fig5, ax5 = plt.subplots(figsize=(12, 5))

    ax5.plot(
        df_dht22["_time"],
        df_dht22["temperature"],
        label="Temperatura"
    )

    ax5.scatter(
        anomalias_temperatura["_time"],
        anomalias_temperatura["temperature"],
        label="Anomalía"
    )

    ax5.axhline(
        y=limite_temperatura,
        linestyle="--",
        label="Límite"
    )

    ax5.set_title("Anomalías de temperatura")
    ax5.set_xlabel("Tiempo")
    ax5.set_ylabel("Temperatura °C")
    ax5.tick_params(axis="x", rotation=45)
    ax5.legend()
    ax5.grid(True)

    st.pyplot(fig5)

    # -----------------------------
    # GRÁFICA ANOMALÍAS VIBRACIÓN
    # -----------------------------

    st.subheader("Gráfica de anomalías de vibración")

    fig6, ax6 = plt.subplots(figsize=(12, 5))

    ax6.plot(
        df_mpu["_time"],
        df_mpu["magnitud"],
        label="Magnitud"
    )

    ax6.scatter(
        anomalias_vibracion["_time"],
        anomalias_vibracion["magnitud"],
        label="Anomalía"
    )

    ax6.axhline(
        y=limite_vibracion,
        linestyle="--",
        label="Límite"
    )

    ax6.set_title("Anomalías de vibración")
    ax6.set_xlabel("Tiempo")
    ax6.set_ylabel("Magnitud")
    ax6.tick_params(axis="x", rotation=45)
    ax6.legend()
    ax6.grid(True)

    st.pyplot(fig6)

except Exception as e:
    st.error("No se pudieron calcular las anomalías")
    st.write(e)

