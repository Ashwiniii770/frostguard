<div align="center">

# ❄️ FrostGuard
### *Serverless Frost Detection & Alert System for Rabi Winter Crops*

![AWS](https://img.shields.io/badge/AWS-ap--south--1-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AWS SAM](https://img.shields.io/badge/AWS%20SAM-Serverless-232F3E?style=for-the-badge&logo=amazonaws&logoColor=white)
![DynamoDB](https://img.shields.io/badge/DynamoDB-State%20Dedup-4053D6?style=for-the-badge&logo=amazondynamodb&logoColor=white)
![Tests](https://img.shields.io/badge/Unit%20Tests-5%2F5%20Passing-16a34a?style=for-the-badge&logo=pytest&logoColor=white)
![Hackathon](https://img.shields.io/badge/AWS%20Winter%20Hacks-2026-0ea5e9?style=for-the-badge)

**Protecting Rabi winter crops in Telangana & Andhra Pradesh from sudden overnight frost damage — with zero alert spam, Telugu + English voice warnings, and live weather forecasting.**

[Live API](#-live-endpoint--logic) • [Architecture](#-architecture) • [Output](#-dashboard-output) • [Verification](#-quick-verification)

</div>

---

## 🎯 Why FrostGuard?

Overnight temperature drops can damage **Rabi winter crops** across Telangana and Andhra Pradesh. Basic sensor alarms either alert too late or **spam farmers with repeated notifications**.

- **Real-time serverless evaluation** via Amazon API Gateway + AWS Lambda (`Python 3.12`)
- **Smart alert deduplication** via Amazon DynamoDB (`FrostGuardState`) — keeps heaters active without spamming duplicate SNS alerts
- **Farmer-first accessibility** with automated **English (`en-IN`) + Telugu (`te-IN`) voice alerts** (Web Speech API)
- **Proactive planning** using live **Open-Meteo** overnight (2 AM) forecasts for Jangaon, Telangana

---

## 📸 Dashboard Output

> *Live telemetry dashboard showing AWS API response, status transition (`HEATERS_ON` / `STANDBY`), duplicate suppression, Telugu/English voice alerts, demo presets, and Open-Meteo overnight forecast.*

![FrostGuard Dashboard Output](dashboard-demo.png)

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Farm Node / farm_sim.py] -->|POST /telemetry| B[Amazon API Gateway]
    B --> C[AWS Lambda<br/>EvaluateFrostFunction<br/>Python 3.12]
    C -->|Check & Update State<br/>Suppress Duplicates| D[(Amazon DynamoDB<br/>FrostGuardState)]
    C -->|STANDBY → HEATERS_ON| E[Amazon SNS<br/>FrostAlertTopic]
    E --> F[Farmer Email / Alert]
    G[Dashboard<br/>index.html] -->|Live Calls + Presets| B
    G -->|2 AM Forecast| H[Open-Meteo API<br/>Jangaon, Telangana]
    G -->|Voice en-IN / te-IN| I[Web Speech API]