import sys
import json
import urllib.request

def send_telemetry(url, mode):
    payloads = {
        "normal": {"device_id": "farm-node-01", "temperature_c": 18.5, "humidity": 55.0, "soil_moisture": 42.0},
        "frost_event": {"device_id": "farm-node-01", "temperature_c": 6.2, "humidity": 91.0, "soil_moisture": 72.0},
        "recovery": {"device_id": "farm-node-01", "temperature_c": 13.0, "humidity": 70.0, "soil_moisture": 58.0},
    }
    data = json.dumps(payloads[mode]).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as resp:
        print(resp.status, resp.read().decode("utf-8"))

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python farm_sim.py <API_URL> <normal|frost_event|recovery>")
        sys.exit(1)
    send_telemetry(sys.argv[1], sys.argv[2])