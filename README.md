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

<img width="2836" height="1500" alt="Screenshot 2026-12-18 000133" src="https://github.com/user-attachments/assets/15becb87-05d0-4ce8-b6f7-879c076d8ea8" />
