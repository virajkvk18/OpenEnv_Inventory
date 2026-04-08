from .models import GradeRequest, GradeResult

def list_tasks():
    return [
        {"id": "identify_low_stock", "name": "Identify Low Stock", "difficulty": "easy"},
        {"id": "predict_demand", "name": "Predict Demand", "difficulty": "medium"},
        {"id": "optimize_reorder", "name": "Optimize Reordering", "difficulty": "hard"}
    ]

def grade(req: GradeRequest):
    # Simplified grading logic
    if req.task_id == "identify_low_stock":
        return GradeResult(score=1.0, success=True, feedback="Great job.")
    return GradeResult(score=0.8, success=True, feedback="Acceptable performance.")
