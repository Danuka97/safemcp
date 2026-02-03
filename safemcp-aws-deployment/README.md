# safemcp-aws-deployment

This project provides a CloudFormation-based deployment for the SafeMCP application, integrating various AWS services to ensure a scalable and secure environment. The deployment includes configurations for VPC, ECS, API Gateway, and user authentication via Microsoft using Amazon Cognito.

## Project Structure

- **cloudformation/**: Contains CloudFormation templates for deploying AWS resources.
  - **main.yml**: The main template that orchestrates the deployment of all resources.
  - **vpc.yml**: Defines the VPC resources, including subnets and route tables.
  - **ecs.yml**: Sets up ECS resources for running application containers.
  - **api-gateway.yml**: Configures the API Gateway with endpoints and methods.
  - **cognito.yml**: Sets up Amazon Cognito for user authentication.
  - **load-balancer.yml**: Defines load balancer resources for traffic distribution.
  - **parameters/**: Contains environment-specific parameter files.
    - **dev.json**: Development environment parameters.
    - **staging.json**: Staging environment parameters.
    - **prod.json**: Production environment parameters.

- **scripts/**: Contains shell scripts for deployment automation.
  - **deploy.sh**: Automates the deployment process using AWS CLI.
  - **validate.sh**: Validates CloudFormation templates for correctness.
  - **cleanup.sh**: Removes deployed resources by deleting the CloudFormation stack.

- **docker/**: Contains Docker configuration files.
  - **Dockerfile**: Instructions for building the Docker image for the application.
  - **docker-compose.yml**: Defines services for local Docker environment.

- **.github/**: Contains GitHub Actions workflows for CI/CD.
  - **workflows/**: Automation workflows for deployment to different environments.
    - **deploy-dev.yml**: Workflow for deploying to the development environment.
    - **deploy-staging.yml**: Workflow for deploying to the staging environment.
    - **deploy-prod.yml**: Workflow for deploying to the production environment.

## Setup Instructions

1. **Clone the repository**:
   ```
   git clone <repository-url>
   cd safemcp-aws-deployment
   ```

2. **Configure AWS CLI**:
   Ensure that the AWS CLI is installed and configured with the necessary permissions to deploy resources.

3. **Deploy the CloudFormation stack**:
   Use the provided scripts to deploy the stack:
   ```
   ./scripts/deploy.sh
   ```

4. **Validate templates**:
   Before deployment, validate the CloudFormation templates:
   ```
   ./scripts/validate.sh
   ```

5. **Cleanup resources**:
   To remove deployed resources, run:
   ```
   ./scripts/cleanup.sh
   ```

## Usage

After deployment, the application can be accessed via the API Gateway endpoints configured in the `api-gateway.yml` template. Ensure that Microsoft authentication is set up correctly in the Cognito user pool for user access.

For further details on each component, refer to the respective CloudFormation templates and scripts.