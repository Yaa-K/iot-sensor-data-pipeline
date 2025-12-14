# **IoT Sensor Data Pipeline (Python)**

This project explores how IoT devices generate and behave through data. I built a small, end-to-end Python pipeline that simulates temperature and humidity sensor readings, processes the time-series data, detects unusual behaviour using rolling statistics, and visualizes the results for interpretation. The aim was to model a simplified version of real IoT monitoring workflows using tools that I can extend later into more advanced communication and data-driven systems.

---

## 🔍 **Project Overview**

The pipeline follows four main stages:

1. **Data Simulation**
   I generated multi-day sensor readings with daily patterns, random noise, and a few injected anomalies to mimic real device faults.

2. **Preprocessing**
   Using Pandas, I cleaned, structured, and indexed the data to make it suitable for time-series analysis.

3. **Anomaly Detection**
   I applied a rolling z-score method to identify readings that deviate significantly from normal behaviour.

4. **Visualization**
   I plotted the full sensor traces and highlighted anomalies so the results are easy to interpret.

The goal was not complexity, but clarity and correctness — building a small pipeline that mirrors the essential reasoning behind IoT analytics.

---

## 📂 **Repository Structure**

```
iot-sensor-pipeline/
│
├── src/
│   └── iot_pipeline.py
│
├── data/
│   └── sensor_data.csv          # generated after running the script
│
├── plots/
│   └── anomalies.png            # generated after running the script
│
├── requirements.txt
└── README.md
```

---

## 🧠 **What I Learned**

* How to structure a simple but realistic IoT data workflow end-to-end
* How to simulate time-series sensor behaviour with faults
* How anomaly detection works at a basic statistical level
* How preprocessing affects the quality and reliability of downstream analysis
* How to validate results through visualization

---

## ⚠️ **Challenges I Encountered**

I want to acknowledge some of the practical issues I ran into while building this pipeline — the kinds of details that don’t show up in the final code but reflect the real learning process:

1. **Getting the timestamps and frequency consistent**
   My first simulation run produced uneven time intervals, which broke the rolling-window calculations until I fixed the `freq` parameter and reindexed properly.

2. **Understanding how rolling windows behave at the start of a dataset**
   I didn’t realize that rolling means and standard deviations become `NaN` at the early points, so my anomaly detection initially flagged everything incorrectly.

3. **Visual clutter when plotting large datasets**
   The anomaly points overlapped heavily with the main line, making the results hard to read. I had to adjust marker sizes and layout for clarity.

4. **Handling missing values during preprocessing**
   When I intentionally removed a few readings to simulate real-world imperfections, the pipeline broke until I added forward- and backward-filling.

5. **Deciding on a reasonable anomaly threshold**
   A z-score threshold of 3 worked, but I experimented with multiple values and realised the system is sensitive to noise, which taught me about signal variability.

These challenges made the project more meaningful because they reflect what actually happens when working with raw IoT or communication system data.

---

## ▶️ **How to Run the Pipeline**

```bash
pip install -r requirements.txt
python src/iot_pipeline.py
```

Outputs will be saved to:

* **data/sensor_data.csv**
* **plots/anomalies.png**

