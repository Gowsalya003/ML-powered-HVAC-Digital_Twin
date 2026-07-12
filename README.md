# 🏢 ML-Powered HVAC Digital Twin

An interactive Streamlit application that addresses the high energy consumption of buildings caused by traditional HVAC (Heating, Ventilation, and Air Conditioning) systems. By creating a real-time digital twin, this system optimizes energy usage based on live room occupancy and environmental conditions to eliminate waste and reduce costs.

---

## 🚀 The Problem
Traditional HVAC systems operate blindly without real-time knowledge of room occupancy or ambient temperature. This lack of data integration results in massive energy waste, inefficient heating/cooling cycles, and unnecessary operational expenses.

## 🧠 Machine Learning & Logic

The application uses a **Linear Regression** model to predict the baseline energy usage (\(E_{\text{baseline}}\)) for each room based on live environmental variables.

```text
E_baseline = Intercept + (Coeff_occ × Occupancy) + (Coeff_temp × Temperature)
```

---

## ⚡ Energy Optimization & Calculation Module

The digital twin dynamically calculates the optimized energy consumption (\(E_{\text{opt}}\)) by tracking the active power states of devices in a room:

| 🔌 Device | ⚡ Power Rating |
| :--- | :--- |
| **💡 Light** | 0.1 kW |
| **🌀 Fan** | 0.2 kW |
| **❄️ AC** | 1.5 kW |

### 📊 Savings Formula
The percentage of energy savings achieved by switching from the baseline to the optimized twin configuration is calculated using this clear ratio:

```text
                      E_baseline - E_opt
Energy Savings (%) = ──────────────────── × 100%
                          E_baseline
```

---

## 🖥️ Dashboard Demo

<img width="982" height="496" alt="image" src="https://github.com/user-attachments/assets/cc0c572e-a8a7-4b3d-9738-8ef2da00cf52" />


* **Real-Time Status**: Provides a live 3D/2D spatial layout tracking HVAC devices across multiple rooms.
* **Visual States**: Dynamic colored glows immediately indicate active device operation.
* **Component Tags**: Floating contextual tags display exactly which hardware components are drawing power.

---

## 🛠️ Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```
