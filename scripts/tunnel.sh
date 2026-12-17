#!/bin/bash
# Forwards localhost:27017 on your Mac to MongoDB. Leave this running.
source "$(dirname "$0")/common.sh"
aws ssm start-session --target "$(output InstanceId)" \
  --document-name AWS-StartPortForwardingSession \
  --parameters '{"portNumber":["27017"],"localPortNumber":["27017"]}'
