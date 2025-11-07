import json
import boto3
import os
import logging
import uuid
from datetime import datetime, timedelta
from decimal import Decimal

# ──────────────────────────────────────────────
# Setup logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

region = os.environ.get("AWS_REGION", "us-west-2")
dynamodb = boto3.resource("dynamodb", region_name=region)
table = dynamodb.Table("PostureEvents")  # new event table

# ──────────────────────────────────────────────
def to_decimal(obj):
    if isinstance(obj, list):
        return [to_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: to_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, float):
        return Decimal(str(obj))
    return obj

# ──────────────────────────────────────────────
def detect_posture_events(data):
    """
    Detect continuous posture events:
      - Slouch: lower ≥ 1.3×upper for ≥10s
      - Pressure imbalance: |right-left|/total ≥15% for ≥10s
    Returns consolidated event segments.
    """
    events = []
    current_slouch = None
    current_imbalance = None
    imbalance_direction = None

    for i in range(1, len(data)):
        prev, curr = data[i - 1], data[i]
        t_prev = datetime.fromisoformat(prev["timestamp"].replace("Z", ""))
        t_curr = datetime.fromisoformat(curr["timestamp"].replace("Z", ""))
        delta_s = (t_curr - t_prev).total_seconds()

        # --- Slouch condition ---
        slouch_condition = curr["pressure"]["p2"] + curr["pressure"]["p3"] >= 1.3 * (curr["pressure"]["p1"] + curr["pressure"]["p4"])

        # --- Pressure imbalance ---
        left = (curr["pressure"]["p3"] + curr["pressure"]["p4"]) / 2
        right = (curr["pressure"]["p1"] + curr["pressure"]["p2"]) / 2
        total = (left + right) or 1
        cop_x_offset = (right - left) / total
        imbalance_condition = abs(cop_x_offset) >= 0.15
        direction = "Right" if cop_x_offset > 0 else "Left"

        # --- Slouch Event Tracker ---
        if slouch_condition:
            if current_slouch is None:
                current_slouch = {"start": t_curr}
        elif current_slouch:
            duration = (t_curr - current_slouch["start"]).total_seconds()
            if duration >= 10:
                events.append({
                    "type": "Slouch",
                    "start_time": current_slouch["start"].isoformat() + "Z",
                    "end_time": t_curr.isoformat() + "Z",
                    "duration_s": round(duration)
                })
            current_slouch = None

        # --- Imbalance Event Tracker ---
        if imbalance_condition:
            if current_imbalance is None:
                current_imbalance = {"start": t_curr}
                imbalance_direction = direction
        elif current_imbalance:
            duration = (t_curr - current_imbalance["start"]).total_seconds()
            if duration >= 10:
                events.append({
                    "type": "Pressure Imbalance",
                    "direction": imbalance_direction,
                    "start_time": current_imbalance["start"].isoformat() + "Z",
                    "end_time": t_curr.isoformat() + "Z",
                    "duration_s": round(duration)
                })
            current_imbalance = None

    return events

# ──────────────────────────────────────────────
def lambda_handler(event, context):
    try:
        logger.info("Starting posture event detection")

        # For now, load mock data from file in Lambda package
        with open("/var/task/mock_dataset.json") as f:
            data = json.load(f)

        events = detect_posture_events(data)

        # Store each detected event
        for e in events:
            e["event_id"] = str(uuid.uuid4())
            item = to_decimal(e)
            table.put_item(Item=item)

        response_body = {"labels": events}

        return {
            "statusCode": 200,
            "body": json.dumps(response_body, indent=2)
        }

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
