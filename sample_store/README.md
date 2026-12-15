# BloomBox sample store (fictional, intentionally flawed)
This is the vibe-coded store Shopkeeper watches. It is sample code for the
hackathon demo only. Do not deploy it. All keys are fake placeholders.
Known flaws, on purpose: orders API has no owner check, Stripe webhook does
not verify signatures, CRM sync uses the old customer_email field, checkout
makes billing ZIP optional on mobile.
