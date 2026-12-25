# Wisecow DevOps Assessment

A containerization and deployment project based on the Wisecow application, demonstrating Docker, Kubernetes, and DevOps deployment practices.

## Project Overview

The Wisecow application generates random fortune messages and displays them with ASCII cow art.

The objective of this project is to containerize the application, deploy it to Kubernetes, and implement an automated CI/CD pipeline.

## Technologies Used

- **Linux / Bash** – Application execution and scripting
- **Docker** – Containerization
- **Docker Hub** – Container image registry
- **Kubernetes** – Application deployment and service management
- **Git & GitHub** – Version control
- **GitHub Actions** – CI/CD automation (implementation in progress)
- **TLS** – Secure application access (implementation in progress)

## Project Structure

```text
wisecow-devops-assessment/
│
├── Dockerfile
├── wisecow.sh
├── .dockerignore
├── README.md
│
└── k8s/
    ├── deployment.yaml
    └── service.yaml
```

## Docker Implementation

### Build Docker Image

```bash
docker build -t wisecow-app:1.0 .
```

### Run Docker Container

```bash
docker run -d --name wisecow-test -p 4499:4499 wisecow-app:1.0
```

### Access Application

```text
http://localhost:4499
```

## Docker Hub

The Docker image is published on Docker Hub:

[sethunaathan/wisecow-app](https://hub.docker.com/r/sethunaathan/wisecow-app)

Pull the image:

```bash
docker pull sethunaathan/wisecow-app:latest
```

## Kubernetes Deployment

The application is deployed using Kubernetes Deployment and Service manifests.

### Apply Deployment

```bash
kubectl apply -f k8s/deployment.yaml
```

### Apply Service

```bash
kubectl apply -f k8s/service.yaml
```

### Verify Kubernetes Resources

```bash
kubectl get deployments
kubectl get pods
kubectl get services
```

### Access Application

```bash
kubectl port-forward service/wisecow-service 8090:80
```

Open:

```text
http://localhost:8090
```

## Implementation Status

| Component | Status |
|---|---|
| Dockerfile and image build | Completed |
| Docker Hub image publishing | Completed |
| Kubernetes Deployment | Completed |
| Kubernetes Service | Completed |
| Application connectivity testing | Completed |
| GitHub Actions CI/CD | In progress |
| TLS configuration | Pending |

## Learning Outcomes

- Containerizing a Linux-based application.
- Building and publishing Docker images.
- Deploying containerized applications using Kubernetes.
- Configuring Kubernetes Deployments and Services.
- Testing application connectivity and troubleshooting deployment issues.
- Understanding CI/CD automation concepts.

## Original Application

This project uses the Wisecow application from:

https://github.com/nyrahul/wisecow

## Author

**Sethunaathan C.**

GitHub: https://github.com/sethu-2005