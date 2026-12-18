@'
# ❄️ FrostGuard — Serverless IoT Frost-Protection & Alerting System

![AWS](https://img.shields.io/badge/AWS-ap--south--1-FF9900?style=flat-square&logo=amazonaws)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python)
![IaC](https://img.shields.io/badge/IaC-AWS%20SAM-232F3E?style=flat-square)
![Tests](https://img.shields.io/badge/pytest-5%20passed-brightgreen?style=flat-square)

**FrostGuard** is a production-oriented, serverless AWS backend and live telemetry dashboard designed to protect **Rabi crops in Telangana and Andhra Pradesh** from sudden overnight frost damage.

Built for **AWS Winter Hacks 2026**, it evaluates real-time environmental telemetry (`temperature`, `humidity`, `soil moisture`), activates automated heating logic (`HEATERS_ON` / `STANDBY`), persists device state atomically, and sends farmer alerts without duplicate email spam.

---

## 🏗️ Architecture (`a`ap-south-1``, deployed via AWS SAM)

```text
[ESP32 / farm_sim.py / Browser Dashboard]
                    │
                    ▼  POST /telemetry (CORS enabled)
          ┌───────────────────┐
          │ Amazon API Gateway│
          └─────────┬─────────┘
                    │
                    ▼
       ┌─────────────────────────┐
       │ AWS Lambda (Python 3.11)│◄── Strict input validation & structured JSON logs
       │  EvaluateFrostFunction  │
       └───────┬─────────┬───────┘
               │         │
  Single atomic│         │ State-transition alert only
  put_item     │         │ (STANDBY -> HEATERS_ON)
  ALL_OLD      ▼         ▼
     ┌──────────────┐  ┌──────────────┐
     │   DynamoDB   │  │  Amazon SNS  │──► Farmer Email Alerts
     │FrostGuardState│ └──────────────┘
     └──────────────┘         ▲
                              │ Error Alarm
       ┌──────────────┐  ┌────┴───────────────┐
       │  Amazon SQS  │  │ Amazon CloudWatch  │
       │ FrostGuardDLQ│  │Lambda Error Alarm  │
       └──────────────┘  └────────────────────┘
     (Failed invocations)

## 🚨 Automated Alerting & Voice Escalation

FrostGuard is designed with a **zero-setup, farmer-first** philosophy—ensuring alerts reach farmers even on basic feature phones without smartphones or internet access.

| Component | Status | Details |
| :--- | :---: | :--- |
| **Frost Risk Engine** | 🟢 **Live** | Real-time threshold evaluation (`Temp < 10°C`, `Humidity > 85%`, `Soil Moisture > 60%`) powered by **AWS Lambda** |
| **State Tracking** | 🟢 **Live** | Atomic telemetry ingestion & state deduplication in **Amazon DynamoDB** |
| **Instant Alerts** | 🟢 **Live** | Immediate frost notifications delivered via **Amazon SNS** |
| **Voice Call Escalation** | 🟡 **Simulated in Demo** | **Twilio Voice API** is fully wired into `EvaluateFrostFunction` for automated outbound calls to `+91` SIM numbers |

> **📝 Demo Note:** Due to **Twilio Trial account geo-restrictions** on outbound calls to Indian (`+91`) numbers, the live phone call step is simulated during the hackathon demo. In production, upgrading the Twilio account—or seamlessly swapping in **Amazon Connect** / **Exotel**—enables direct **Telugu & English** voice calls to farmers' mobile phones with **zero architectural changes**.

### 🛡️ Fail-Safe Escalation Ladder (Community Safety Net)

Frost events usually strike between **1:00 AM and 4:00 AM**—when phones are on silent, batteries may be low, or farmers are asleep. To ensure no crop is left unprotected due to a missed notification, FrostGuard uses a **3-tier automatic escalation system**:

| Tier | Trigger Window | Channel | Action & Purpose |
| :--- | :---: | :--- | :--- |
| **Level 1** | **0 min** (Immediate) | 📱 **SNS / WhatsApp + Local Siren** | Instant frost alert dispatched with current temp, humidity & heater status while triggering the on-field buzzer/heater |
| **Level 2** | **+2 min** (No Ack) | 📞 **Automated Voice Call** | Outbound **Telugu & English** voice call to the farmer's primary SIM (works on basic feature phones) |
| **Level 3** | **+5 min** (No Response) | 📍 **GPS Community Alert** | Automatic **Amazon SNS** alert sent to the nearest **Rythu Vedika / Rice Mill / Local Agri-Coordinator** with exact **GPS farm coordinates**, live temperature, and heater status so a neighbor or volunteer can step in |

> **💡 Why this matters:** Instead of relying on a single notification, FrostGuard turns frost protection into a **zero-failure, village-scale safety net**—bridging IoT automation with local community response.

---

## 🖥️ Live Dashboard Preview

> Real-time telemetry powered by **AWS API Gateway, Lambda, DynamoDB & SNS** (`ap-south-1`), featuring **Telugu/English voice alerts**, **Tomorrow Frost Prediction**, and a **3-tier Escalation Watchdog**.

| 🟢 Normal / STANDBY Mode | 🔴 Frost Detected — HEATERS_ON Mode |
| :---: | :---: |
| ![FrostGuard Standby](https://raw.githubusercontent.com/Ashwiniii770/frostguard/main/docs/standby-top.png) | ![FrostGuard Danger Mode](https://raw.githubusercontent.com/Ashwiniii770/frostguard/main/docs/danger-top.png) |
| *Solar Battery at 85% • Frost Risk Core Safe • Standby Telemetry* | *Red Alert Banner • Escalation Watchdog Active • Heaters ON* |
| ![FrostGuard Standby Logs](https://raw.githubusercontent.com/Ashwiniii770/frostguard/main/docs/standby-logs.png) | ![FrostGuard Danger Logs](https://raw.githubusercontent.com/Ashwiniii770/frostguard/main/docs/danger-logs.png) |
| *Live AWS Event Log with Suppressed deduplication & temp trend* | *EvaluateFrostFunction decision matrix & SNS alert dispatch* | 





