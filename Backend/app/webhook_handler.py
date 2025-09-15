# backend/app/webhook_handler.py

from fastapi import APIRouter, Request, Header, HTTPException
from retell import Retell
from retell.lib.webhook_auth import verify
import os
from datetime import datetime
import logging

from .db import supabase  # assuming you set up supabase client elsewhere

router = APIRouter()

RETELL_API_KEY = os.getenv("RETELL_API_KEY")
if not RETELL_API_KEY:
    raise RuntimeError("RETELL_API_KEY must be set")

# instantiate Retell SDK client
client = Retell(api_key=RETELL_API_KEY)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_signature(body: bytes, signature_header: str) -> bool:
    # Use SDK verify if available
    
    try:
        return verify(body, signature=signature_header, api_key=RETELL_API_KEY)
    except Exception:
        return False

@router.post("/webhook/retell")
async def retell_webhook(
    request: Request,
    x_retell_signature: str = Header(None)
):
    body_bytes = await request.body()
    
    # Verify the webhook is from Retell
    if not x_retell_signature or not verify_signature(body_bytes, x_retell_signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(status_code=400, detail="Invalid signature")

    payload = await request.json()
    event = payload.get("event")
    call_data = payload.get("call", {})  # The call object

    retell_call_id = call_data.get("call_id")
    agent_id = call_data.get("agent_id")
    metadata = call_data.get("metadata") or {}
    dynamic_vars = call_data.get("retell_llm_dynamic_variables", {})
    
    logger.info(f"Received webhook event: {event} for call: {retell_call_id}")

    try:
        # Handle different event types
        if event == "call_started":
            # Find the call by retell_call_id and update status
            # Also update with phone number if available
            update_data = {
                "status": "in_progress",
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Update phone number if available in call data
            if "to_number" in call_data:
                update_data["driver_phone"] = call_data["to_number"]
            
            supabase.table("calls").update(update_data).eq("retell_call_id", retell_call_id).execute()
            logger.info(f"Updated call status to in_progress for {retell_call_id}")

        elif event == "call_ended":
            # Has transcript etc
            transcript = call_data.get("transcript") or ""
            # Update DB row
            supabase.table("calls").update({
                "transcript": transcript,
                "status": "ended",
                "updated_at": datetime.utcnow().isoformat()
            }).eq("retell_call_id", retell_call_id).execute()
            logger.info(f"Updated call with transcript for {retell_call_id}")

        elif event == "call_analyzed":
            # Contains post_call_analysis / custom_analysis_data
            analysis = call_data.get("call_analysis", {})
            custom = analysis.get("custom_analysis_data", {})  # per docs
            # Update summary + status
            supabase.table("calls").update({
                "summary": custom,
                "status": "completed",
                "updated_at": datetime.utcnow().isoformat()
            }).eq("retell_call_id", retell_call_id).execute()
            logger.info(f"Updated call with analysis for {retell_call_id}")

        elif event == "call_updated":
            # Handle any other call updates
            update_data = {
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Update any fields that might be present
            if "transcript" in call_data:
                update_data["transcript"] = call_data["transcript"]
            if "status" in call_data:
                update_data["status"] = call_data["status"]
            if "to_number" in call_data:
                update_data["driver_phone"] = call_data["to_number"]
                
            supabase.table("calls").update(update_data).eq("retell_call_id", retell_call_id).execute()
            logger.info(f"Updated call data for {retell_call_id}")

    except Exception as e:
        logger.error(f"Error processing webhook for call {retell_call_id}: {e}")
        # Don't raise the exception to avoid webhook retries for data issues
        return {"status": "error", "message": str(e)}, 200

    # Return 200 to acknowledge receipt
    return {"status": "success"}, 200
