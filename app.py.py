# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
import random

# ==============================================
# CONFIGURACIÓN DE LA PÁGINA
# ==============================================
# Configura el título de la pestaña del navegador y el icono
st.set_page_config(
    page_title="AquaCore App",
    page_icon="💧",
    layout="centered", # Centrado para simular una pantalla de móvil
    initial_sidebar_state="collapsed"
)

# ==============================================
# 1. FUNCIÓN: SIMULADOR DE HARDWARE (Los Aretes)
# ==============================================
# Esta función simula que el hardware de los aretes envía datos por Bluetooth.
# Genera números aleatorios para baterías y sensores biométricos.
def get_simulated_earring_data():
    # Simulamos niveles de batería (entre 50% y 100%)
    bat_left = random.randint(80, 100)
    bat_right = random.randint(75, 95)
    bat_case = random.randint(50, 100)

    # Simulamos biometría (lo que "sienten" los aretes en el lóbulo)
    # hydration_index: un número del 0 al 100. Si es bajo, simula deshidratación.
    hydration_index = random.randint(30, 100)
    stress_level = random.randint(10, 90)
    # skin_temp: temperatura corporal simulada en grados Celsius
    skin_temp = round(random.uniform(36.1, 37.5), 1)

    # Devuelve todos estos datos simulados al resto de la app
    return bat_left, bat_right, bat_case, hydration_index, stress_level, skin_temp

# ==============================================
# 2. GESTIÓN DE ESTADO (La "Memoria" de la App)
# ==============================================
# Streamlit se reinicia con cada clic. Usamos 'st.session_state' para
# recordar datos importantes entre recargas, como cuánta agua has bebido.

# Si no existe el contador de agua, lo inicializamos en 0
if 'water_intake' not in st.session_state:
    st.session_state['water_intake'] = 0
# Si no existe la meta diaria, la fijamos en 2500 ml (2.5 Litros)
if 'water_goal' not in st.session_state:
    st.session_state['water_goal'] = 2500

# Función que se ejecuta al pulsar los botones de añadir agua.
# Suma la cantidad y muestra un pequeño mensaje emergente (toast).
def add_water(amount):
    st.session_state['water_intake'] += amount
    try:
        st.toast(f"¡Registrados +{amount}ml! 💧")
    except:
        # En algunas versiones viejas de Streamlit esto puede fallar, lo ignoramos.
        pass

# ==============================================
# 3. INTERFAZ DE USUARIO - EL DASHBOARD PRINCIPAL
# ==============================================

# --- CABECERA: ESTADO DEL HARDWARE ---
# Llamamos a la función simuladora para obtener datos "frescos" de los aretes
bl, br, bc, hydro_idx, stress, temp = get_simulated_earring_data()

st.title("💧 AquaCore Hub")
st.caption(f"Sincronizado con tus Aretes Inteligentes")

# Mostramos los niveles de batería en tres columnas
col1, col2, col3 = st.columns(3)
col1.metric("Arete Izq.", f"{bl}% 🔋")
col2.metric("Arete Der.", f"{br}% 🔋")
col3.metric("Estuche 🍎", f"{bc}% 🔋")

st.divider() # Línea separadora visual

# --- SECCIÓN: BIOMETRÍA (Lo que los aretes "sienten") ---
st.subheader("📡 Estado Biométrico (Simulado)")

# Lógica de alerta: Si el índice de hidratación simulado es menor a 50,
# mostramos una advertencia roja. Si no, un mensaje verde de éxito.
if hydro_idx < 50:
    st.error(f"⚠️ ALERTA HÁPTICA EN ARETE: Signos de deshidratación detectados (Índice: {hydro_idx}/100). ¡Toma agua!", icon="🚨")
else:
    st.success(f"✅ Biometría estable. Los sensores de los aretes indican buena hidratación (Índice: {hydro_idx}/100).", icon="✨")

# Un bloque expandible para ver detalles técnicos si el usuario quiere
with st.expander("Ver detalles técnicos de sensores"):
    c_a, c_b = st.columns(2)
    c_a.metric("Nivel de Estrés", f"{stress}/100")
    c_b.metric("Temp. Piel del lóbulo", f"{temp}°C")

st.divider()

# --- MÓDULO AQUA (HIDRATACIÓN) ---
st.header("💧 Módulo Aqua")

# 1. Cálculo del progreso del agua
# Dividimos lo bebido entre la meta. Usamos min(..., 1.0) para que no pase del 100%.
progress_water = min(st.session_state['water_intake'] / st.session_state['water_goal'], 1.0)
# Calculamos cuánto falta, asegurando que no sea negativo con max(..., 0)
remaining = st.session_state['water_goal'] - st.session_state['water_intake']

# 2. Barra de progreso AGUA (CORREGIDO: Texto para aretes)
st.progress(progress_water, text=f"Tu progreso diario Aqua está al {int(progress_water*100)}%")
# Texto descriptivo debajo de la barra
st.write(f"Has bebido: **{st.session_state['water_intake']} ml** | Faltan: **{max(remaining, 0)} ml**")

# 3. Botones para registrar agua
# Usamos columnas para ponerlos uno al lado del otro
col_w1, col_w2 = st.columns(2)
with col_w1:
    # Botón de vaso pequeño (llama a la función add_water con 250)
    st.button("🥤 Vaso (+250ml)", on_click=add_water, args=(250,), use_container_width=True)
with col_w2:
    # Botón de botella (llama a la función add_water con 500)
    st.button("🚰 Botella (+500ml)", on_click=add_water, args=(500,), use_container_width=True)

st.divider()

# --- MÓDULO MANZANA (NUTRICIÓN) ---
st.header("🍎 Módulo Manzana")
# (CORREGIDO: Texto genérico de meta, no dice anillo)
st.write("Marca tus hábitos de hoy para completar tu meta nutricional:")

# 1. Los checkboxes (casillas de verificación)
# Cada variable (check1, check2, check3) será True si está marcada, False si no.
check1 = st.checkbox("Comí fruta o verdura fresca")
check2 = st.checkbox("Elegí agua en lugar de soda")
check3 = st.checkbox("Tuve una comida balanceada")

# 2. NUEVO: Cálculo del progreso de nutrición
# En Python, True se comporta como 1 y False como 0.
# Al sumarlos, obtenemos cuántas casillas se han marcado (ej: 0, 1, 2 o 3).
nutrition_score = check1 + check2 + check3

# Calculamos el porcentaje (la puntuación dividida entre el total de 3 metas)
nutrition_progress = nutrition_score / 3.0

# 3. NUEVO: Barra de progreso MANZANA
# Esta barra muestra visualmente qué porcentaje de las 3 tareas has hecho.
st.progress(nutrition_progress, text=f"Progreso de nutrición: {int(nutrition_progress*100)}% ({nutrition_score}/3 metas)")

# 4. Celebración si completas las 3 metas
# Si la puntuación es exactamente 3, soltamos globos y mostramos mensaje de éxito.
if nutrition_score == 3:
    st.balloons()
    # (CORREGIDO: Texto de meta completada)
    st.success("¡Felicidades! Meta Manzana completada.")

# --- PIE DE PÁGINA ---
st.divider()
# (CORREGIDO: Mención final a los Aretes)
st.caption("Prototipo AquaCore (Aretes Inteligentes) - Ejecutándose con Streamlit")
