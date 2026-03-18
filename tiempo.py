import streamlit as st
import requests
from datetime import datetime

# ⚙️ Configuración
st.set_page_config(page_title="Planificador de vuelos con clima", layout="centered")

st.title("🚁 Planificador de vuelos con clima (Forecast)")
st.write("Evalúa condiciones futuras para operaciones con drones")

API_KEY = "a42a7772838ea424ce2a0e4582bec178"

# 📍 Inputs
comuna = st.text_input("📍 Comuna")
zona = st.text_input("🗺️ Zona o línea a inspeccionar")
fecha = st.date_input("📅 Fecha de operación")

# 🔍 Obtener forecast (5 días)
def obtener_forecast(ciudad):
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={ciudad},CL&appid={API_KEY}&units=metric&lang=es"
    r = requests.get(url)
    return r.json() if r.status_code == 200 else None

# 🚁 Evaluación
def evaluar_vuelo(clima):
    lluvia = clima.get("rain", {}).get("3h", 0)
    viento = clima["wind"]["speed"]
    nubes = clima["clouds"]["all"]

    if lluvia > 0:
        return "🚫 NO VOLAR", "Pronóstico de lluvia"
    elif viento > 8:
        return "⚠️ PRECAUCIÓN", f"Viento alto: {viento} m/s"
    elif nubes > 90:
        return "⚠️ PRECAUCIÓN", "Alta nubosidad"
    else:
        return "✅ SEGURO", "Condiciones favorables"

# ▶️ Botón
if st.button("🔍 Evaluar condiciones futuras"):

    if comuna and zona:

        with st.spinner("Consultando pronóstico... 🌦️"):
            data = obtener_forecast(comuna)

        if data:

            fecha_str = fecha.strftime("%Y-%m-%d")

            # Buscar la fecha más cercana
            pronosticos = data["list"]

            seleccionado = None

            for p in pronosticos:
                if fecha_str in p["dt_txt"]:
                    seleccionado = p
                    break

            if seleccionado:

                estado, motivo = evaluar_vuelo(seleccionado)

                # 📊 Datos
                st.subheader(f"📍 Pronóstico en {comuna} para {fecha_str}")
                st.write(f"🌡️ Temp: {seleccionado['main']['temp']} °C")
                st.write(f"💨 Viento: {seleccionado['wind']['speed']} m/s")
                st.write(f"☁️ Estado: {seleccionado['weather'][0]['description']}")
                st.write(f"🌫️ Nubosidad: {seleccionado['clouds']['all']}%")

                # 🚁 Decisión
                st.subheader("🚁 Decisión operativa")

                if "NO VOLAR" in estado:
                    st.error(f"{estado} - {motivo}")
                elif "PRECAUCIÓN" in estado:
                    st.warning(f"{estado} - {motivo}")
                else:
                    st.success(f"{estado} - {motivo}")

                # 📋 Acción
                st.markdown("### 📋 Acción recomendada")

                if "NO VOLAR" in estado:
                    st.error(f"🔴 Suspender operación en {zona}")
                elif "PRECAUCIÓN" in estado:
                    st.warning(f"🟡 Evaluar condiciones en terreno en {zona}")
                else:
                    st.success(f"🟢 Ejecutar inspección en {zona}")

            else:
                st.warning("⚠️ No hay datos exactos para esa fecha (máximo 5 días)")

        else:
            st.error("❌ Error al obtener forecast")

    else:
        st.warning("⚠️ Completa comuna y zona")