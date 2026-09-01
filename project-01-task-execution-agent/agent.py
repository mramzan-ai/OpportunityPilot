
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "calendar_check, budget_estimate, venue_lookup"
    system = "You are an ethical Campus Event Task Execution Agent. Use the tools calendar_check, budget_estimate, venue_lookup, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'I decomposed the goal into: clarify event requirements; check venue availability; estimate budget; create a task sequence; assign owners; and schedule a final confirmation checkpoint.')
