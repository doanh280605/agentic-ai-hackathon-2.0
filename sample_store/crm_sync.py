# BloomBox CRM sync, runs every hour.
# Copies new paying customers to the CRM for delivery updates.
import requests

CRM_URL = "https://crm.example.com/contacts"
CRM_API_KEY = "FAKE_SAMPLE_KEY_DO_NOT_USE"


def sync_customer(customer):
    payload = {
        "name": customer["name"],
        "customer_email": customer["email"],  # CRM renamed this to "email" on Nov 24
    }
    requests.post(CRM_URL, json=payload, headers={"Authorization": CRM_API_KEY})
