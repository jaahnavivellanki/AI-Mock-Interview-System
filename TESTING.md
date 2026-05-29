## Testing Guide

This document provides instructions for testing the AI Interview Simulator.

### Automated Backend Tests

The backend includes comprehensive unit tests for all three endpoints.

#### Run Tests with Docker Compose

```bash
# While services are running in another terminal
docker-compose run backend pytest test_main.py -v
```

#### Run Tests Manually

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest test_main.py -v
```

#### Test Coverage

**Tests included:**

1. **POST /interview/start** (2 tests)
   - ✅ Valid request returns sessionId and first question
   - ✅ SessionId is in valid UUID format

2. **POST /interview/answer** (3 tests)
   - ✅ Invalid session returns 404 error
   - ✅ First answer returns next question
   - ✅ Third answer returns summaryReady flag

3. **GET /interview/summary** (3 tests)
   - ✅ Valid session returns AI-generated summary
   - ✅ Invalid session returns 404 error
   - ✅ Incomplete answers return 400 error

4. **Health Check** (1 test)
   - ✅ Health endpoint returns OK status

### Manual End-to-End Testing

#### Test via cURL

```bash
# 1. Start an interview
curl -X POST http://localhost:8000/interview/start \
  -H "Content-Type: application/json" \
  -d '{"candidateName":"John Doe"}'

# Response: {"sessionId":"...", "question":"Tell me about a challenging project..."}

# 2. Submit first answer (replace SESSION_ID)
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{"sessionId":"SESSION_ID","answer":"I led a team to build a microservices architecture"}'

# Response: {"question":"How do you handle working in a team environment?"}

# 3. Submit second answer
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{"sessionId":"SESSION_ID","answer":"I value collaboration and clear communication"}'

# Response: {"question":"What are your career goals for the next 3-5 years?"}

# 4. Submit third answer
curl -X POST http://localhost:8000/interview/answer \
  -H "Content-Type: application/json" \
  -d '{"sessionId":"SESSION_ID","answer":"I want to lead a product team and grow as an architect"}'

# Response: {"summaryReady":true}

# 5. Get summary
curl -X GET "http://localhost:8000/interview/summary?sessionId=SESSION_ID"

# Response: {"summary":"...AI generated summary..."}
```

#### Test via Frontend UI

1. Open http://localhost:3000 in your browser
2. Enter your name and click "Start Interview"
3. Answer the three questions sequentially
4. Click "Get Summary" after the last answer
5. View the AI-generated summary

### Test Scenarios

#### Scenario 1: Happy Path
- Start interview → Submit 3 answers → Get summary → Verify summary quality

#### Scenario 2: Error Handling
- Try to get summary before all answers → Should return 400
- Use invalid session ID → Should return 404
- Try to answer with invalid session → Should return 404

#### Scenario 3: Session Persistence
- Start interview, submit answers, close browser
- Reopen and try to get summary with same session ID
- Should retrieve cached summary if within 1 hour

#### Scenario 4: Multiple Concurrent Interviews
- Start two separate interviews in two browser windows
- Verify each session maintains separate state
- Verify summaries are different

### Performance Testing

- Response times should be <500ms for most endpoints
- Summary generation may take 2-5 seconds depending on OpenAI API
- Redis should handle multiple concurrent sessions

### Debugging

#### View Backend Logs
```bash
docker-compose logs backend
```

#### View Frontend Logs
```bash
docker-compose logs frontend
```

#### View Redis Logs
```bash
docker-compose logs redis
```

#### Check Session Data in Redis
```bash
docker exec interview-redis redis-cli
> KEYS *
> HGETALL session:<SESSION_ID>
```

### Troubleshooting

**Tests fail with Redis connection error:**
- Ensure Redis is running: `docker-compose ps`
- Restart services: `docker-compose restart`

**OpenAI API errors in summary:**
- Verify API key in .env file
- Check OpenAI API usage and rate limits
- Try with a different prompt in main.py

**Frontend shows "Failed to connect":**
- Ensure backend is running on port 8000
- Check CORS settings in main.py
- Verify network connectivity

**Session expires too quickly:**
- Redis session TTL is set to 3600 seconds (1 hour)
- Update in main.py if needed: `redis_client.expire(..., 3600)`
