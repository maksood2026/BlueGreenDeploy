# BlueGreenDeploy 🚀

## Automated Blue-Green Deployment

BlueGreenDeploy is a CI/CD based deployment automation project using Python, Flask, Nginx, GitHub Actions and Terraform.

## Environments
- Blue: V1.0 (Port 5001)
- Green: V2.0 (Port 5002)
- Nginx: Port 8081

## Features
- Automated CI/CD Pipeline
- Blue-Green Deployment
- Production Approval
- Automated Health Monitoring
- Rollback Mechanism
- Terraform Validation
- Nginx Traffic Switching
- Security Headers

## Technology Stack
- Python and Flask
- Nginx
- GitHub Actions
- Terraform
- Git and GitHub
- Pytest
- Windows Task Scheduler

## Run Commands
```bash
python app/app.py
python app/green.py
python scripts/deploy.py
python scripts/rollback.py
python scripts/monitor.py
``` 

## GitHub Repository
https://github.com/maksood2026/BlueGreenDeploy

## System Architecture

![BlueGreenDeploy Architecture](architecture.png)
