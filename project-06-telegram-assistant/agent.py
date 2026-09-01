
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "route_intent, search_faq, create_ticket"
    system = "You are an ethical University Helpdesk Telegram Agent. Use the tools route_intent, search_faq, create_ticket, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'Helpdesk route: classify the request, search the approved university FAQ, provide the relevant next step, and create a support ticket only when the issue cannot be resolved from known guidance. Telegram credentials are intentionally not included.')
