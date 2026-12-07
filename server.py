import json
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="CX-Pilot Order & Escalation API")
LOG_FILE = Path("logs/events.json")

ORDERS = {
    "ORD-101": {
        "customer": "Sarah Jenkins",
        "item": "Impact Whey Protein (2.5kg) - Chocolate",
        "value_gbp": 48.00,
        "status": "Delivered",
        "delivery_date": "Yesterday at 14:22",
        "tracking": "RM88291044GB"
    },
    "ORD-102": {
        "customer": "Marcus Vance",
        "item": "Pre-Workout Bundle & Shaker",
        "value_gbp": 62.50,
        "status": "Delayed in Transit",
        "days_overdue": 4,
        "tracking": "DPD99102834"
    },
    "ORD-103": {
        "customer": "Elena Rostova",
        "item": "Pro Apparel Winter Bundle + Supplements",
        "value_gbp": 145.00,
        "status": "Reported Damaged on Arrival",
        "delivery_date": "Today at 09:15",
        "tracking": "DHL44109281"
    }
}

class OrderLookupRequest(BaseModel):
    order_id: str

class EscalationRequest(BaseModel):
    customer_name: str
    order_id: str
    reason: str
    sentiment: str
    summary: str

def log_event(event_type: str, payload: dict):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    events = json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else []
    events.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event_type": event_type,
        "payload": payload
    })
    LOG_FILE.write_text(json.dumps(events, indent=2))

def normalize_order_id(raw_id: str) -> str:
    cleaned = raw_id.strip().upper().replace(" ", "")
    if cleaned.isdigit():
        return f"ORD-{cleaned}"
    if cleaned.startswith("ORD") and not cleaned.startswith("ORD-"):
        return f"ORD-{cleaned[3:]}"
    return cleaned

@app.post("/check-order")
def check_order(req: OrderLookupRequest):
    clean_id = normalize_order_id(req.order_id)
    order = ORDERS.get(clean_id)
    result = order if order else {"error": f"Order {clean_id} not found in system."}
    log_event("TOOL_CALL: check_order_status", {"order_id": clean_id, "result": result})
    return result

@app.post("/escalate")
def escalate_to_human(req: EscalationRequest):
    genesys_payload = {
        "queue": "Tier2_VIP_Claims_UK",
        "priority": "HIGH" if "103" in req.order_id or req.sentiment.lower() == "frustrated" else "NORMAL",
        "customer_name": req.customer_name,
        "order_id": req.order_id,
        "escalation_reason": req.reason,
        "detected_sentiment": req.sentiment,
        "ai_handover_summary": req.summary
    }
    log_event("GENESYS_HANDOVER", genesys_payload)
    return {
        "status": "Escalated",
        "ticket_id": f"INC-{datetime.now().strftime('%H%M%S')}",
        "message": "Handover payload queued for human agent screen-pop."
    }

@app.get("/events")
def get_events():
    if not LOG_FILE.exists():
        return []
    return json.loads(LOG_FILE.read_text())
    }
