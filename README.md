# FrostGuard - Serverless Frost Detection & Alert System

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-5%2F5-success?logo=pytest&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-ap-south-1-232F3E?logo=amazonwebservices&logoColor=white)
![SAM](https://img.shields.io/badge/SAM-CloudFormation%20Transform-FF9900?logo=aws&logoColor=black)

**AWS Winter Hacks 2026** | Region: ap-south-1 (Mumbai) | Target: Rabi winter crops in Telangana & Andhra Pradesh

---

## Problem Statement

FrostGuard monitors simulated field telemetry (temperature, humidity, soil moisture), detects frost-risk conditions in real time, prevents alert spam via DynamoDB state tracking, triggers SNS notifications, and provides an interactive dashboard with Telugu/English voice alerts and live Open-Meteo overnight weather forecasting.

Core problem: Farmers cannot act at 2 AM. Existing weather alerts are too late.

---

## Solution

A serverless pipeline:

1. Farm telemetry (farm_sim.py) -> **API Gateway** (POST /telemetry)
2. **Lambda** (EvaluateFrostFunction, Python 3.12) evaluates the three thresholds.
3. If frost risk is detected, it triggers **SNS** (FrostAlertTopic).
4. DynamoDB state tracking (FrostGuardState) prevents duplicate alert spam.
5. A dashboard (dashboard/index.html) provides Telugu/English voice alerts, live Open-Meteo forecasting, and CSV export.

**Live Endpoint**

- Telemetry API: `https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/`

---

## Architecture

```mermaid
flowchart LR
    A[Farm Node / farm_sim.py] --> B[API Gateway (POST /telemetry)]
    B --> C[Lambda EvaluateFrostFunction (Python 3.12)]
    C --> D[(DynamoDB FrostGuardState)]
    D --> E[SNS FrostAlertTopic]
    C --> F[SQS FrostGuardDLQ]
    G[dashboard/index.html] --> B
```

---

## Thresholds & Dedup

| Condition | Threshold | Comparison | Result if true |
|---|---|---|---|---|
| Temperature | 10 C | < | frost_risk = true if temp < 10 |
| Humidity | 85% | > | frost_risk = true if humidity > 85% |
| Soil Moisture | 60% | > | frost_risk = true if soil_moisture > 60% |

All three must be true.

Dedup rule: repeated readings with action = HEATERS_ON suppress duplicate SNS (alert_sent: false).

Boundary values (10 C, 85%, 60%) -> STANDBY.

---

## Quick Verification

```bash
python -m pytest tests/unit
python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ normal
python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ frost_event
python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ recovery
```

---

## Project Structure

```text
.
- hello_world/
- tests/
- dashboard/
- docs/
- template.yaml
```

---

## Tech Stack

| Component | Technology |
|---|---|
| API | Amazon API Gateway |
| Compute | AWS Lambda (Python 3.12) |
| Database | Amazon DynamoDB |
| Alerting | Amazon SNS |
| Reliability | Amazon SQS / DLQ |
| Monitoring | Amazon CloudWatch |
| IaC | AWS SAM / CloudFormation |
| Frontend | HTML, CSS, JavaScript, Web Speech API, Open-Meteo |

---

## Dashboard

![Dashboard Demo](dashboard-demo.png)
