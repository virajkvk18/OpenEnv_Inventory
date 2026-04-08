from fastapi import FastAPI, HTTPException, Body, Query
from typing import Optional, List, Dict, Any
from environment.models import InventoryObservation, ResetRequest, RestockAction
from environment.inventory_env import InventoryEnvironment

# 1. Initialize the Environment
ENV = InventoryEnvironment()

# 2. Create the FastAPI app
app = FastAPI(
    title="Inventory Restock OpenEnv",
    version="1.0.0",
    docs_url="/", # Swagger UI at root
    redoc_url=None
)

# --- REQUIRED OPENENV ENDPOINTS ---

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/metadata")
async def metadata():
    return {
        "title": "Inventory Restock Simulation",
        "description": "An environment for optimizing warehouse restocking levels against variable demand.",
        "author": "Viraj",
        "version": "1.0.0",
        "category": "Supply Chain"
    }

@app.get("/schema")
async def schema():
    # Returns the JSON schema of your observation model
    return InventoryObservation.model_json_schema()

@app.get("/tasks")
async def tasks():
    # The 3 tasks required for the project
    return [
        {"id": "identify_low_stock", "name": "Identify Low Stock", "difficulty": "easy"},
        {"id": "predict_demand", "name": "Predict Demand", "difficulty": "medium"},
        {"id": "optimize_reorder", "name": "Optimize Reorder Strategy", "difficulty": "hard"}
    ]

@app.get("/state", response_model=InventoryObservation)
async def state(session_id: str = Query(...)):
    try:
        return ENV.state(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found.")

@app.post("/reset", response_model=InventoryObservation)
async def reset(config: Optional[ResetRequest] = Body(None)): 
    if config is None:
        config = ResetRequest(task_id="optimize_reorder")
    return ENV.reset(config)

@app.post("/step", response_model=InventoryObservation)
async def step(session_id: str, action: RestockAction):
    try:
        # result is a StepResult object; we return the observation part
        result = ENV.step(session_id, action)
        return result.observation
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found.")

@app.post("/mcp")
async def mcp():
    # Model Context Protocol - returns tool definitions for LLMs
    return {
        "tools": [
            {"name": "reset", "description": "Reset the inventory environment"},
            {"name": "step", "description": "Place restocking orders for the day"},
            {"name": "state", "description": "Get current inventory status"}
        ]
    }

# --- ENTRY POINT ---

def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()
