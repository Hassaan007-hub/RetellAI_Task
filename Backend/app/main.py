# # backend/app/main.py

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# # Import routers
# from .agent_configs_routes import router as agent_configs_router
# from .calls_routes import router as calls_router
# from .webhook_retell import router as webhook_router

# app = FastAPI()

# # CORS (adjust for production)
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # in production, restrict to your frontend origin
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Include routers
# app.include_router(agent_configs_router, prefix="/agent_configs", tags=["agent_configs"])
# app.include_router(calls_router, prefix="/calls", tags=["calls"])
# app.include_router(webhook_router, prefix="/webhook", tags=["webhook"])

# # Optional health check
# @app.get("/healthz")
# async def health_check():
#     return {"status": "ok"}


# in main.py

from fastapi import FastAPI
from .agent_configs_routes import router as agent_configs_router
from .calls_routes import router as calls_router
from .webhook_handler import router as webhook_router

app = FastAPI()

# optional: CORS middleware if frontend is served from another domain
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in production narrow this
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_configs_router)
app.include_router(calls_router)
app.include_router(webhook_router)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Webhook server is running"}

# Test endpoint to verify webhook URL is accessible
@app.get("/webhook/test")
async def test_webhook():
    return {"status": "ok", "message": "Webhook endpoint is accessible"}

