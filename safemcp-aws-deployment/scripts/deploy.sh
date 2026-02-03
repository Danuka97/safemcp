#!/bin/bash

set -e

# Define variables
STACK_NAME="safemcp-stack"
REGION="us-east-1"
TEMPLATE_FILE="cloudformation/main.yml"
PARAMETERS_FILE="cloudformation/parameters/dev.json" # Change as needed for different environments

# Validate CloudFormation templates
echo "Validating CloudFormation templates..."
aws cloudformation validate-template --template-body file://$TEMPLATE_FILE

# Deploy CloudFormation stack
echo "Deploying CloudFormation stack..."
aws cloudformation deploy \
    --template-file $TEMPLATE_FILE \
    --stack-name $STACK_NAME \
    --parameter-overrides file://$PARAMETERS_FILE \
    --region $REGION \
    --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM

echo "Deployment completed successfully."