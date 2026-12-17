# FrostGuard

**Automated, serverless IoT frost-protection & alerting system for Rabi crops in Andhra Pradesh and Telangana.**

Built for **AWS Winter Hacks (Dec 2026)** | Region: `ap-south-1` (Mumbai) | Stack: AWS SAM, API Gateway, Lambda (Python 3.12), DynamoDB, SNS

---

## 1. The Problem
Sudden overnight temperature drops during the Rabi season can damage temperature-sensitive crops before farmers even wake up. Manual monitoring is unreliable, and most commercial greenhouse automation systems are too expensive for smallholder farms.

## 2. The Solution
**FrostGuard** monitors field conditions in real time using environmental telemetry (temperature, humidity, and soil moisture). Whenever frost risk crosses safe thresholds, the serverless AWS backend:
1. Evaluates the reading in real time via **AWS Lambda**.
2. Updates the latest node state and action (`HEATERS_ON` / `STANDBY`) in **Amazon DynamoDB**.
3. Dispatches an instant **Amazon SNS** email alert so farmers know immediately when the solar-powered soil warmth wire and 12V warm air fan are triggered.

### Frost Detection Rule
Frost risk triggers **`HEATERS_ON`** when **all three** conditions hold:
- **Temperature:** `< 10°C`
- **Humidity:** `> 85%`
- **Soil Moisture:** `> 60%`

Otherwise, the node stays in **`STANDBY`**.

---

## 3. Architecture

```text
ESP32 Field Node / farm_sim.py (normal | frost_event | recovery)
                           │
                           ▼  POST /telemetry
                  Amazon API Gateway
                           │
                           ▼
        AWS Lambda (EvaluateFrostFunction · Python 3.12)
                 ├──► Amazon DynamoDB (FrostGuardState)
                 └──► Amazon SNS (FrostAlertTopic) ──► Farmer Email Alert
