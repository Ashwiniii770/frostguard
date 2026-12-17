import json
import logging
import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

import boto3
from botocore.config import Config

logger = logging.getLogger()
logger.setLevel(os.environ.get("LOG_LEVEL", "INFO"))

TEMP_THRESHOLD_C = float(os.environ.get("TEMP_THRESHOLD_C", "10.0"))
HUMIDITY_THRESHOLD = float(os.environ.get("HUMIDITY_THRESHOLD", "85.0"))
SOIL_MOISTURE_THRESHOLD = float(os.environ.get("SOIL_MOISTURE_THRESHOLD", "60.0"))

TABLE_NAME = os.environ["TABLE_NAME"]
TOPIC_ARN = os.environ["TOPIC_ARN"]

# Tight timeouts & warm-start client reuse for sub-100ms p95 latency
BOTO_CFG = Config(
    connect_timeout=1,
    read_timeout=2,
    retries={"max_attempts": 2, "mode": "standard"},
)
dynamodb = boto3.resource("dynamodb", config=BOTO_CFG)
table = dynamodb.Table(TABLE_NAME)
sns = boto3.client("sns", config=BOTO_CFG)

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
}


def _response(status_code: int, payload: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(payload),
    }


def _parse_and_validate(event: dict) -> dict:
    raw_body = event.get("body")
    if not raw_body:
        raise ValueError("Request body is required.")

    try:
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON payload.") from exc

    if not isinstance(body, dict):
        raise ValueError("Payload must be a JSON object.")

    device_id = str(body.get("device_id", "farm-node-01")).strip()
    if not device_id:
        raise ValueError("device_id cannot be empty.")

    try:
        temp_c = float(body["temperature_c"])
        humidity = float(body["humidity"])
        soil_moisture = float(body["soil_moisture"])
    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        raise ValueError(
            "temperature_c, humidity, and soil_moisture are required numeric fields."
        ) from exc

    if not (-50.0 <= temp_c <= 60.0):
        raise ValueError("temperature_c must be between -50 and 60.")
    if not (0.0 <= humidity <= 100.0):
        raise ValueError("humidity must be between 0 and 100.")
    if not (0.0 <= soil_moisture <= 100.0):
        raise ValueError("soil_moisture must be between 0 and 100.")

    return {
        "device_id": device_id,
        "temperature_c": temp_c,
        "humidity": humidity,
        "soil_moisture": soil_moisture,
    }


def lambda_handler(event, context):
    try:
        reading = _parse_and_validate(event)
    except ValueError as exc:
        logger.warning(json.dumps({"event": "validation_error", "error": str(exc)}))
        return _response(400, {"error": str(exc)})

    device_id = reading["device_id"]
    temp_c = reading["temperature_c"]
    humidity = reading["humidity"]
    soil_moisture = reading["soil_moisture"]

    frost_risk = (
        temp_c < TEMP_THRESHOLD_C
        and humidity > HUMIDITY_THRESHOLD
        and soil_moisture > SOIL_MOISTURE_THRESHOLD
    )
    action = "HEATERS_ON" if frost_risk else "STANDBY"
    now_iso = datetime.now(timezone.utc).isoformat()

    # Single atomic DynamoDB round-trip: write new state AND get previous state
    put_resp = table.put_item(
        Item={
            "device_id": device_id,
            "temperature_c": Decimal(str(temp_c)),
            "humidity": Decimal(str(humidity)),
            "soil_moisture": Decimal(str(soil_moisture)),
            "frost_risk": frost_risk,
            "action": action,
            "updated_at": now_iso,
        },
        ReturnValues="ALL_OLD",
    )
    old_item = put_resp.get("Attributes") or {}
    previously_heating = old_item.get("action") == "HEATERS_ON"
    alert_sent = False

    if frost_risk and not previously_heating:
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"FrostGuard Alert: {device_id}",
            Message=(
                f"Frost risk detected on {device_id} at {now_iso}.\n"
                f"Temp: {temp_c}C | Humidity: {humidity}% | Soil Moisture: {soil_moisture}%\n"
                f"Action triggered: Soil warmth wire & 12V warm air fan turned ON."
            ),
        )
        alert_sent = True

    logger.info(
        json.dumps({
            "event": "telemetry_processed",
            "device_id": device_id,
            "frost_risk": frost_risk,
            "action": action,
            "alert_sent": alert_sent,
        })
    )

    return _response(
        200,
        {
            "device_id": device_id,
            "frost_risk": frost_risk,
            "action": action,
            "alert_sent": alert_sent,
            "timestamp": now_iso,
        },
    )
