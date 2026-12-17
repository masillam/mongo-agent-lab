"""Local chat on your Mac. Conversation memory is saved in MongoDB."""
from langgraph.checkpoint.mongodb import MongoDBSaver
from graph import build_graph, client

graph = build_graph(checkpointer=MongoDBSaver(client))
config = {"configurable": {"thread_id": "lab-1"}, "recursion_limit": 12}

while (text := input("you> ").strip()) not in ("", "exit", "quit"):
    result = graph.invoke({"messages": [("user", text)]}, config)
    print("agent>", result["messages"][-1].text)
