# 🐳 Docker Desktop: Installation & Operations (Windows)

This document covers Docker Desktop installation, verification, common operations, cleanup, Docker Compose usage, and troubleshooting on Windows.

---

## 1️⃣ Installation on Windows

To begin containerizing applications (such as a Flask e-commerce site), follow these steps:

### Download
- Download Docker Desktop from the official website:
  https://www.docker.com/products/docker-desktop/

### Install
- Run the installer and make sure the following options are selected:
  - ✔ Enable WSL 2 backend
  - ✔ Add Docker to PATH

### Restart
- Restart your Windows machine to apply system changes.

---

## 2️⃣ Verify Installation

Open **PowerShell** and run the following commands to ensure Docker is installed and the daemon is running.

### Check Docker version
docker --version

---

### 3️⃣ Common Docker Commands

### Test Docker
Verifies that Docker can pull and run images.
`docker run hello-world`

### List Active
Shows running containers.
`docker ps`

### List All
Shows all containers, including stopped ones
`docker ps -a`

### List Images
Lists locally available images
`docker images`

### Pull Image
Downloads the Nginx image from Docker Hub
`docker pull nginx`

### Deploy Web
Runs Nginx on port 8080
`docker run -d -p 8080:80 nginx`

---

### 4️⃣ Cleanup & Removal
To manage your local storage and remove old project containers, use the following commands:

* **Stop a container:** Use `docker stop <container_id>` to shut down a running instance.
* **Remove a container:** Use `docker rm <container_id>` to delete a stopped container from your system.
* **Remove an image:** Use `docker rmi <image_id>` to delete a downloaded image and free up space.

---

## 5️⃣ Docker Compose

Docker Compose is used for multi-container setups (for example, connecting a Flask API with a database).

### Example `docker-compose.yml`
version: "3.8"
services:
  web:
    image: nginx
    ports:
      - "8080:80"

* **Start services:** use `docker compose up -d`
* **Stop services:** use `docker compose down`

---

## 6️⃣ Troubleshooting

If Docker Desktop fails to start on your Windows machine, try the following steps:

### Check WSL 2
Ensure that the WSL 2 kernel update package is installed.
```bash
wsl --status



