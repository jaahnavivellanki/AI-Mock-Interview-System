# AI-Mock-Interview-System

An AI-powered mock interview platform built using FastAPI, React, Redis, and OpenAI API to simulate technical interview conversations and generate intelligent response summaries.

---

## Features

* AI-driven mock interview interaction
* Real-time chat-based interview UI
* Sequential interview question flow
* OpenAI-generated candidate performance summaries
* Redis-based session management
* FastAPI REST API backend
* React + TypeScript frontend
* Docker containerization support
* Backend API testing with Pytest

---

## Tech Stack

### Frontend

* React
* TypeScript
* CSS

### Backend

* FastAPI
* Python
* Redis

### AI Integration

* OpenAI API

### DevOps & Tools

* Docker
* Docker Compose
* Pytest

---

## System Architecture

```text
React Frontend
       │
       ▼
FastAPI Backend
       │
 ┌─────┴─────┐
 ▼           ▼
Redis     OpenAI API
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/jaahnavivellanki/AI-Mock-Interview-System.git
cd AI-Mock-Interview-System
```

---

## Environment Setup

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key
```

---

## Run Using Docker

```bash
docker-compose up --build
```

### Services

| Service  | Port |
| -------- | ---- |
| Frontend | 3000 |
| Backend  | 8000 |
| Redis    | 6379 |

---

## Manual Backend Setup

```bash
cd backend

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

---

## Manual Frontend Setup

```bash
cd frontend

npm install
npm start
```

---

## API Endpoints

### Start Interview

`POST /interview/start`

### Submit Answer

`POST /interview/answer`

### Generate Summary

`GET /interview/summary`

---

## Testing

```bash
cd backend
pytest test_main.py -v
```

---

## Key Functionalities

* Candidate session tracking
* Dynamic interview progression
* AI-generated evaluation summaries
* Error handling and validation
* Cached session responses

---

## Future Improvements

* Voice-based interview interaction
* Resume analysis integration
* Interview scoring system
* Authentication and user profiles
* Database integration for persistence

---

## License

This project is developed for educational and learning purposes.
