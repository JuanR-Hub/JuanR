import streamlit as st
st.title("Proyecto final")

st.title(" Consulta Últimos Datos")
from influxdb_client import InfluxDBClient

URL = "https://us-east-1-1.aws.cloud2.influxdata.com"
ORG = "miguelcmo"
BUCKET = "iot_telemetry_data"

TOKEN = "EJwrNIOrygCc52EJm-H0NVuHwUapDRTUdEiJ4rCwz3H_cwi_APdfpViMMc9bmzfzcfg9dub8uibJw0fpekAIVQ=="

client = InfluxDBClient(
    url=URL,
    token=TOKEN.strip(),
    org=ORG
)

query_api = client.query_api()

print("Cliente creado")

