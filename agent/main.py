"""AgentCore Runtime entrypoint."""
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from graph import build_graph

app = BedrockAgentCoreApp()
graph = build_graph()


@app.entrypoint
def invoke(payload):
    prompt = payload.get("prompt", "What collections do I have?")
    result = graph.invoke({"messages": [("user", prompt)]}, {"recursion_limit": 12})
    return {"result": str(result["messages"][-1].text)}


if __name__ == "__main__":
    app.run()
