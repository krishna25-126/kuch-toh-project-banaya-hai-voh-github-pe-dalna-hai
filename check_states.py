import asyncio
from src.plane_client import get_issues

async def test():
    issues = await get_issues()
    for issue in issues:
        name     = issue['name']
        state_id = issue.get('state')
        parent   = issue.get('parent')
        print(name, '|', state_id, '| parent:', parent)

asyncio.run(test())