"""Copy the agent into an AgentCore CLI project and point it at the VPC.
Usage (from the lab folder, venv active): python3 scripts/configure_agentcore.py MongoAgent
"""
import json, os, shutil, sys
from pathlib import Path
import boto3

lab = Path(__file__).resolve().parent.parent
project = lab / (sys.argv[1] if len(sys.argv) > 1 else "MongoAgent")
region = os.environ.get("AWS_REGION", "ap-southeast-2")
env = dict(l.split("=", 1) for l in (lab / ".env").read_text().split())

stack = boto3.client("cloudformation", region_name=region).describe_stacks(StackName="mongo-lab")["Stacks"][0]
out = {o["OutputKey"]: o["OutputValue"] for o in stack["Outputs"]}

cfg_path = project / "agentcore" / "agentcore.json"
cfg = json.loads(cfg_path.read_text())
runtime = cfg["runtimes"][0]
runtime["networkMode"] = "VPC"
runtime["networkConfig"] = {"subnets": out["Subnets"].split(","),
                            "securityGroups": [out["AgentSecurityGroup"]]}
runtime["entrypoint"] = "main.py"
runtime["envVars"] = [{"name": "MONGODB_URI", "value":
    f"mongodb://lab:{env['MONGO_PASSWORD']}@{out['MongoPrivateIp']}:27017/?authSource=admin"}]
cfg["memories"] = []  # this lab stores data in MongoDB, not AgentCore Memory
cfg_path.write_text(json.dumps(cfg, indent=2))

code = project / runtime["codeLocation"]
for name in ("main.py", "graph.py"):
    shutil.copy(lab / "agent" / name, code / name)

account = boto3.client("sts").get_caller_identity()["Account"]
(project / "agentcore" / "aws-targets.json").write_text(
    json.dumps([{"name": "default", "account": account, "region": region}], indent=2))
print(f"Configured runtime '{runtime['name']}'. Code folder: {code}")
