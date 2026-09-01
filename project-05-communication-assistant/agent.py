
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "check_threshold, draft_email, draft_push_notification"
    system = "You are an ethical Student Attendance Communication Assistant. Use the tools check_threshold, draft_email, draft_push_notification, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'Draft prepared: notify the student privately, state the attendance percentage and relevant course, explain the support options, and invite a response. The message remains a draft until a staff member approves it; no message is sent automatically.')
