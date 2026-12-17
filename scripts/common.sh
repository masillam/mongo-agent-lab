set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export AWS_REGION="${AWS_REGION:-ap-southeast-2}"
STACK=mongo-lab
output() { aws cloudformation describe-stacks --stack-name "$STACK" \
  --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
