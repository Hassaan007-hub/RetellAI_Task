# # backend/app/db.py

# from supabase import create_client
# import os
# from dotenv import load_dotenv

# load_dotenv()

# SUPABASE_URL = os.getenv("SUPABASE_URL")
# SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")  # service_role key

# if not SUPABASE_URL or not SUPABASE_KEY:
#     raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in the environment variables.")

# supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# def list_configs():
#     try:
#         resp = supabase.table("agent_configs").select("*").order("created_at").execute()
#     except Exception as e:
#         print("Exception when calling Supabase:", e)
#         return []

#     data = getattr(resp, "data", None)
#     if data is None:
#         print("No data returned from Supabase.")
#         return []
#     return data

# def get_agent_config_by_id(config_id: str):
#     resp = supabase.table("agent_configs").select("*").eq("id", config_id).execute()
#     data = getattr(resp, "data", None)
#     if data and len(data) > 0:
#         return data[0]
#     return None

# def insert_agent_config(cfg: dict):
#     resp = supabase.table("agent_configs").insert(cfg).execute()
#     data = getattr(resp, "data", None)
#     if data and len(data) > 0:
#         return data[0]
#     return None

# def insert_call(call_obj: dict):
#     """
#     Inserts a new call record into 'calls' table; returns the inserted row.
#     call_obj is a dict with keys: driver_name, driver_phone, load_number, agent_config_id, etc.
#     """
#     resp = supabase.table("calls").insert(call_obj).execute()
#     data = getattr(resp, "data", None)
#     if data and len(data) > 0:
#         return data[0]
#     return None

# def update_call_by_retell_id(retell_id: str, payload: dict):
#     resp = supabase.table("calls").update(payload).eq("retell_call_id", retell_id).execute()
#     return resp

# def update_call_by_db_id(call_db_id: str, payload: dict):
#     """
#     Update a call by the internal primary key 'id'.
#     """
#     resp = supabase.table("calls").update(payload).eq("id", call_db_id).execute()
#     return resp

# def get_call_by_retell_id(retell_id: str):
#     resp = supabase.table("calls").select("*").eq("retell_call_id", retell_id).execute()
#     data = getattr(resp, "data", None)
#     if data and len(data) > 0:
#         return data[0]
#     return None

# def get_call_by_db_id(call_db_id: str):
#     resp = supabase.table("calls").select("*").eq("id", call_db_id).execute()
#     data = getattr(resp, "data", None)
#     if data and len(data) > 0:
#         return data[0]
#     return None

# # Optional: summary & transcript update helper
# def update_transcript_and_status(retell_id: str, transcript: str, status: str = "completed"):
#     payload = {"transcript": transcript, "status": status}
#     resp = supabase.table("calls").update(payload).eq("retell_call_id", retell_id).execute()
#     return resp

# def update_summary(retell_id: str, summary: dict):
#     resp = supabase.table("calls").update({"summary": summary}).eq("retell_call_id", retell_id).execute()
#     return resp

# if __name__ == "__main__":
#     # test
#     configs = list_configs()
#     print("Configs:", configs)


from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")  # service_role key

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in the environment variables.")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def list_configs():
    try:
        resp = supabase.table("agent_configs").select("*").order("created_at").execute()
    except Exception as e:
        print("Exception when calling Supabase:", e)
        return

    data = getattr(resp, "data", None)
    if data is None:
        print("No data returned from Supabase.")
    else:
        print("Configs:", data)

if __name__ == "__main__":
    list_configs()
