# File: backend/app/calls_routes.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import os
import uuid
from datetime import datetime

from supabase import create_client
from retell import Retell
import requests

# Load env if needed
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
RETELL_API_KEY = os.getenv("RETELL_API_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase URL and service key must be provided")

if not RETELL_API_KEY:
    raise RuntimeError("Retell API key must be provided")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
retell_client = Retell(api_key=RETELL_API_KEY)

router = APIRouter()


class CallOut(BaseModel):
    id: str
    retell_call_id: Optional[str]
    driver_name: Optional[str]
    driver_phone: str
    load_number: Optional[str]
    agent_config_id: Optional[str]
    status: str
    transcript: Optional[str]
    summary: Optional[dict]
    created_at: str


class StartCallRequest(BaseModel):
    driver_name: str
    load_number: str


@router.get("/calls", response_model=List[CallOut])
async def get_calls():
    """Get all calls from the database"""
    try:
        resp = supabase.table("calls").select("*").order("created_at", desc=True).execute()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying calls: {e}")

    data = getattr(resp, "data", None)
    if data is None:
        return []
    return data


@router.get("/calls/{call_id}", response_model=CallOut)
async def get_call(call_id: str):
    """Get a specific call by ID"""
    try:
        resp = supabase.table("calls").select("*").eq("id", call_id).execute()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying call: {e}")

    data = getattr(resp, "data", None)
    if not data or len(data) == 0:
        raise HTTPException(status_code=404, detail="Call not found")
    
    return data[0]


@router.post("/start_call")
async def start_call(request: StartCallRequest):
    """Start a new call using Retell AI"""
    try:
        # Get the Retell agent ID from environment
        retell_agent_id = os.getenv("RETELL_AGENT_ID")
        
        if not retell_agent_id:
            raise HTTPException(status_code=400, detail="Retell agent ID not configured. Please set RETELL_AGENT_ID environment variable.")

        # Create call record in database first
        call_id = str(uuid.uuid4())
        call_data = {
            "id": call_id,
            "driver_name": request.driver_name,
            "driver_phone": "N/A",  # We'll get this from the webhook
            "load_number": request.load_number,
            "agent_config_id": None,  # No agent config since we're using Retell UI
            "status": "initiating",
            "created_at": datetime.utcnow().isoformat()
        }

        # Insert call into database
        supabase.table("calls").insert(call_data).execute()

        # For now, create a mock call without actually calling Retell API
        # This allows us to test the frontend-backend connection
        try:
            print(f"Creating mock call for testing - Agent ID: {retell_agent_id}")
            print("NOTE: To make real calls, you need to:")
            print("1. Go to https://retellai.com/dashboard")
            print("2. Purchase a phone number")
            print("3. Add RETELL_PHONE_NUMBER to your .env file")
            
            # Generate a mock Retell call ID
            retell_call_id = f"retell_{call_id[:8]}"
            print(f"Mock Retell call created: {retell_call_id}")
            
            # Update call with mock Retell call ID
            supabase.table("calls").update({
                "retell_call_id": retell_call_id,
                "status": "in_progress"
            }).eq("id", call_id).execute()

            return {
                "call_id": call_id,
                "retell_call_id": retell_call_id,
                "status": "started"
            }
            
        except Exception as e:
            print(f"Error creating Retell call: {e}")
            # Update call status to failed
            supabase.table("calls").update({
                "status": "failed"
            }).eq("id", call_id).execute()
            
            raise HTTPException(status_code=500, detail=f"Failed to start call with Retell: {str(e)}")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=f"Error starting call: {str(e)}")


@router.put("/calls/{call_id}")
async def update_call(call_id: str, update_data: dict):
    """Update a call record"""
    try:
        update_data["updated_at"] = datetime.utcnow().isoformat()
        resp = supabase.table("calls").update(update_data).eq("id", call_id).execute()
        
        data = getattr(resp, "data", None)
        if not data or len(data) == 0:
            raise HTTPException(status_code=404, detail="Call not found")
        
        return data[0]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating call: {e}")


@router.delete("/calls/{call_id}")
async def delete_call(call_id: str):
    """Delete a call record"""
    try:
        resp = supabase.table("calls").delete().eq("id", call_id).execute()
        return {"message": "Call deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting call: {e}")
