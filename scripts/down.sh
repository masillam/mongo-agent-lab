#!/bin/bash
# Deletes the database stack and ALL its data.
source "$(dirname "$0")/common.sh"
read -r -p "Delete stack $STACK and all data? (yes/no) " ok
[ "$ok" = yes ] || exit 0
aws cloudformation delete-stack --stack-name "$STACK"
aws cloudformation wait stack-delete-complete --stack-name "$STACK"
echo "Deleted."
