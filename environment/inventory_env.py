import uuid
import random
from .models import InventoryItem, InventoryObservation, RestockAction, StepResult, ResetRequest

_SESSIONS = {}

class InventorySimulator:
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.day = 1
        self.max_days = 14
        self.total_costs = 0.0
        self.demand_met = 0
        self.total_demand = 0
        self.inventory = {
            "SKU_A": {"stock": 50, "lead_time": 2, "cost": 10.0, "holding": 0.1, "transit": []},
            "SKU_B": {"stock": 20, "lead_time": 4, "cost": 25.0, "holding": 0.5, "transit": []},
            "SKU_C": {"stock": 100, "lead_time": 1, "cost": 5.0, "holding": 0.05, "transit": []}
        }
        self.history = {sku: [random.randint(5, 15) for _ in range(7)] for sku in self.inventory}

    def get_observation(self) -> InventoryObservation:
        inv_list = [
            InventoryItem(
                sku=k, stock_on_hand=v["stock"], 
                incoming_stock=sum(q for q, d in v["transit"]),
                lead_time=v["lead_time"], unit_cost=v["cost"], holding_cost=v["holding"]
            ) for k, v in self.inventory.items()
        ]
        return InventoryObservation(
            session_id=self.session_id,
            day=self.day,
            inventory=inv_list,
            demand_history=self.history,
            total_costs=self.total_costs,
            service_level=(self.demand_met / self.total_demand) if self.total_demand > 0 else 1.0
        )

    def step(self, action: RestockAction) -> StepResult:
        reward = 0.0
        daily_holding_cost = 0.0
        for order in action.orders:
            if order.quantity > 0:
                sku = order.sku
                arrival_day = self.day + self.inventory[sku]["lead_time"]
                self.inventory[sku]["transit"].append([order.quantity, arrival_day])
                self.total_costs += 1.0
        for sku, data in self.inventory.items():
            arrived = sum(q for q, d in data["transit"] if d <= self.day)
            data["stock"] += arrived
            data["transit"] = [item for item in data["transit"] if item[1] > self.day]
            demand = random.randint(8, 12)
            self.total_demand += demand
            met = min(demand, data["stock"])
            self.demand_met += met
            data["stock"] -= met
            stockout_penalty = (demand - met) * 2.0
            daily_holding_cost += data["stock"] * data["holding"]
            reward -= (stockout_penalty + (data["stock"] * data["holding"]))
            self.history[sku].append(demand)
        self.total_costs += daily_holding_cost
        self.day += 1
        return StepResult(observation=self.get_observation(), reward=max(-1.0, reward/100.0), done=self.day > self.max_days, info={})

class InventoryEnvironment:
    def reset(self, config: ResetRequest):
        sim = InventorySimulator()
        _SESSIONS[sim.session_id] = sim
        return sim.get_observation()
    def step(self, session_id: str, action: RestockAction):
        return _SESSIONS[session_id].step(action)
    def state(self, session_id: str):
        return _SESSIONS[session_id].get_observation()
