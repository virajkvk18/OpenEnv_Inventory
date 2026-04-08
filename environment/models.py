from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from typing import Optional # Ensure this is imported

class InventoryItem(BaseModel):
    sku: str
    stock_on_hand: int
    incoming_stock: int
    lead_time: int
    unit_cost: float
    holding_cost: float

class InventoryObservation(BaseModel):
    session_id: str
    day: int
    inventory: List[InventoryItem]
    demand_history: Dict[str, List[int]]
    total_costs: float
    service_level: float

class Order(BaseModel):
    sku: str
    quantity: int

class RestockAction(BaseModel):
    orders: List[Order]

class StepResult(BaseModel):
    observation: InventoryObservation
    reward: float
    done: bool
    info: Dict[str, Any]


class ResetRequest(BaseModel):
    # Change this line to include a default
    task_id: Optional[str] = "optimize_reorder"

class GradeRequest(BaseModel):
    session_id: str
    task_id: str
    agent_response: Dict[str, Any]

class GradeResult(BaseModel):
    score: float
    success: bool
    feedback: str
