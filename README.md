# Wisecow Cloud Deployment

Wisecow Cloud Deployment is a containerized Linux application project that demonstrates an end-to-end DevOps workflow: application containerization, Docker image publishing, Kubernetes deployment, TLS-enabled local ingress, and automated CI/CD with GitHub Actions.

- **Repository:** [sethu-2005/wisecow-cloud-deployment](https://github.com/sethu-2005/wisecow-cloud-deployment)
- **Docker Hub:** [sethunaathan/wisecow-app](https://hub.docker.com/r/sethunaathan/wisecow-app)

## Project Overview

The Wisecow application generates a random Linux fortune and renders it as ASCII cow art. This project packages that application for Docker and deploys it to a local Kubernetes cluster behind a Traefik ingress endpoint.

The implemented workflow is:

1. Build the application in an Ubuntu 22.04 Docker image.
2. Publish `latest` and commit-specific image tags to Docker Hub.
3. Deploy the image through Kubernetes Deployment and NodePort Service resources.
4. Route the local `wisecow.local` hostname through Traefik.
5. Secure local HTTPS access with a Kubernetes TLS Secret.
6. Deploy successful CI builds to the local cluster through a Windows self-hosted GitHub Actions runner.

The deployment is intended for a local environment. It is not configured or documented as a publicly hosted service.

## Project Objectives

- Package a Bash-based application into a portable container.
- Publish versioned container images to a public registry.
- Use Kubernetes resources to run and expose a container.
- Configure local HTTPS with Traefik and a TLS Secret.
- Implement automated build and deployment workflows.
- Demonstrate the operational steps used to verify and troubleshoot a container deployment.

## Architecture Overview

```mermaid
flowchart LR
    Developer[Developer] -->|Push or pull request| GitHub[GitHub Repository]
    GitHub --> CI[GitHub Actions CI Pipeline]
    CI -->|Push event only| DockerHub[Docker Hub]
    CI -->|Successful workflow run| CD[GitHub Actions CD Pipeline]
    CD -->|Windows self-hosted runner| Kubectl[kubectl]
    Kubectl --> Deployment[wisecow-deployment]
    Deployment --> Pod[Wisecow Pod<br/>Port 4499]

    Client[Local HTTPS Client] -->|wisecow.local| Traefik[Traefik Ingress Controller]
    Traefik -->|TLS termination| Ingress[wisecow-ingress]
    Ingress --> Service[wisecow-service<br/>Port 80]
    Service --> Pod

    TLS[wisecow-tls Secret] -.-> Traefik
```

## Technology Stack

| Technology | Implementation in this project |
|---|---|
| Linux | Ubuntu 22.04 container runtime |
| Bash | Application HTTP server and request handling |
| Docker | Builds and runs the application container |
| Docker Hub | Stores `sethunaathan/wisecow-app` images |
| Kubernetes | Runs the Deployment, NodePort Service, and Ingress |
| kubectl | Applies manifests and manages image rollouts |
| Helm | Deployment technology identified in the project scope; no Helm chart or Helm values files are included |
| Traefik | Kubernetes ingress controller referenced by `wisecow-ingress` |
| GitHub Actions | Runs CI and CD workflows |
| Self-hosted runner | Windows runner with local Kubernetes access |
| OpenSSL | Creates a local self-signed certificate |
| TLS / HTTPS | Encrypts local traffic through the configured Ingress |

## Application and Deployment Workflow

### Application

The application uses:

- `fortune-mod` to generate a random message.
- `cowsay` to format the message as ASCII art.
- `netcat-openbsd` to listen for HTTP connections.
- Bash to process requests and return an HTTP `200` response.

The application listens on TCP port `4499`.

### Deployment

1. Docker builds [wisecow.sh](wisecow.sh) and the Ubuntu runtime environment into an image.
2. GitHub Actions builds and publishes the image to Docker Hub for pushes to `main`.
3. Kubernetes pulls `sethunaathan/wisecow-app:latest` for initial deployment.
4. The CD workflow updates the Deployment container to the commit-specific image SHA.
5. The Service forwards port `80` to container port `4499`.
6. Traefik routes `wisecow.local` traffic to the Service and terminates TLS.

## Repository Structure

```text
wisecow-cloud-deployment/
├── .github/
│   └── workflows/
│       ├── ci-cd.yaml
│       └── cd.yaml
├── k8s/
│   ├── deployment.yaml
│   ├── ingress.yaml
│   └── service.yaml
├── screenshots/
├── .dockerignore
├── Dockerfile
├── LICENSE
├── README.md
└── wisecow.sh
```

The `screenshots/` directory is present, but the snapshot names do not match the exact names requested below.

## Docker

### Dockerfile behavior

[Dockerfile](Dockerfile) is based on `ubuntu:22.04`. It:

- Installs `fortune-mod`, `cowsay`, `netcat-openbsd`, and Bash.
- Sets `/app` as the working directory.
- Copies [wisecow.sh](wisecow.sh).
- Marks the script as executable.
- Exposes container port `4499`.
- Starts the application with Bash.

### Build the image

Run from the repository root:

```bash
docker build -t wisecow-app:local .
```

### Run the container

```bash
docker run --rm --name wisecow-app -p 4499:4499 wisecow-app:local
```

Open:

```text
http://localhost:4499
```

### Docker Hub image

The published image is:

```text
sethunaathan/wisecow-app
```

The CI workflow publishes:

| Tag | Purpose |
|---|---|
| `latest` | Most recent image from a successful push workflow |
| `<commit-sha>` | Image associated with the exact source commit |

Pull and run the latest published image:

```bash
docker pull sethunaathan/wisecow-app:latest
docker run --rm --name wisecow-app -p 4499:4499 sethunaathan/wisecow-app:latest
```

## Kubernetes Deployment

### Deployment

[k8s/deployment.yaml](k8s/deployment.yaml) creates `wisecow-deployment` with:

| Setting | Value |
|---|---|
| Replicas | `1` |
| Container image | `sethunaathan/wisecow-app:latest` |
| Container port | `4499` |
| Image pull policy | `Always` |
| Memory request | `64Mi` |
| Memory limit | `256Mi` |
| CPU request | `100m` |
| CPU limit | `500m` |

### Service

[k8s/service.yaml](k8s/service.yaml) creates `wisecow-service` as a NodePort:

| Setting | Value |
|---|---|
| Service port | `80` |
| Target port | `4499` |
| NodePort | `30499` |

### Apply Kubernetes resources

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

### Verify Kubernetes resources

```bash
kubectl get deployments,pods,services
kubectl get ingress
kubectl get secret wisecow-tls
kubectl describe deployment wisecow-deployment
kubectl describe service wisecow-service
kubectl describe ingress wisecow-ingress
kubectl rollout status deployment/wisecow-deployment --timeout=180s
```

### Test the Service directly

```bash
kubectl port-forward service/wisecow-service 8090:80
```

In a separate terminal:

```bash
curl http://localhost:8090
```

## Automated CI Pipeline

The workflow at [.github/workflows/ci-cd.yaml](.github/workflows/ci-cd.yaml) is named `Wisecow CI Pipeline`.

It runs on:

- Pushes to `main`.
- Pull requests targeting `main`.

The workflow:

1. Checks out the repository using `actions/checkout@v4`.
2. Configures Docker Buildx.
3. Logs in to Docker Hub only for push events.
4. Builds the Docker context.
5. Publishes `latest` and the Git commit SHA tags for push events.

Pull-request builds are compiled but are not pushed because the workflow enables `push` only for `github.event_name == 'push'`.

Docker Hub authentication uses GitHub Actions secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

## Continuous Deployment Workflow

The workflow at [.github/workflows/cd.yaml](.github/workflows/cd.yaml) is named `Wisecow CD Pipeline`.

It uses `workflow_run` to start after `Wisecow CI Pipeline` completes. Deployment continues only when the CI workflow concludes successfully.

The deployment job runs on a self-hosted runner matching:

```text
self-hosted
Windows
X64
```

The workflow:

1. Displays the current Kubernetes context.
2. Lists cluster nodes.
3. Builds an image name using the CI workflow's source commit SHA.
4. Runs `kubectl set image` on `wisecow-deployment`.
5. Waits for the rollout to complete.

The deployed container image follows this format:

```text
sethunaathan/wisecow-app:<commit-sha>
```

## Traefik Ingress Configuration

[k8s/ingress.yaml](k8s/ingress.yaml) creates `wisecow-ingress` with:

| Setting | Value |
|---|---|
| Ingress class | `traefik` |
| Local host | `wisecow.local` |
| TLS host | `wisecow.local` |
| TLS Secret | `wisecow-tls` |
| Ingress path | `/` |
| Path type | `Prefix` |
| Backend Service | `wisecow-service` |
| Backend port | `80` |

The cluster must already have a working Traefik ingress controller. The Ingress manifest does not install or configure Traefik itself.

## TLS and HTTPS Configuration

The repository defines the TLS Secret reference in the Ingress manifest, but it does not contain certificate or private-key files.

Generate a local self-signed certificate for testing:

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout wisecow.local.key \
  -out wisecow.local.crt \
  -subj "/CN=wisecow.local" \
  -addext "subjectAltName=DNS:wisecow.local"
```

Create the Kubernetes TLS Secret:

```bash
kubectl create secret tls wisecow-tls \
  --cert=wisecow.local.crt \
  --key=wisecow.local.key
```

This certificate is self-signed and is intended only for local testing. It is not a production trust certificate.

### Configure the local hostname

Add an entry to the Windows hosts file at:

```text
C:\Windows\System32\drivers\etc\hosts
```

Example entry for a cluster exposed on the local machine:

```text
127.0.0.1 wisecow.local
```

Map `wisecow.local` to the address and port exposed by the local Traefik installation. The HTTPS port is environment-specific and is not defined by the repository manifests.

Test HTTPS with the certificate warning bypassed for local testing:

```bash
curl -k https://wisecow.local:<traefik-https-port>/
```

Replace `<traefik-https-port>` with the actual Traefik HTTPS port.

## Local Development and Testing

### Prerequisites

- Docker Desktop or Docker Engine
- Kubernetes cluster
- `kubectl`
- Traefik ingress controller
- OpenSSL
- Local hostname mapping for `wisecow.local`

### Run locally with Docker

```bash
docker build -t wisecow-app:local .
docker run --rm --name wisecow-app -p 4499:4499 wisecow-app:local
curl http://localhost:4499
```

### Run locally with Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl rollout status deployment/wisecow-deployment --timeout=180s
kubectl get pods,services,ingress
```

### Run the TLS setup

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout wisecow.local.key \
  -out wisecow.local.crt \
  -subj "/CN=wisecow.local" \
  -addext "subjectAltName=DNS:wisecow.local"

kubectl create secret tls wisecow-tls \
  --cert=wisecow.local.crt \
  --key=wisecow.local.key

kubectl apply -f k8s/ingress.yaml
```

## Screenshots and Execution Evidence

Execution screenshots should use the following relative paths. They are listed as TODO items because the exact filenames are not currently present in the repository.

<!-- TODO: Add screenshots/01-github-actions-ci.png -->
<!-- TODO: Add screenshots/02-github-actions-cd.png -->
<!-- TODO: Add screenshots/03-kubernetes-pods.png -->
<!-- TODO: Add screenshots/04-kubernetes-services.png -->
<!-- TODO: Add screenshots/05-traefik-ingress.png -->
<!-- TODO: Add screenshots/06-https-success.png -->

## Troubleshooting

### Pod is not starting

```bash
kubectl get pods
kubectl describe pod -l app=wisecow
kubectl logs deployment/wisecow-deployment
```

Check for image pull failures and container startup errors.

### Service has no reachable endpoint

```bash
kubectl get endpoints wisecow-service
kubectl describe service wisecow-service
```

Confirm that the Service selector `app: wisecow` matches the Deployment pod labels.

### Ingress is not routing traffic

```bash
kubectl get ingress
kubectl describe ingress wisecow-ingress
kubectl get pods -n kube-system
```

Verify that Traefik is installed and that `wisecow.local` maps to the Traefik address. The repository does not include the Traefik installation.

### TLS Secret is missing or invalid

```bash
kubectl get secret wisecow-tls
kubectl describe secret wisecow-tls
```

Recreate the Secret with a certificate and key pair if needed. Do not place generated key files in Git.

### Rollout does not complete

```bash
kubectl rollout status deployment/wisecow-deployment --timeout=180s
kubectl rollout history deployment/wisecow-deployment
kubectl get pods
```

Verify the configured image name, Docker Hub availability, and pod startup status.

### Docker container cannot be reached

```bash
docker ps
docker logs wisecow-app
```

Confirm that port `4499` is published and available on the host.

## Security Considerations

- Never commit Docker Hub tokens, GitHub Actions secrets, private keys, certificate key files, or runner registration tokens.
- Store Docker Hub credentials in GitHub Actions secrets with the names used by the CI workflow.
- Treat a self-signed certificate as local-only; it is not suitable as a trusted production certificate.
- Keep private key files outside the repository and restrict their filesystem permissions.
- For public repositories, use additional precautions before running workflows on self-hosted runners.
- Run the self-hosted runner only with trusted workflows and repository content.
- Restrict runner host access, keep the runner and operating system updated, and avoid storing unrelated credentials on the runner.
- Review GitHub Actions trigger conditions and permissions before changing workflow behavior.
- The workflows use `contents: read` permissions.
- Kubernetes CPU and memory requests and limits are defined for basic resource control.

## Key Technical Skills Demonstrated

- Docker image creation and container lifecycle management
- Docker Hub image publishing and commit-based tagging
- Kubernetes Deployments, NodePort Services, and Ingress resources
- Traefik ingress routing for a local Kubernetes environment
- Kubernetes TLS Secret configuration
- OpenSSL local certificate generation
- GitHub Actions CI workflow implementation
- Commit-SHA-based continuous deployment
- Windows self-hosted runner operations
- Kubernetes rollout and resource troubleshooting
- Bash scripting for Linux application execution
- Secure handling of registry secrets and local TLS material

## License

This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE).
