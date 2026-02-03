#!/bin/bash

# This script cleans up the AWS resources created by the CloudFormation stack.

STACK_NAME="your-stack-name"  # Replace with your CloudFormation stack name

# Delete the CloudFormation stack
aws cloudformation delete-stack --stack-name $STACK_NAME

# Wait for the stack to be deleted
aws cloudformation wait stack-delete-complete --stack-name $STACK_NAME

echo "Cleanup completed. The stack $STACK_NAME has been deleted."