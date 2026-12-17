@'
# ❄️ FrostGuard — Serverless IoT Frost-Protection & Alerting System

![AWS](https://img.shields.io/badge/AWS-ap--south--1-FF9900?style=flat-square&logo=amazonaws)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python)
![IaC](https://img.shields.io/badge/IaC-AWS%20SAM-232F3E?style=flat-square)
![Tests](https://img.shields.io/badge/pytest-5%20passed-brightgreen?style=flat-square)

**FrostGuard** is a production-oriented, serverless AWS backend and live telemetry dashboard designed to protect **Rabi crops in Telangana and Andhra Pradesh** from sudden overnight frost damage.

Built for **AWS Winter Hacks 2026**, it evaluates real-time environmental telemetry (`temperature`, `humidity`, `soil moisture`), activates automated heating logic (`HEATERS_ON` / `STANDBY`), persists device state atomically, and sends farmer alerts without duplicate email spam.

---

## 🏗️ Architecture (`ap-south-1`, deployed via AWS SAM)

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
