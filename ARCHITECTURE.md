# Architecture & Design

## System Architecture

The AI Interview Simulator follows a modern three-tier architecture:

```
┌─────────────────────────────────────────────────┐
│         Presentation Layer                      │
│    React Frontend (TypeScript)                  │
│  - Chat interface                               │
│  - Form validation                              │
│  - State management with hooks                  │
└────────────────────┬────────────────────────────┘
                     │ HTTP/REST
                     │
┌────────────────────┴────────────────────────────┐
│         Application Layer                       │
│    FastAPI Backend (Python)                     │
│  - Session management                           │
│  - Question sequencing                          │
│  - OpenAI integration                           │
│  - Error handling                               │
└────────┬──────────────────────────────┬─────────┘
         │                              │
         │                              │
    ┌────┴─────┐                  ┌─────┴───────┐
    │  Data    │                  │  External   │
    │  Layer   │                  │  Services   │
    │          │                  │             │
    │ Redis    │                  │ OpenAI API  │
    │ -Sessions│                  │ -Summary    │
    │ -Answers │                  │ -Generation │
    └──────────┘                  └─────────────┘
```

## Data Flow

### Interview Initialization
```
Client → /interview/start → FastAPI
  → Generate UUID for session
  → Store candidate name in Redis
  → Return sessionId + Question 1
  → Client displays in chat UI
```

### Answer Submission
```
Client → /interview/answer → FastAPI
  → Validate session exists
  → Parse existing answers from Redis
  → Append new answer
  → Update answer count in Redis
  → If < 3 answers: Return next question
  → If = 3 answers: Set summaryReady flag
  → Client displays response/button
```

### Summary Generation
```
Client → /interview/summary → FastAPI
  → Validate session exists
  → Check Redis cache for summary
  → If cached: Return immediately
  → If not cached:
    → Construct OpenAI prompt
    → Call OpenAI Chat API
    → Cache result in Redis
  → Return summary to client
```

## Backend Design

### Key Components

1. **FastAPI Application**
   - Framework for HTTP endpoints
   - Automatic OpenAPI documentation
   - CORS middleware for frontend communication
   - Exception handling with proper HTTP status codes

2. **Redis Client**
   - In-memory session storage
   - Automatic TTL (1 hour) for session expiry
   - Fast retrieval for concurrent users
   - JSON serialization for complex data

3. **OpenAI Client**
   - Chat completions API
   - Temperature: 0.7 (balanced randomness)
   - Max tokens: 200 (concise summaries)
   - Error handling for API failures

### Data Models

**Redis Session Structure:**
```json
{
  "session:UUID": {
    "candidate_name": "John Doe",
    "answers": "[\"Answer 1\", \"Answer 2\", \"Answer 3\"]",
    "current_question_index": "3",
    "completed": "True",
    "summary": "AI-generated summary..."
  }
}
```

## Frontend Design

### Component Structure

```
App.tsx (Main Container)
├── State Management
│   ├── sessionId
│   ├── messages
│   ├── loading
│   └── error
├── Conditional Rendering
│   ├── Initial Screen
│   │   ├── Name input
│   │   └── Start button
│   └── Interview Screen
│       ├── Messages display
│       ├── Answer input
│       └── Summary button
└── Effects
    ├── Auto-scroll to latest message
    └── Keyboard shortcuts
```

### State Management

Uses React hooks for simplicity:
- `useState` for component state
- `useRef` for DOM references
- `useEffect` for side effects

No external state management library needed for this prototype.

### Message Types

1. **System Messages**
   - Questions from the interview
   - Summary from AI
   - Status updates

2. **User Messages**
   - Candidate responses
   - Displayed in different styling

### Error Handling

Frontend catches and displays:
- Network errors
- Invalid session errors
- API timeouts
- Validation errors

## API Design

### RESTful Principles

- POST for state-changing operations
- GET for retrieval
- Query parameters for filtering
- Proper HTTP status codes

### Request/Response Format

All requests and responses use JSON with consistent structure:

```json
{
  "fieldName": "value",
  "nestedObject": {
    "property": "value"
  }
}
```

### Error Responses

```json
{
  "detail": "Error message describing what went wrong"
}
```

## Security Considerations

### Current Implementation

- CORS allows all origins (suitable for prototype)
- OpenAI API key stored in environment variables
- No authentication required (session IDs are UUIDs)
- Sessions expire after 1 hour

### Production Improvements

- Implement authentication/authorization
- Restrict CORS to trusted origins
- Add rate limiting
- Validate and sanitize all inputs
- Use HTTPS/TLS encryption
- Add request signing

## Performance Optimizations

### Current Optimizations

- Redis caching for summaries
- Session TTL to clean up old data
- Lazy loading of components
- Efficient message rendering

### Potential Future Improvements

- Database indexing for faster retrieval
- Message pagination for long interviews
- Response streaming for summary generation
- Frontend code splitting
- CDN for static assets

## Scaling Considerations

### Current Limitations

- Single Redis instance (no clustering)
- Single FastAPI server
- In-memory session storage

### Scaling Strategies

1. **Horizontal Scaling**
   - Load balancer (nginx)
   - Multiple FastAPI instances
   - Redis sentinel for high availability

2. **Vertical Scaling**
   - Larger container resources
   - Database optimization

3. **Architecture Changes**
   - Event-driven with message queues
   - Microservices for each concern
   - Separate API, worker, and data services

## Testing Strategy

### Unit Tests

- Endpoint response validation
- Error handling verification
- Session management correctness

### Integration Tests

- Full request/response cycle
- Redis integration
- OpenAI API mocking

### End-to-End Tests

- Complete interview flow
- UI interactions
- Network error scenarios

## Deployment

### Docker Deployment

Containerization ensures consistency:
- Same environment across development/production
- Easy scaling with Docker Swarm or Kubernetes
- Simplified dependency management

### Future Deployment Options

- Kubernetes for orchestration
- AWS ECS/Fargate for serverless containers
- CI/CD pipeline integration
- Blue/green deployment strategy
