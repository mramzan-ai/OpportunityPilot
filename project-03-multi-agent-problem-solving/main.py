
from agent import execute
print("Campus Maintenance Multi-Agent System — type 'exit' to quit")
while True:
    try: goal = input("You: ").strip()
    except EOFError: break
    if goal.lower() in {"exit", "quit"}: break
    if goal: print("\nAgent:", execute(goal), "\n")
