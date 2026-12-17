import json
import os
import boto3
from decimal import Decimal
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

TABLE_NAME = os.environ["TABLE_NAME"]
TOPIC_ARN = os.environ["TOPIC_ARN"]

def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))
    device_id = body.get("device_id", "farm-node-01")
    temp_c = float(body.get("temperature_c", 20.0))
    humidity = float(body.get("humidity", 50.0))
    soil_moisture = float(body.get("soil_moisture", 40.0))

    # Frost trigger thresholds: temp < 10°C, humidity > 85%, soil moisture > 60%
    frost_risk = (temp_c < 10.0) and (humidity > 85.0) and (soil_moisture > 60.0)
    action = "HEATERS_ON" if frost_risk else "STANDBY"
    now_iso = datetime.now(timezone.utc).isoformat()

    table = dynamodb.Table(TABLE_NAME)
    table.put_item(
        Item={
            "device_id": device_id,
            "temperature_c": Decimal(str(temp_c)),
            "humidity": Decimal(str(humidity)),
            "soil_moisture": Decimal(str(soil_moisture)),
            "frost_risk": frost_risk,
            "action": action,
            "updated_at": now_iso,
        }
    )

    if frost_risk:
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject=f"FrostGuard Alert: {device_id}",
            Message=(
                f"Frost risk detected on {device_id} at {now_iso}.\n"
                f"Temp: {temp_c}C | Humidity: {humidity}% | Soil Moisture: {soil_moisture}%\n"
                f"Action triggered: Soil warmth wire & 12V warm air fan turned ON."
            ),
        )

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "POST,OPTIONS",
        },
        "body": json.dumps({
            "device_id": device_id,
            "frost_risk": frost_risk,
            "action": action,
            "timestamp": now_iso,
        }),
    }
