#!/bin/bash
# Stops the instance (data is kept, disk still billed). "start" turns it back on.
source "$(dirname "$0")/common.sh"
ACTION=stop; [ "${1:-}" = start ] && ACTION=start
aws ec2 $ACTION-instances --instance-ids "$(output InstanceId)" --output table
