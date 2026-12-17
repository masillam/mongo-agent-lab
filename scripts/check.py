"""Checks MongoDB (through the tunnel) and Bedrock, and adds sample data."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))
from graph import db, build_graph

db.client.admin.command("ping")
print("MongoDB OK")
if db.books.count_documents({}) == 0:
    db.books.insert_many([{"title": "Dune", "year": 1965}, {"title": "Emma", "year": 1815}])
r = build_graph().invoke({"messages": [("user", "Which books were published after 1900?")]})
print("Bedrock OK:", r["messages"][-1].text)
