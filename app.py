import streamlit as st
import streamlit.components.v1 as components
import base64
import pandas as pd
import model
import numpy as np
from sklearn.linear_model import LinearRegression
from PIL import Image
from io import BytesIO

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(layout="wide", page_title="Smart HVAC Digital Twin")

# ---------------------------------------------------
# SESSION STATES
# ---------------------------------------------------
if "system_state" not in st.session_state:
    st.session_state.system_state = "IDLE"

if "last_inputs" not in st.session_state:
    st.session_state.last_inputs = (0, 30, 0, 25)  # (r1_occ, r1_temp, r2_occ, r2_temp)

# ---------------------------------------------------
# ML MODEL FUNCTION
# ---------------------------------------------------
model_ml = model.model


# Model parameters
intercept = model_ml.intercept_

coeff_temp = model_ml.coef_[0]

coeff_occ = model_ml.coef_[1]


# ---------------------------------------------------
# PREDICT BASELINE ENERGY
# ---------------------------------------------------

def predict_baseline_energy(o1, t1, o2, t2):

    # Model input order:
    # Outdoor Temperature, Occupancy

    data = np.array([
        [t1, o1],
        [t2, o2]
    ])

    predictions = model_ml.predict(data)

    return np.sum(predictions)


def predict_baseline_energy(o1,t1,o2,t2):
    data=np.array([[o1,t1],[o2,t2]])
    return np.sum(model_ml.predict(data))

# ---------------------------------------------------
# HVAC LOGIC
# ---------------------------------------------------
def optimize_logic(occ,temp):
    light = occ > 0
    fan = temp > 25 and occ > 0
    ac = (temp > 30 and occ > 0)
    return light,fan,ac

def calc_optimized_energy(l,f,a):
    return (0.1 if l else 0)+(0.2 if f else 0)+(1.5 if a else 0)

def get_tag_text(l,f,a):
    txt=[]
    if l: txt.append("💡 Light ON")
    if f: txt.append("🌀 Fan ON")
    if a: txt.append("❄️ AC Cooling")
    return "<br>".join(txt) if txt else "Idle"

def get_dynamic_style(l,f,a):
    if a:
        return "radial-gradient(circle, rgba(0,145,234,0.4) 0%, transparent 70%)","rgba(0,115,200,0.9)"
    if l:
        return "radial-gradient(circle, rgba(255,215,0,0.4) 0%, transparent 70%)","rgba(218,165,32,0.9)"
    if f:
        return "radial-gradient(circle, rgba(0,200,83,0.3) 0%, transparent 70%)","rgba(0,150,60,0.9)"
    return "transparent","rgba(100,100,100,0.8)"

# ---------------------------------------------------
# COOLING TIME
# ---------------------------------------------------
def estimate_cooling_time(temp):
    target=24
    cooling_rate=0.25
    if temp<=target:
        return 0
    return round((temp-target)/cooling_rate)

# ---------------------------------------------------
# SIDEBAR INPUT
# ---------------------------------------------------
st.sidebar.header("🛠 Control Panel")

# Lock occupancy after RUN; temperature editable only in PAUSED
if st.session_state.system_state == "RUNNING":
    r1_occ_input = st.sidebar.number_input(
        "Room 1 Occupancy", 0, 10, st.session_state.last_inputs[0], disabled=True
    )
    r2_occ_input = st.sidebar.number_input(
        "Room 2 Occupancy", 0, 10, st.session_state.last_inputs[2], disabled=True
    )
    r1_temp_input = st.sidebar.number_input(
        "Room 1 Temperature", 15, 45, st.session_state.last_inputs[1], disabled=True
    )
    r2_temp_input = st.sidebar.number_input(
        "Room 2 Temperature", 15, 45, st.session_state.last_inputs[3], disabled=True
    )
