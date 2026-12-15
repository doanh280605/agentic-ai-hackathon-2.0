# BloomBox Stripe webhook, copied from a tutorial.
# Marks an order paid when Stripe says payment succeeded.
from fastapi import FastAPI, Request

app = FastAPI()
PAID_ORDERS = set()


@app.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    event = await request.json()
    # TODO: verify Stripe signature before trusting this?
    if event.get("type") == "payment_intent.succeeded":
        PAID_ORDERS.add(event["data"]["object"]["metadata"]["order_id"])
    return {"ok": True}
