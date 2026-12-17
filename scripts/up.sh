#!/bin/bash
# Usage: ./scripts/up.sh          (database only)
#        ./scripts/up.sh agent    (also add private networking for AgentCore)
source "$(dirname "$0")/common.sh"
[ -f .env ] || { echo "MONGO_PASSWORD=$(openssl rand -hex 16)" > .env; chmod 600 .env; }
source .env
NET=false; [ "${1:-}" = agent ] && NET=true
aws cloudformation deploy --stack-name "$STACK" --template-file infra/mongo-lab.yaml \
  --capabilities CAPABILITY_IAM \
  --parameter-overrides MongoP="$MONGO_PASSWORD" EnableAgentNetworking=$NET
echo "Done. Wait about 3 minutes on first boot, then run ./scripts/tunnel.sh"
