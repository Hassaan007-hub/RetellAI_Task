# backend/app/retell_agent_setup.py

import os
from retell import Retell
# from retell.types.agent import PostCallAnalysisDataStringAnalysisData, PostCallAnalysisDataEnumAnalysisData
# from retell.types.agent_create_params import PostCallAnalysisDataStringAnalysisData, PostCallAnalysisDataEnumAnalysisData
from fastapi import FastAPI, Request, Header, HTTPException
from dotenv import load_dotenv

load_dotenv()

RETELL_API_KEY = os.getenv("RETELL_API_KEY")
YOUR_WEBHOOK_URL = os.getenv("RETELL_WEBHOOK_URL")  # Your backend webhook endpoint

if not RETELL_API_KEY or not YOUR_WEBHOOK_URL:
    raise RuntimeError("RETELL_API_KEY and RETELL_WEBHOOK_URL must be set")

client = Retell(api_key=RETELL_API_KEY)

def create_voice_agent():
    """
    Create Retell LLM, Agent, purchase number etc.
    Returns relevant IDs
    """
    # 1. Create custom LLM (if needed)
    llm = client.llm.create(
        general_prompt="You are a professional driver tracking assistant. Your role is to collect location updates, ETAs, and handle emergency situations. Be friendly, professional, and concise in your responses. Always try to be helpful to the driver.",
        model="gpt-4o-mini",  # use a model that is supported
        model_temperature=0.7,
    )

    # 2. Create Agent with the webhook URL
    agent = client.agent.create(
        agent_name="Driver Tracking Assistant",
        voice_id="11labs-Adrian",
        response_engine={
            "type": "retell-llm",
            "llm_id": llm.llm_id
        },
        language="en-US",
        voice_temperature=1.0,
        interruption_sensitivity=0.8,
        enable_backchannel=True,
        backchannel_frequency=0.8,
        backchannel_words=["uh-huh", "okay", "I see"],
        ambient_sound="convention-hall",
        ambient_sound_volume=0.3,
        max_call_duration_ms=30 * 60 * 1000,  # 30 min
        end_call_after_silence_ms=60 * 1000,  # e.g. 1 minute silence
        normalize_for_speech=True,
        webhook_url=YOUR_WEBHOOK_URL,  # important so events are delivered
        post_call_analysis_data=[
            {"type": "enum", "name": "call_outcome", "description": "Main outcome", "choices": ["In-Transit Update", "Arrival Confirmation", "Emergency Detected"]},
            {"type": "enum", "name": "driver_status", "description": "Driver status", "choices": ["Driving", "Delayed", "Arrived"]},
            {"type": "string", "name": "current_location", "description": "Location of driver"},
            {"type": "string", "name": "eta", "description": "ETA"},
            {"type": "enum", "name": "emergency_type", "description": "If emergency: type", "choices": ["Accident", "Breakdown", "Medical", "Other", "None"]},
            {"type": "string", "name": "emergency_location", "description": "emergency location"},
            {"type": "enum", "name": "escalation_status", "description": "Escalation flagged", "choices": ["Escalation Flagged", "No Escalation Needed"]}
        ],
        post_call_analysis_model="gpt-4o-mini"
    )

    # 3. Purchase phone number (if needed)
    phone = client.phone_number.create(
        inbound_agent_id=agent.agent_id,
        outbound_agent_id=agent.agent_id,
        area_code=415,
        nickname="Driver Tracking Number"
    )

    return {
        "llm_id": llm.llm_id,
        "agent_id": agent.agent_id,
        # "voice_agent_phone_number": phone.phone_number
    }
