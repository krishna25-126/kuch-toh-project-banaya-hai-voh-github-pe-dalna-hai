import asyncio
from src.plane_client import get_issues

TODO_STATE = "33a8760a-a263-47cb-9599-41546d17fcfa"

async def test():
    issues = await get_issues()
    parent_tasks = [i for i in issues if not i.get("parent")]
    
    print("Parent tasks:")
    for issue in parent_tasks:
        state  = issue.get("state")
        name   = issue.get("name")
        is_todo = state == TODO_STATE
        print(f"  {name}")
        print(f"  State ID : {state}")
        print(f"  Is Todo  : {is_todo}")
        print()

asyncio.run(test())