elif st.session_state.system_state == "PAUSED":
    # Occupancy locked, temperature editable
    r1_occ_input = st.sidebar.number_input(
        "Room 1 Occupancy", 0, 10, st.session_state.last_inputs[0], disabled=True
    )
    r2_occ_input = st.sidebar.number_input(
        "Room 2 Occupancy", 0, 10, st.session_state.last_inputs[2], disabled=True
    )
    r1_temp_input = st.sidebar.number_input(
        "Room 1 Temperature", 15, 45, st.session_state.last_inputs[1], disabled=False
    )
    r2_temp_input = st.sidebar.number_input(
        "Room 2 Temperature", 15, 45, st.session_state.last_inputs[3], disabled=False
    )
else:
    # IDLE state, both editable
    r1_occ_input = st.sidebar.number_input("Room 1 Occupancy",0,10,0)
    r1_temp_input = st.sidebar.number_input("Room 1 Temperature",15,45,30)
    r2_occ_input = st.sidebar.number_input("Room 2 Occupancy",0,10,0)
    r2_temp_input = st.sidebar.number_input("Room 2 Temperature",15,45,25)

# ---------------------------------------------------
# BUTTON STATE LOGIC
# ---------------------------------------------------
state = st.session_state.system_state
run_disabled = state != "IDLE"
pause_disabled = state != "RUNNING"
continue_disabled = state != "PAUSED"
stop_disabled = state == "IDLE"

run = st.sidebar.button("⚡ Run Optimization", disabled=run_disabled)
pause = st.sidebar.button("⏸ Pause", disabled=pause_disabled)
cont = st.sidebar.button("▶ Continue", disabled=continue_disabled)
stop = st.sidebar.button("⛔ Stop", disabled=stop_disabled)

current_inputs=(r1_occ_input,r1_temp_input,r2_occ_input,r2_temp_input)

# ---------------------------------------------------
# BUTTON CONTROLS
# ---------------------------------------------------
if run:
    if r1_occ_input == 0 and r2_occ_input == 0:
        st.sidebar.error("⚠ Enter occupancy count before running!")
    else:
        st.session_state.system_state="RUNNING"
        st.session_state.last_inputs=current_inputs
        st.rerun()

if pause:
    st.session_state.system_state="PAUSED"
    st.rerun()

if cont:
    st.session_state.system_state="RUNNING"
    # Update last_inputs with new temperature but keep occupancy same
    st.session_state.last_inputs = (
        st.session_state.last_inputs[0], r1_temp_input,
        st.session_state.last_inputs[2], r2_temp_input
    )
    st.rerun()

if stop:
    st.session_state.system_state="IDLE"
    st.rerun()

# ---------------------------------------------------
# PARAMETERS USED BY SYSTEM
# ---------------------------------------------------
if st.session_state.system_state in ["RUNNING","PAUSED"]:
    r1_occ,r1_temp,r2_occ,r2_temp = st.session_state.last_inputs
else:
    r1_occ,r1_temp,r2_occ,r2_temp = current_inputs

# ---------------------------------------------------
# LOAD FLOORPLAN
# ---------------------------------------------------
img=Image.open("floorplan.png")
img=img.rotate(-90,expand=True)
buffer=BytesIO()
img.save(buffer,format="PNG")
img_base64=base64.b64encode(buffer.getvalue()).decode()

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.title("🏢 ML Powered HVAC Digital Twin")

# ---------------------------------------------------
# HVAC LOGIC
# ---------------------------------------------------
l1=f1=a1=False
l2=f2=a2=False

if st.session_state.system_state in ["RUNNING","PAUSED"]:
    l1,f1,a1=optimize_logic(r1_occ,r1_temp)
    l2,f2,a2=optimize_logic(r2_occ,r2_temp)

# ---------------------------------------------------
# ENERGY CALCULATION
# ---------------------------------------------------
baseline_load=predict_baseline_energy(r1_occ,r1_temp,r2_occ,r2_temp)
actual_load=calc_optimized_energy(l1,f1,a1)+calc_optimized_energy(l2,f2,a2)
savings=0
if baseline_load>0:
    savings=((baseline_load-actual_load)/baseline_load*100)

# ---------------------------------------------------
# COOLING TIME
# ---------------------------------------------------
cool1=estimate_cooling_time(r1_temp) if a1 else 0
cool2=estimate_cooling_time(r2_temp) if a2 else 0

