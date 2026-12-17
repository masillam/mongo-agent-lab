"""A small LangGraph agent with MongoDB tools. Read this file first."""
import os

from bson import json_util
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from pymongo import MongoClient

MODEL_ID = os.getenv("MODEL_ID", "au.anthropic.claude-haiku-5-5")
REGION = os.getenv("AWS_REGION", "ap-southeast-2")

client = MongoClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
                     directConnection=True, serverSelectionTimeoutMS=5000)
db = client["playground"]


@tool
def list_collections() -> list[str]:
    """List the collections in the playground database."""
    return db.list_collection_names()


@tool
def find_documents(collection: str, filter_json: str = "{}", limit: int = 5) -> str:
    """Find documents. filter_json is a MongoDB filter written as JSON."""
    if "$where" in filter_json:
        return "$where is not allowed."
    docs = db[collection].find(json_util.loads(filter_json)).limit(max(1, min(limit, 20)))
    return json_util.dumps(list(docs))


@tool
def insert_document(collection: str, document_json: str) -> str:
    """Insert one document, given as a JSON object."""
    return str(db[collection].insert_one(json_util.loads(document_json)).inserted_id)


TOOLS = [list_collections, find_documents, insert_document]


def build_graph(checkpointer=None):
    llm = ChatBedrockConverse(model=MODEL_ID, region_name=REGION).bind_tools(TOOLS)

    def model(state: MessagesState):
        system = SystemMessage("You help a developer learn MongoDB. Use the tools for real data.")
        return {"messages": [llm.invoke([system] + state["messages"])]}

    g = StateGraph(MessagesState)
    g.add_node("model", model)
    g.add_node("tools", ToolNode(TOOLS))
    g.add_edge(START, "model")
    g.add_conditional_edges("model", tools_condition)  # tool call? -> tools, else end
    g.add_edge("tools", "model")
    return g.compile(checkpointer=checkpointer)
