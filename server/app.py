import sys
import os
from fastapi import FastAPI, HTTPException

# Add the root directory to sys.path so it can find the 'environment' package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from environment.models import ResetRequest, RestockAction, GradeRequest, InventoryObservation, StepResult, GradeResult
from environment.inventory_env import InventoryEnvironment, _SESSIONS
from environment.tasks import list_tasks, grade

app = FastAPI(title="Inventory OpenEnv")
ENV = InventoryEnvironment()

@app.get("/tasks")
async def get_tasks(): 
    return list_tasks()

@app.post("/reset", response_model=InventoryObservation)
async def reset(config: ResetRequest): 
    return ENV.reset(config)

@app.post("/step/{session_id}", response_model=StepResult)
async def step(session_id: str, action: RestockAction):
    if session_id not in _SESSIONS: 
        raise HTTPException(status_code=404, detail="Session not found")
    return ENV.step(session_id, action)

@app.get("/state/{session_id}", response_model=InventoryObservation)
async def state(session_id: str):
    if session_id not in _SESSIONS: 
        raise HTTPException(status_code=404, detail="Session not found")
    return ENV.state(session_id)

@app.post("/grade", response_model=GradeResult)
async def grade_task(req: GradeRequest): 
    return grade(req)

# The validator specifically requires this main() function
def main():
    import uvicorn
    # Use the app object directly
    uvicorn.run(app, host="0.0.0.0", port=7860)

# The validator requires this callable check
if __name__ == "__main__":
    main()