# ---------------------------------------------------
# METRICS
# ---------------------------------------------------
col1,col2,col3=st.columns(3)
col1.metric("ML Baseline Load",f"{baseline_load:.2f} kW")
col2.metric("Optimized Load",f"{actual_load:.2f} kW")
col3.metric("Energy Savings",f"{savings:.1f}%")

# ---------------------------------------------------
# COOLING DISPLAY
# ---------------------------------------------------
st.subheader("⏱ Cooling Time Prediction")
c1,c2=st.columns(2)
with c1:
    if cool1>0:
        st.success(f"Room1 cools in {cool1} minutes")
    else:
        st.info("Room1 cooling not required")
with c2:
    if cool2>0:
        st.success(f"Room2 cools in {cool2} minutes")
    else:
        st.info("Room2 cooling not required")

# ---------------------------------------------------
# SYSTEM STATUS
# ---------------------------------------------------
st.subheader("⚙ System Status")
st.write(f"Current Mode : **{st.session_state.system_state}**")

# ---------------------------------------------------
# DIGITAL TWIN WITH ANIMATION PAUSE
# ---------------------------------------------------
r1_glow,r1_tag=get_dynamic_style(l1,f1,a1)
r2_glow,r2_tag=get_dynamic_style(l2,f2,a2)
r1_txt=get_tag_text(l1,f1,a1)
r2_txt=get_tag_text(l2,f2,a2)

# Conditional animations only in RUNNING mode
arrow_html = ""
sun_html = ""

if st.session_state.system_state == "RUNNING":
    if a1: arrow_html += '<div class="arrow r1-arrow"></div>'
    if a2: arrow_html += '<div class="arrow r2-arrow"></div>'
    if l1: sun_html += '<div class="sun r1-sun">☀️</div>'
    if l2: sun_html += '<div class="sun r2-sun">☀️</div>'

html=f"""
<style>
.map{{position:relative;width:450px;height:550px;margin:auto;}}
.floorplan{{width:480px;opacity:0.7;}}
.room-glow{{position:absolute;width:300px;height:300px;border-radius:50%;}}
.tag{{position:absolute;padding:12px;color:white;border-radius:10px;font-family:Segoe UI;}}

.r1{{top:10%;left:20%;}}
.r2{{top:10%;left:70%;}}

/* AC arrow animation */
.arrow {{
    position:absolute;
    width:0; height:0;
    border-left:12px solid transparent;
    border-right:12px solid transparent;
    border-top:20px solid #00BFFF;
    animation: arrowFlow 1s infinite;
}}
.r1-arrow {{top:30%; left:30%;}}
.r2-arrow {{top:30%; left:80%;}}
@keyframes arrowFlow {{
    0% {{ transform: translateY(0); opacity:0; }}
    50% {{ opacity:1; }}
    100% {{ transform: translateY(50px); opacity:0; }}
}}

/* Rotating sun for light ON */
.sun {{
    position:absolute;
    font-size:28px;
    animation: rotateSun 2s linear infinite;
}}
.r1-sun {{top:5%; left:22%;}}
.r2-sun {{top:5%; left:72%;}}
@keyframes rotateSun {{
    0% {{ transform: rotate(0deg); }}
    100% {{ transform: rotate(360deg); }}
}}
</style>

<div class="map">
<img src="data:image/png;base64,{img_base64}" class="floorplan">
<div class="room-glow r1" style="background:{r1_glow}"></div>
<div class="tag r1" style="background:{r1_tag}">ROOM 1<br>{r1_txt}</div>
<div class="room-glow r2" style="background:{r2_glow}"></div>
<div class="tag r2" style="background:{r2_tag}">ROOM 2<br>{r2_txt}</div>
{arrow_html}
{sun_html}
</div>
"""

components.html(html,height=600)

# ---------------------------------------------------
# ML FORMULA
# ---------------------------------------------------
with st.expander("ML Mathematical Model"):
    st.latex(rf"E={intercept:.2f}+({coeff_occ:.2f}\cdot Occ)+({coeff_temp:.2f}\cdot Temp)")