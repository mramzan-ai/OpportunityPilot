
import os
from typing import Callable
from dotenv import load_dotenv
load_dotenv()

def run_llm(system: str, user: str, fallback: str) -> str:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return fallback
    try:
        from langchain_groq import ChatGroq
        model = ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"), temperature=0.2, api_key=key)
        response = model.invoke([{"role": "system", "content": system}, {"role": "user", "content": user}])
        return response.content if isinstance(response.content, str) else str(response.content)
    except Exception as exc:
        return f"Live model unavailable ({type(exc).__name__}).\n\n{fallback}"

def tool(name: str, fn: Callable, description: str):
    return {"name": name, "description": description, "run": fn}
