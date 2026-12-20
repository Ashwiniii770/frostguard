<div align="center">

# ❄️ FrostGuard

### **Serverless Frost Detection & Alert System for Rabi Winter Crops**

*Real-time AWS monitoring • Zero alert spam • Telugu + English voice warnings • Live 2 AM weather forecast*

<p>
  <img src="https://img.shields.io/badge/AWS-ap--south--1-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white" alt="AWS" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/DynamoDB-State%20Dedup-4053D6?style=for-the-badge&logo=amazondynamodb&logoColor=white" alt="DynamoDB" />
  <img src="https://img.shields.io/badge/Amazon%20SNS-Alerts-E7157B?style=for-the-badge&logo=amazonsqs&logoColor=white" alt="SNS" />
  <img src="https://img.shields.io/badge/Tests-5%2F5%20Passing-16a34a?style=for-the-badge&logo=pytest&logoColor=white" alt="Tests" />
  <img src="https://img.shields.io/badge/AWS%20Winter%20Hacks-2026-0ea5e9?style=for-the-badge" alt="Hackathon" />
</p>

**[Problem & Solution](#-problem--solution)** • **[Architecture](#-architecture)** • **[Live API](#-live-endpoint--logic)** • **[Quick Start](#-quick-verification)** • **[Outputs](#-extra-features--outputs)**

</div>

---

## 🎯 Problem & Solution

Sudden overnight temperature drops damage **Rabi winter crops** across Telangana and Andhra Pradesh. Farmers cannot monitor fields at 2 AM, and basic threshold alarms **spam repeated alerts** on every sensor reading.

**FrostGuard** fixes this with a lightweight, serverless AWS pipeline:
- ⚡ **Instant Evaluation** — API Gateway + AWS Lambda (`Python 3.12`) processes every reading in real time.
- 🔇 **Zero Alert Spam** — DynamoDB (`FrostGuardState`) tracks state and suppresses duplicate SNS notifications while keeping heaters active.
- 📢 **Immediate Dispatch** — Amazon SNS sends alerts only on the critical `STANDBY → HEATERS_ON` transition.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A["Farm Node / farm_sim.py"] -->|POST /telemetry| B["Amazon API Gateway"]
    B --> C["AWS Lambda<br/>EvaluateFrostFunction<br/>Python 3.12"]
    C -->|Check & Update State| D[("Amazon DynamoDB<br/>FrostGuardState")]
    C -->|STANDBY to HEATERS_ON| E["Amazon SNS<br/>FrostAlertTopic"]
    E --> F["Farmer Email / Alert"]
    G["Dashboard<br/>index.html"] -->|Live Calls & Presets| B
    G -->|2 AM Forecast| H["Open-Meteo API<br/>Jangaon, Telangana"]
    G -->|en-IN & te-IN Voice| I["Web Speech API"]
```

### Dashboard Output

*Live web dashboard showing real-time AWS telemetry, frost state transitions, Open-Meteo 2 AM forecast, and bilingual voice alerts.*

<img width="2812" height="1498" alt="Screenshot 2026-12-18 175843" src="https://github.com/user-attachments/assets/7c631a57-b73f-459b-94ee-a8731787b850" />
<img width="2674" height="1446" alt="Screenshot 2026-12-18 175854" src="https://github.com/user-attachments/assets/02017aa4-d0d2-4325-9421-535b350b0d0c" />
<img width="2836" height="1554" alt="Screenshot 2026-12-18 175815" src="https://github.com/user-attachments/assets/f23e2d51-c279-4721-becf-c56d7efe5f8a" />
<img width="2764" height="1466" alt="Screenshot 2026-12-18 175829" src="https://github.com/user-attachments/assets/a711bae4-26cf-4c5b-8bb0-f5f4127c5ad4" />

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Cloud & Serverless** | AWS API Gateway, AWS Lambda (`Python 3.12`), Amazon DynamoDB (`FrostGuardState`), Amazon SNS (`ap-south-1`) |
| **Frontend Dashboard** | HTML, CSS, JavaScript, Web Speech API (`en-IN` & `te-IN`) |
| **Weather Data** | Open-Meteo API (Jangaon, Telangana 2 AM forecast) |
| **Testing & Simulation** | `pytest` (5/5 passing), `farm_sim.py` (ESP32 telemetry simulator) |

---

## 🎯 Impact

Overnight temperature drops damage Rabi winter crops across Telangana and Andhra Pradesh. By combining **real-time state deduplication** in DynamoDB with **bilingual Telugu + English voice alerts**, FrostGuard reduces alert fatigue and helps farmers act only when conditions truly cross the frost threshold (`< 10°C`, `> 85%` humidity, `> 60%` soil moisture).


---

## ⚙️ Technical Deep Dive

### 1. Threshold & Decision Engine (`EvaluateFrostFunction`)
Every incoming telemetry payload is evaluated server-side in AWS Lambda (`Python 3.12`) against a compound three-metric frost condition:

- **Temperature:** `< 10.0°C`
- **Relative Humidity:** `> 85.0%`
- **Soil Moisture:** `> 60.0%`

All three conditions must hold simultaneously to set `frost_risk: true`. If any single metric stays outside the threshold, the system evaluates `frost_risk: false` and transitions (or remains in) `STANDBY`.

### 2. State Deduplication & Alert Suppression (`DynamoDB`)
Naive IoT alarms trigger an SNS notification on every reading during a cold wave, causing severe alert fatigue. FrostGuard prevents this with an edge-triggered state machine backed by **Amazon DynamoDB** (`FrostGuardState`):

- **Primary Key:** `device_id` (String, e.g., `farm-node-01`)
- **Stored State:** Current action (`STANDBY` or `HEATERS_ON`) and last-updated telemetry state.
- **Transition Matrix:**

| Previous State | Current Evaluation | New State | Action | SNS Published? |
| :--- | :--- | :--- | :--- | :--- |
| `STANDBY` | `frost_risk: false` | `STANDBY` | Keep heaters off | `false` |
| `STANDBY` | `frost_risk: true` | `HEATERS_ON` | Trigger heaters + alert | **`true` (Edge-triggered)** |
| `HEATERS_ON` | `frost_risk: true` | `HEATERS_ON` | Keep heaters active | `false` (Suppressed) |
| `HEATERS_ON` | `frost_risk: false` | `STANDBY` | Cool-down / safe reset | `false` |

This keeps heaters engaged continuously across repeated frost readings while ensuring a single SNS notification per frost event until the node recovers to `STANDBY`.

---

## 🔌 API Contract (`POST /Prod/telemetry/`)

**Endpoint (`ap-south-1`):** `[https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/](https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/)`

### Request Payload
```json
{
  "device_id": "farm-node-01",
  "temperature": 8.2,
  "humidity": 89.0,
  "soil_moisture": 68.0
}
{
  "device_id": "farm-node-01",
  "frost_risk": true,
  "action": "HEATERS_ON",
  "alert_sent": true,
  "call_triggered": false
}
{
  "device_id": "farm-node-01",
  "frost_risk": true,
  "action": "HEATERS_ON",
  "alert_sent": false,
  "call_triggered": false
}
```

### Verification & Live AWS Proof

*Unit test suite (`5/5 passed` in 0.37s) and live `ap-south-1` API Gateway deduplication test (`alert_sent: true` followed by suppressed duplicate `alert_sent: false`).*

<img width="2358" height="1180" alt="Screenshot 2026-12-18 183415" src="https://github.com/user-attachments/assets/58d01432-f162-438f-a217-8ed718a16c4c" />


*Live AWS DynamoDB state table (`FrostGuardState` in `ap-south-1`) persisting `farm-node-01` state (`HEATERS_ON`) for edge-triggered deduplication.*

<img width="2566" height="576" alt="Screenshot 2026-12-20 164022" src="https://github.com/user-attachments/assets/906d888b-a35e-4b48-bc3a-0edf53c2ad69" />



