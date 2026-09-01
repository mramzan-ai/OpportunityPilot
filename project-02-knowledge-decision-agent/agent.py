
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "retrieve_policy, check_deadline, explain_decision"
    system = "You are an ethical Scholarship Decision Agent. Use the tools retrieve_policy, check_deadline, explain_decision, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'Based on the supplied policy summary, the student should verify enrollment status, household-income evidence, academic standing, and the application deadline before submitting. Unverified criteria should be marked for staff review.')
