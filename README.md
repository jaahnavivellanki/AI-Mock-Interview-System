<<<<<<< HEAD
# AI Interview Simulator

A full-stack AI-powered text interview simulator built with FastAPI, React, Redis, and OpenAI.

## Overview

This prototype allows candidates to:
1. Enter their name and start an interview
2. Answer three predefined questions sequentially
3. Receive an AI-generated summary of their responses

The system uses:
- **Backend**: FastAPI with Redis for session management
- **Frontend**: React with TypeScript for a modern chat UI
- **AI**: OpenAI Chat API for intelligent summarization
- **Containerization**: Docker and Docker Compose for easy setup

## Features

✅ Chat-based interview interface
✅ Three sequential interview questions
✅ Real-time message display
✅ AI-powered response summarization
✅ Session management with Redis
✅ Error handling and validation
✅ Fully containerized with Docker Compose
✅ Unit tests for backend endpoints

## Prerequisites

- Docker and Docker Compose (recommended)
- Or: Python 3.11+, Node.js 18+, Redis
- OpenAI API key

## Quick Start with Docker Compose

### 1. Clone or navigate to the project directory

```bash
cd Interview\ task
```

### 2. Create a `.env` file in the root directory

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Build and start all services

```bash
docker-compose up --build
```

This will:
- Start Redis on port 6379
- Start FastAPI backend on port 8000
- Start React frontend on port 3000

### 4. Access the application

Open your browser and navigate to: **http://localhost:3000**

## Manual Setup (Without Docker)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
set OPENAI_API_KEY=your_openai_api_key_here
set REDIS_HOST=localhost
set REDIS_PORT=6379

# Start Redis (ensure Redis is running on localhost:6379)
```

#### Run Backend

```bash
# In the backend directory
uvicorn main:app --reload --port 8000
```

Backend will be available at: **http://localhost:8000**

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

#### Run Frontend

```bash
# In the frontend directory
npm start
```

Frontend will open at: **http://localhost:3000**

## Running Both Services

### Option 1: Docker Compose (Recommended)
```bash
docker-compose up --build
```

### Option 2: Manual - Run in Separate Terminals

**Terminal 1 (Backend)**:
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
set OPENAI_API_KEY=your_openai_api_key_here
uvicorn main:app --reload --port 8000
```

**Terminal 2 (Frontend)**:
```bash
cd frontend
npm install
npm start
```

**Terminal 3 (Redis)** - If running locally:
```bash
redis-server
```

After starting both services, open http://localhost:3000 in your browser.

## Running Backend Tests

### With Docker

```bash
docker-compose run backend pytest test_main.py -v
```

### Manual

```bash
cd backend
pytest test_main.py -v
```

### Test Coverage

The test suite includes:

**POST /interview/start**
- Valid request returns sessionId and first question
- SessionId is a valid UUID format

**POST /interview/answer**
- Invalid session returns 404 error
- First answer returns next question
- Third answer returns summaryReady flag

**GET /interview/summary**
- Valid session returns AI-generated summary
- Invalid session returns 404 error
- Incomplete answers return 400 error

## API Endpoints

### POST /interview/start

Start a new interview session.

**Request:**
```json
{
  "candidateName": "John Doe"
}
```

**Response:**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "question": "Tell me about a challenging project you've worked on."
}
```

### POST /interview/answer

Submit an answer to the current question.

**Request:**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "answer": "I worked on a complex data pipeline..."
}
```

**Response (2 answers or fewer):**
```json
{
  "question": "How do you handle working in a team environment?"
}
```

**Response (3 answers):**
```json
{
  "summaryReady": true
}
```

### GET /interview/summary

Get the AI-generated summary of interview responses.

**Query Parameters:**
- `sessionId` (required): The session ID from /interview/start

**Response:**
```json
{
  "summary": "John demonstrates strong technical expertise and problem-solving abilities. He shows collaborative tendencies and clear career ambitions..."
}
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for summarization | (required) |
| `REDIS_HOST` | Redis server host | `redis` (Docker) / `localhost` |
| `REDIS_PORT` | Redis server port | `6379` |
| `REACT_APP_API_URL` | Backend API URL | `http://localhost:8000` |

## Project Structure

```
Interview task/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── test_main.py         # Unit tests
│   ├── requirements.txt      # Python dependencies
│   └── Dockerfile           # Backend container
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main React component
│   │   ├── App.css          # Styling
│   │   ├── index.tsx        # Entry point
│   │   └── index.css        # Global styles
│   ├── public/
│   │   └── index.html       # HTML template
│   ├── package.json         # Node dependencies
│   ├── tsconfig.json        # TypeScript configuration
│   └── Dockerfile           # Frontend container
├── docker-compose.yml       # Multi-container orchestration
└── README.md               # This file
```

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   User Browser                      │
│              React Frontend (Port 3000)             │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP/Fetch
                       │
┌──────────────────────┴──────────────────────────────┐
│            FastAPI Backend (Port 8000)              │
│         - Session Management                        │
│         - Question Sequencing                       │
│         - OpenAI Integration                        │
└──────────────┬──────────────────────┬───────────────┘
               │                      │
         ┌─────┴──────┐          ┌────┴──────┐
         │   Redis    │          │  OpenAI   │
         │ Port 6379  │          │  API      │
         └────────────┘          └───────────┘
```

## Error Handling

The system handles various error scenarios:

- **Invalid Session**: Returns 404 with appropriate message
- **Incomplete Data**: Returns 400 when attempting to get summary before all answers
- **Redis Failures**: Returns 500 with error details
- **OpenAI Timeouts**: Returns 500 with timeout message
- **Invalid Input**: Frontend validates before submission

## AI Prompt Design

The OpenAI prompt is designed to:
- Generate professional and concise summaries
- Highlight key strengths from responses
- Provide actionable insights for interviewers
- Maintain objectivity and fairness

## Performance Considerations

- Sessions expire after 1 hour in Redis
- Summaries are cached to avoid duplicate OpenAI calls
- Frontend uses React hooks for efficient re-renders
- Messages are displayed with smooth animations

## Troubleshooting

### Redis Connection Failed
- Ensure Redis is running: `docker ps | grep redis`
- Check Redis host and port in environment variables

### OpenAI API Errors
- Verify API key is valid
- Check OpenAI API usage and limits
- Ensure network connectivity

### Frontend Can't Connect to Backend
- Check that backend is running on port 8000
- Verify CORS is enabled (it is by default)
- Check browser console for specific errors

### Docker Build Fails
- Ensure Docker is running
- Try `docker-compose build --no-cache`
- Check disk space and network connectivity

## Notes

- The session state persists in Redis during the interview
- Answers are stored as JSON in Redis
- Summaries are cached to prevent duplicate API calls
- All timestamps are stored in local browser time

## License

This project is provided as-is for educational purposes.

## Support

For issues or questions, check:
1. Browser console for client-side errors
2. Docker logs: `docker-compose logs backend`
3. Backend terminal for application errors
=======
# AI-Mock-Interview-System
Scalable AI-driven interview simulation platform with FastAPI backend, React TypeScript frontend, Redis session storage, OpenAI-powered summarization, Docker containerization, and REST API architecture.
>>>>>>> 2e6ea6f2953e46b8929b8212a88afed16b84c46e
