from fastapi import FastAPI
from supabase import create_client
import uuid

import os

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI()


@app.get("/verify")
def verify_license(license_key: str, device_id: str):

    response = supabase.table("licenses") \
        .select("*") \
        .eq("license_key", license_key) \
        .limit(1) \
        .execute()

    if not response.data:
        return {"status": "INVALID"}

    data = response.data[0]

    if data["status"] != "active":
        return {"status": "DISABLED"}

    saved_device = data.get("device_id")

    if not saved_device:
        supabase.table("licenses").update({
            "device_id": device_id,
            "activations_count": data.get("activations_count", 0) + 1
        }).eq("license_key", license_key).execute()

        return {"status": "ACTIVATED"}

    if saved_device == device_id:
        return {"status": "VALID"}

    return {"status": "USED_ON_ANOTHER_PC"}