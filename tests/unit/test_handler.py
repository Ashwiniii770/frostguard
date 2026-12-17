import json
import importlib
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def app_module(monkeypatch):
    monkeypatch.setenv("TABLE_NAME", "FrostGuardState")
    monkeypatch.setenv("TOPIC_ARN", "arn:aws:sns:ap-south-1:123456789012:FrostAlertTopic")

    mock_table = MagicMock()
    mock_table.put_item.return_value = {}
    mock_dynamodb = MagicMock()
    mock_dynamodb.Table.return_value = mock_table
    mock_sns = MagicMock()

    with patch("boto3.resource", return_value=mock_dynamodb), patch(
        "boto3.client", return_value=mock_sns
    ):
        import hello_world.app as app

        app = importlib.reload(app)
        yield app, mock_table, mock_sns


def make_event(payload):
    return {"body": json.dumps(payload)}


def test_normal_mode_standby_no_alert(app_module):
    app, mock_table, mock_sns = app_module
    event = make_event({
        "device_id": "farm-node-01",
        "temperature_c": 22.0,
        "humidity": 55.0,
        "soil_moisture": 40.0,
    })

    response = app.lambda_handler(event, None)
    body = json.loads(response["body"])

    assert response["statusCode"] == 200
    assert body["frost_risk"] is False
    assert body["action"] == "STANDBY"
    assert body["alert_sent"] is False
    mock_table.put_item.assert_called_once()
    mock_sns.publish.assert_not_called()


def test_frost_event_triggers_heaters_and_sns(app_module):
    app, mock_table, mock_sns = app_module
    event = make_event({
        "device_id": "farm-node-01",
        "temperature_c": 6.2,
        "humidity": 91.0,
        "soil_moisture": 72.0,
    })

    response = app.lambda_handler(event, None)
    body = json.loads(response["body"])

    assert response["statusCode"] == 200
    assert body["frost_risk"] is True
    assert body["action"] == "HEATERS_ON"
    assert body["alert_sent"] is True
    mock_table.put_item.assert_called_once()
    mock_sns.publish.assert_called_once()


def test_duplicate_frost_event_suppresses_sns_spam(app_module):
    app, mock_table, mock_sns = app_module
    mock_table.put_item.return_value = {"Attributes": {"device_id": "farm-node-01", "action": "HEATERS_ON"}}

    event = make_event({
        "device_id": "farm-node-01",
        "temperature_c": 5.8,
        "humidity": 92.0,
        "soil_moisture": 75.0,
    })

    response = app.lambda_handler(event, None)
    body = json.loads(response["body"])

    assert response["statusCode"] == 200
    assert body["action"] == "HEATERS_ON"
    assert body["alert_sent"] is False
    mock_sns.publish.assert_not_called()


def test_boundary_values_stay_standby(app_module):
    app, mock_table, mock_sns = app_module
    event = make_event({
        "device_id": "farm-node-01",
        "temperature_c": 10.0,
        "humidity": 85.0,
        "soil_moisture": 60.0,
    })

    response = app.lambda_handler(event, None)
    body = json.loads(response["body"])

    assert response["statusCode"] == 200
    assert body["frost_risk"] is False
    assert body["action"] == "STANDBY"
    mock_sns.publish.assert_not_called()


def test_invalid_sensor_range_returns_400(app_module):
    app, mock_table, mock_sns = app_module
    event = make_event({
        "device_id": "farm-node-01",
        "temperature_c": 6.0,
        "humidity": 150.0,
        "soil_moisture": 70.0,
    })

    response = app.lambda_handler(event, None)
    assert response["statusCode"] == 400
    mock_table.put_item.assert_not_called()
    mock_sns.publish.assert_not_called()
