# User Service with WebSocket-based RAG Pipeline (FastAPI)

A **production-oriented backend system** built using **FastAPI**, implementing **secure user management**, **real-time Retrieval-Augmented Generation (RAG)**, and **asynchronous background processing** using **RabbitMQ and Celery**.

This project showcases **real-world backend engineering concepts** such as distributed systems, async task queues, WebSockets, and scalable AI-driven pipelines.

---

## 🚀 Key Features

### 🔐 User & Security
- JWT-based authentication and authorization
- Secure password hashing
- Email verification via background tasks
- Token blacklisting for logout

### 🤖 RAG (Retrieval-Augmented Generation)
- Document ingestion and chunking
- Vector embedding generation
- Vector DB storage and similarity search
- **Query-time retrieval of relevant documents**
- Context-aware LLM response generation
- WebSocket-based real-time streaming responses

### ⚙️ Asynchronous & Distributed Processing
- RabbitMQ as message broker
- Celery workers for background jobs
- Non-blocking email verification
- Async document ingestion & embedding

### 🌐 System Design
- REST APIs for user and document operations
- WebSockets for low-latency RAG queries
- Containerized using Docker / Podman Compose
- Scalable and modular architecture

---

## 🧠 High-Level Architecture

```
Client
├── REST APIs (Auth, User, Upload)
├── WebSocket (RAG Query)
↓
FastAPI Application
├── Auth & User Services
├── WebSocket Connection Manager
├── RAG Orchestration Layer
│   ├── Query Embedding
│   ├── Vector Similarity Search (Retrieval)
│   ├── Context Assembly
│   └── LLM Response Generation
↓
Message Broker (RabbitMQ)
├── Email Verification Tasks
├── Document Ingestion Tasks
↓
Celery Workers
├── Embedding Generation
├── Vector DB Ingestion
├── Background Processing
↓
Databases
├── MongoDB (User & Metadata)
├── Vector DB (Embeddings)
```


---

## 🧠 Why This Architecture?

- **WebSockets** → Enables real-time RAG interaction with low latency
- **RAG Pipeline** → Improves LLM accuracy by grounding responses in retrieved documents
- **RabbitMQ + Celery** → Decouples long-running tasks from request lifecycle
- **FastAPI** → Async-first, high-performance API & WebSocket framework
- **Containerization** → Ensures reproducibility and easy deployment

---

## 🛠 Tech Stack

| Layer | Technology |
|------|-----------|
| Backend | FastAPI, Python |
| Auth | JWT, Email Tokens |
| Async Processing | Celery, RabbitMQ |
| Databases | MongoDB, Vector Database |
| AI | Embeddings + LLM |
| Communication | REST, WebSockets |
| Containerization | Docker / Podman |

---

## 📦 Prerequisites

- Python 3.9+
- Docker
- Docker Desktop (optional)

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/<your-username>/fastapi-user-service.git
cd fastapi-user-service/user_service
```
---
## ⚙️ Install Dependencies (Local)

```bash
pip install -r requirements.txt
```

---
## 🐳 Running with Podman Compose

```bash
docker compose --file docker-compose.yaml up --detach
```
---
### Verify Running Services

```bash
docker ps
```

---
### Access Application
```bash
http://localhost:800
```

---
## 📘 API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
---
## 🔐 Authentication APIs

### Signup
- **Endpoint**: `POST /auth/signup`
- **Description**: Creates a new user and triggers email verification asynchronously.

---

### Login
- **Endpoint**: `POST /auth/login`
- **Description**: Authenticates the user and returns a JWT token.

---

### Logout
- **Endpoint**: `POST /auth/logout`
- **Description**: Invalidates the current JWT token.

---

### Verify Email
- **Endpoint**: `POST /auth/verify/{token}`
- **Description**: Verifies user email via secure token.
---

## 👤 User APIs

### Get Current User
- **Endpoint**: `GET /user/me`

---

### Get User by Email
- **Endpoint**: `GET /user/{user_email}`

---

### Change Password
- **Endpoint**: `PUT /user/change_password`

---
## 🔄 Background Task APIs (Celery)

### Get Task Status
- **Endpoint**: `GET /celery/task/{task_id}`
- **Description**: Returns task execution state and result.
---

## 🤖 RAG APIs

### Upload Document
- **Endpoint**: `POST /rag/upload`
- **Description**:
  - Ingests documents into Vector DB
  - Runs asynchronously via Celery

---

### WebSocket Query
- **Endpoint**: `WS /rag/query`
- **Description**:
  - Real-time question answering
  - Uses retrieval + generation pipeline
---

## 🔑 Environment Variables

Create a `.env` file using `.env.example`:

```env
DATABASE_URL=
JWT_SECRET=
RABBITMQ_URL=
VECTOR_DB_URL=
OPENAI_API_KEY=
```
---
```
flowchart TD
    Client -->|REST| FastAPI
    Client -->|WebSocket| FastAPI

    FastAPI --> Auth[Auth & User Services]
    FastAPI --> WS[WebSocket Manager]
    FastAPI --> RAG[RAG Orchestration]

    RAG --> Embed[Query Embedding]
    RAG --> Retrieve[Vector Search]
    RAG --> Context[Context Assembly]
    RAG --> LLM[LLM Generation]

    FastAPI --> MQ[RabbitMQ]
    MQ --> Celery[Celery Workers]

    Celery --> VectorDB[PGVector]
    Celery --> MongoDB[MongoDB]
```