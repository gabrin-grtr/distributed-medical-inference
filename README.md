# AI Cubes Distributed Inference System

A multi-tier distributed medical image inference platform designed to demonstrate concurrent programming, asynchronous message passing, dynamic load balancing, and consensus-based fault tolerance. This project is one of the projects developed for the Concurrent and Distributed Programming course in the Computer Science program at the Faculty of Science, Universidad Nacional de Ingeniería (Perú).

## Architecture Overview

The system decouples client requests from heavy convolutional neural network inference through a layered architecture:

1. **Client Layer:** Desktop workstations in Java and Python, an Android mobile client in Kotlin, and a web clinical portal. Clients support both HTTP and TCP socket gateways with configurable host and port targets.
2. **Gateway and Middleware:** A Python concurrency gateway routes incoming diagnostic requests through RabbitMQ message queues, enforcing authentication, rate limiting, and non-blocking RPC dispatch.
3. **Polyglot Inference Workers:** Four independent AI worker nodes implemented in C++, Go, Java, and Rust. Each node executes parallel inference across trained deep learning weights for multiple thoracic pathologies.
4. **Load Balancing and Consensus:** Dynamic request scheduling using Round-Robin, Least-Connections, and Weighted Least-Connections policies, paired with a quorum-based consensus mechanism that tolerates worker node failures without dropping diagnostic requests.
5. **Multi-Database Persistence:** Validation, diagnostic records, and telemetry metrics distributed across MariaDB, PostgreSQL, and SQLite.

## Prerequisites

* Docker and Docker Compose
* Python 3.10 or higher
* Java JDK 17 or higher
* Go 1.22 or higher
* Rust and Cargo
* GCC/G++ compiler

## Environment Configuration

Copy the environment template and adjust credentials or ports before starting the services:

```bash
cp .env.example .env
```

Default ports for local deployment:

* **Web Portal and HTTP Gateway:** `8080`
* **TCP Socket Gateway:** `9000`
* **RabbitMQ Broker:** `5672` and management UI on `15672`
* **PostgreSQL:** `5432`
* **MariaDB:** `3306`

## Running with Docker

Build and launch the containerized inference cluster:

```bash
docker build -t ai-cubes .
docker run -p 8080:8080 -p 9000:9000 --env-file .env ai-cubes
```

Once running, open `http://127.0.0.1:8080` in a browser to access the web portal.

## Running Locally

Start the backing infrastructure containers for RabbitMQ, PostgreSQL, and MariaDB:

```bash
cd pc3_distributed_system/infrastructure
docker compose up -d
```

Compile the polyglot workers and launch the local cluster:

```bash
cd ../scripts
./deploy_pc3_system.sh
```

## Client Applications

* **Web Portal:** Served directly by the HTTP gateway at `http://127.0.0.1:8080`.
* **Java Desktop Client:** Compile and run from `pc3_distributed_system/clients/client_desktop_java`:

```bash
javac -d . DesktopDiagnosticApp.java
java client.DesktopDiagnosticApp
```

* **Python Desktop Client:** Run from `pc3_distributed_system/clients/client_desktop_python`:

```bash
python3 desktop_clinical_workstation.py
```

* **Android Client:** Open `pc3_distributed_system/clients/client_android` in Android Studio, build the APK, and target `http://10.0.2.2:8080` when running on an emulator.

## Results Preview

### Web Workstation Inference and Quorum Failover

![Web Workstation Inference](assets/web_inference_result.png)

### Heterogeneous Cluster Inspector

![Cluster Architecture Inspector](assets/system_inspector.png)

