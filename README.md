# MongoDB + LangGraph + Bedrock + AgentCore lab (MacBook, Sydney)

    Mac (Kiro, chat.py) --SSM tunnel--> EC2 t4g.small: MongoDB 8.0 in Docker
    AgentCore Runtime ----VPC private IP----^        --> Bedrock (VPC endpoint)

No inbound ports are open to the internet. Do Parts 1-4 first; Part 5 is AgentCore.

## Cost (rough US$, check the AWS pricing pages)
| Item | About |
|---|---|
| EC2 t4g.small + public IPv4 + 20 GB disk, left on 24/7 | $20-25 a month |
| Extra VPC endpoints for AgentCore (Part 5), left on | $35-45 a month |
| Bedrock and AgentCore | pay per use, small for learning |

Set a budget alert first: AWS Console > Billing > Budgets > Create budget > $20.

## Part 1. AWS account (once)
1. Turn on MFA for the root user, and don't create root access keys.
2. In IAM Identity Center, enable it, create a user for yourself and give it
   AdministratorAccess on your account. (Broad on purpose for a personal sandbox.)
3. Note the "AWS access portal URL".
4. Console, region Sydney > Bedrock > Model catalog > Claude Haiku 5.5 > open in playground
   and send "hi". If asked for Anthropic use case details, fill them in.

## Part 2. Mac tools (once)
Install Homebrew from https://brew.sh if `brew -v` fails. Then:

    brew install awscli python@3.12 node uv
    brew install --cask session-manager-plugin
    node -v          # must be 20.12 or newer

Sign in to AWS:

    aws configure sso      # paste portal URL; SSO region = where you enabled it
                           # default region ap-southeast-2, profile name: lab
    export AWS_PROFILE=lab
    aws sts get-caller-identity

In each new terminal run `export AWS_PROFILE=lab`. If the session expires: `aws sso login`.

Kiro: download the IDE from https://kiro.dev and sign in. Optional CLI:

    curl -fsSL https://cli.kiro.dev/install | bash
    kiro-cli login

Unzip this folder and open it in Kiro. `.kiro/steering/project.md` tells Kiro your rules.

## Part 3. Start MongoDB
    cd mongo-agent-lab
    chmod +x scripts/*.sh
    ./scripts/up.sh

Wait about 3 minutes, then in a SECOND terminal (export AWS_PROFILE=lab):

    ./scripts/tunnel.sh      # leave running

## Part 4. Run the agent on your Mac
    python3.12 -m venv .venv
    source .venv/bin/activate
    pip3 install -r requirements.txt
    source .env
    export MONGODB_URI="mongodb://lab:${MONGO_PASSWORD}@localhost:27017/?authSource=admin"
    python3 scripts/check.py
    python3 agent/chat.py

Try: "add a book called Beloved from 1987", then "what did I just add?"
Optional GUI: `brew install --cask mongodb-compass` and paste the value of $MONGODB_URI.

## Part 5. Deploy to AgentCore
1. Add private networking (starts the extra endpoint charges):

       ./scripts/up.sh agent

2. Install the CLI and create a project inside this folder:

       npm install -g @aws/agentcore
       agentcore create --name MongoAgent --template agent-python-langchain

3. Wire in this lab's agent, then add its libraries:

       python3 scripts/configure_agentcore.py MongoAgent
       cd MongoAgent/app/agent      # use the "Code folder" the script printed
       uv add pymongo langchain-aws langgraph bedrock-agentcore
       cd ../../..

4. Deploy and call it (inside MongoAgent):

       cd MongoAgent
       agentcore deploy
       agentcore status
       agentcore invoke --runtime agent --payload '{"prompt":"List books after 1900"}'

The first deploy takes several minutes and may ask to bootstrap CDK: say yes.
`agentcore dev` runs it locally (keep the tunnel open and MONGODB_URI exported).

## Part 6. Clean up (in this order)
1. Inside MongoAgent: `agentcore remove all`, then `agentcore deploy`
2. From the lab folder: `./scripts/down.sh`
3. AgentCore's network interfaces can take hours to disappear. If deletion fails,
   wait and run down.sh again.
4. Check CloudFormation, EC2 and VPC in Sydney for leftovers. The CDKToolkit stack
   (created by bootstrap) can stay or be deleted by hand.

Pausing instead: `./scripts/stop.sh` and `./scripts/stop.sh start`. To drop only the
endpoint charges, remove the agent first (step 1), then run `./scripts/up.sh`.

## Learning path with Kiro
1. "Explain agent/graph.py node by node."
2. "Add an aggregate tool that is read-only and capped at 20 results."
3. "Add a human approval step before insert_document using LangGraph interrupt."
4. "Write tests for the tools."
5. Read traces: `agentcore traces` and CloudWatch.

## Troubleshooting
- `pip: command not found`: use pip3, inside the activated .venv.
- `TargetNotConnected` from tunnel: wait a few minutes; instance must be running.
- Auth or connection refused: first boot not finished. Check in Console >
  EC2 > Connect > Session Manager: `sudo docker logs mongo`.
- Deleted .env after creating the database: run down.sh and start again.
- Bedrock AccessDenied or bad model ID: finish Part 1 step 4, or
  `export MODEL_ID=au.anthropic.claude-haiku-4-5-20251001-v1:0` (local runs).
- Agent deploys but times out: run `./scripts/up.sh agent` again and check logs.
- Unsupported Availability Zone on deploy: see "AgentCore VPC supported AZs" in AWS docs
  and change the zone index of PrivateA/PrivateB in infra/mongo-lab.yaml.
- CLI options change often: `agentcore create --help`, or run `agentcore create` alone
  and pick the Python LangChain/LangGraph template.

## Not for real data
One instance, no backups, password visible in the instance user data and runtime settings.
