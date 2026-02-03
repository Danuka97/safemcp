#!/bin/bash

set -e

ENVIRONMENT=$1
YOUR_NAME=${2:-danukatheja}
VERSIONING=${3:-false}

if [ -z "$ENVIRONMENT" ]; then
    echo "Usage: ./deploy-lesson2.sh <dev|staging|prod> [your-name] [true|false]"
    echo "Example: ./deploy-lesson2.sh dev danukatheja true"
    exit 1
fi

STACK_NAME="${YOUR_NAME}-${ENVIRONMENT}-stack"

echo "🚀 Deploying stack: $STACK_NAME"
echo "   Environment: $ENVIRONMENT"
echo "   Owner: $YOUR_NAME"
echo "   Versioning: $VERSIONING"

aws cloudformation create-stack \
    --stack-name $STACK_NAME \
    --template-body file://step2-parameters.yml \
    --parameters \
        ParameterKey=Environment,ParameterValue=$ENVIRONMENT \
        ParameterKey=YourName,ParameterValue=$YOUR_NAME \
        ParameterKey=EnableVersioning,ParameterValue=$VERSIONING

echo "⏳ Waiting for stack creation..."
aws cloudformation wait stack-create-complete \
    --stack-name $STACK_NAME

echo "✅ Stack created successfully!"
echo ""
echo "📊 Outputs:"
aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --query 'Stacks[0].Outputs' \
    --output table