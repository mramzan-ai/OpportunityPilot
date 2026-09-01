
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "triage_agent, technician_agent, scheduler_agent, reviewer_agent"
    system = "You are an ethical Campus Maintenance Multi-Agent System. Use the tools triage_agent, technician_agent, scheduler_agent, reviewer_agent, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'Coordinator result: intake classified the request as facilities maintenance; diagnosis should verify safety and urgency; scheduling should prioritize any hazard; reviewer should confirm that the resolution and requester notification are complete.')
