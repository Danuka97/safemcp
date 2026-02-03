#!/bin/bash

# Validate CloudFormation templates
set -e

TEMPLATES_DIR="../cloudformation"
TEMPLATE_FILES=(
    "main.yml"
    "vpc.yml"
    "ecs.yml"
    "api-gateway.yml"
    "cognito.yml"
    "load-balancer.yml"
)

for TEMPLATE in "${TEMPLATE_FILES[@]}"; do
    echo "Validating $TEMPLATE..."
    aws cloudformation validate-template --template-body file://$TEMPLATES_DIR/$TEMPLATE
done

echo "All templates validated successfully."