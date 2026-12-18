# FrostGuard - Serverless Frost Detection & Alert System

AWS Winter Hacks 2026 | Region: ap-south-1 (Mumbai) | Target: Rabi winter crops in Telangana & Andhra Pradesh

FrostGuard monitors simulated field telemetry (temperature, humidity, soil moisture), detects frost-risk conditions in real time, prevents alert spam via DynamoDB state tracking, triggers SNS notifications, and provides an interactive dashboard with Telugu/English voice alerts and live Open-Meteo overnight weather forecasting.

## Architecture
Farm Node / farm_sim.py -> API Gateway (POST /telemetry) -> Lambda (EvaluateFrostFunction, Python 3.12) -> DynamoDB (FrostGuardState) + Amazon SNS (FrostAlertTopic) -> Dashboard (dashboard/index.html)

## Live Endpoint
- Telemetry API: https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/
- Trigger logic: temp < 10 C, humidity > 85%, soil_moisture > 60% -> HEATERS_ON
- Duplicate suppression: Repeated frost readings keep heaters on while suppressing duplicate SNS spam (alert_sent: false).

## Quick Verification
1. Unit tests (5/5 passing):
   python -m pytest tests/unit
2. Live telemetry simulation:
   python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ normal
   python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ frost_event
   python hello_world/farm_sim.py https://k22vtlcul9.execute-api.ap-south-1.amazonaws.com/Prod/telemetry/ recovery
3. Dashboard:
   Open dashboard/index.html in a browser (or run python -m http.server 8000).

## Built With
- AWS: API Gateway, Lambda (Python 3.12), DynamoDB, SNS, CloudFormation / SAM
- Frontend: HTML, CSS, JavaScript, Web Speech API (en-IN & te-IN), Open-Meteo API
- Testing: pytest
