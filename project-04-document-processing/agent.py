
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared.runtime import run_llm

def execute(goal: str) -> str:
    tools = "extract_fields, validate_schema, retrieve_policy"
    system = "You are an ethical University Document Processing Agent. Use the tools extract_fields, validate_schema, retrieve_policy, explain assumptions, and require human approval before irreversible actions."
    user = f"Goal: {goal}\nAvailable tools: {tools}\nReturn a concise, step-by-step result."
    return run_llm(system, user, 'Structured review: document_type detected; required identity and date fields should be checked; missing or ambiguous values must be flagged; policy validation should happen before approval. This demo intentionally requires human review for uncertain fields.')
