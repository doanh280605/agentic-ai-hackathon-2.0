# BloomBox orders API, vibe-coded by Maya with AI help.
# Lets customers track deliveries by order link.
from fastapi import FastAPI

app = FastAPI()
ORDERS = {
    1001: {"customer": "alice@example.com", "address": "12 Rose St", "flowers": "tulips"},
    1002: {"customer": "bob@example.com", "address": "9 Lily Ave", "flowers": "roses"},
}


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    # TODO: check this order belongs to the logged-in customer?
    return ORDERS.get(order_id, {"error": "not found"})
