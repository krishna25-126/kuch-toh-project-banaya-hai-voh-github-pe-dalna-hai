import sqlite3

conn = sqlite3.connect('openclaw_agent.db')
c = conn.cursor()
c.execute("DELETE FROM tasks")
c.execute("DELETE FROM agent_log")
c.execute("DELETE FROM subtask_proposals")
conn.commit()
conn.close()
print("Database cleared")