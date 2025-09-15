# File: backend/app/agent_configs_routes.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import os

from supabase import create_client

# Load env if needed
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")  # service_role key

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase URL and service key must be provided")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

router = APIRouter()


class AgentConfigOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    system_prompt: str
    retell_settings: Optional[dict]
    retell_agent_id: Optional[str]
    created_at: str


class AgentConfigIn(BaseModel):
    name: str
    description: Optional[str] = None
    system_prompt: str
    retell_settings: Optional[dict] = None
    retell_agent_id: Optional[str] = None


@router.get("/agent_configs", response_model=List[AgentConfigOut])
async def get_agent_configs():
    try:
        resp = supabase.table("agent_configs").select("*").order("created_at", desc=False).execute()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying Supabase: {e}")

    data = getattr(resp, "data", None)
    if data is None:
        # could be an empty table or a supabase error that didn't raise
        return []
    return data


@router.post("/agent_configs", response_model=AgentConfigOut)
async def create_agent_config(cfg: AgentConfigIn):
    insert_obj = {
        "name": cfg.name,
        "description": cfg.description,
        "system_prompt": cfg.system_prompt,
        "retell_settings": cfg.retell_settings or {},
        "retell_agent_id": cfg.retell_agent_id
    }

    try:
        resp = supabase.table("agent_configs").insert(insert_obj).execute()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inserting into Supabase: {e}")

    data = getattr(resp, "data", None)
    if data is None or not isinstance(data, list) or len(data) == 0:
        raise HTTPException(status_code=500, detail="Supabase insert returned no data")
    # the newly inserted row is first in list
    new_cfg = data[0]
    return new_cfg

## Run the app with: uvicorn app.main:app --reload