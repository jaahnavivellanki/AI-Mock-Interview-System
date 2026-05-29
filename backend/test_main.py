import pytest
import json
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from main import app, redis_client

client = TestClient(app)

# Mock Redis for testing
@pytest.fixture(autouse=True)
def mock_redis():
    with patch("main.redis_client") as mock:
        # Setup mock to behave like real Redis
        mock_store = {}
        
        def hset(key, mapping=None, **kwargs):
            if mapping:
                if key not in mock_store:
                    mock_store[key] = {}
                mock_store[key].update(mapping)
            else:
                if key not in mock_store:
                    mock_store[key] = {}
                mock_store[key].update(kwargs)
            return 1
        
        def hgetall(key):
            return mock_store.get(key, {})
        
        def exists(key):
            return key in mock_store
        
        def expire(key, timeout):
            return 1
        
        mock.hset = hset
        mock.hgetall = hgetall
        mock.exists = exists
        mock.expire = expire
        
        yield mock

# Tests for POST /interview/start
class TestStartInterview:
    def test_start_interview_valid_request(self, mock_redis):
        """Test starting interview with valid candidate name."""
        response = client.post(
            "/interview/start",
            json={"candidateName": "John Doe"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "sessionId" in data
        assert "question" in data
        assert data["question"] == "Tell me about a challenging project you've worked on."

    def test_start_interview_returns_uuid(self, mock_redis):
        """Test that sessionId is a valid UUID."""
        response = client.post(
            "/interview/start",
            json={"candidateName": "Jane Smith"}
        )
        assert response.status_code == 200
        data = response.json()
        session_id = data["sessionId"]
        # UUID should have 36 characters (including hyphens)
        assert len(session_id) == 36
        assert session_id.count("-") == 4

# Tests for POST /interview/answer
class TestSubmitAnswer:
    def test_submit_answer_invalid_session(self, mock_redis):
        """Test submitting answer with invalid session ID."""
        response = client.post(
            "/interview/answer",
            json={
                "sessionId": "invalid-session-id",
                "answer": "Test answer"
            }
        )
        assert response.status_code == 404
        assert "Session not found" in response.json()["detail"]

    def test_submit_answer_returns_next_question(self, mock_redis):
        """Test that first answer returns next question."""
        # Start interview
        start_response = client.post(
            "/interview/start",
            json={"candidateName": "John Doe"}
        )
        session_id = start_response.json()["sessionId"]
        
        # Submit first answer
        response = client.post(
            "/interview/answer",
            json={
                "sessionId": session_id,
                "answer": "I worked on a complex data pipeline"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "question" in data
        assert data["question"] == "How do you handle working in a team environment?"
        assert data.get("summaryReady") is False

    def test_submit_third_answer_ready_summary(self, mock_redis):
        """Test that third answer sets summaryReady to true."""
        # Start interview
        start_response = client.post(
            "/interview/start",
            json={"candidateName": "John Doe"}
        )
        session_id = start_response.json()["sessionId"]
        
        # Submit three answers
        for i in range(3):
            response = client.post(
                "/interview/answer",
                json={
                    "sessionId": session_id,
                    "answer": f"Answer {i+1}"
                }
            )
            assert response.status_code == 200
        
        data = response.json()
        assert data.get("summaryReady") is True

# Tests for GET /interview/summary
class TestGetSummary:
    @patch("main.openai_client")
    def test_get_summary_success(self, mock_openai, mock_redis):
        """Test getting summary with valid session."""
        # Mock OpenAI response
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Great candidate with strong technical skills."
        mock_openai.chat.completions.create.return_value = mock_response
        
        # Start interview and submit answers
        start_response = client.post(
            "/interview/start",
            json={"candidateName": "John Doe"}
        )
        session_id = start_response.json()["sessionId"]
        
        for i in range(3):
            client.post(
                "/interview/answer",
                json={
                    "sessionId": session_id,
                    "answer": f"Answer {i+1}"
                }
            )
        
        # Get summary
        response = client.get(f"/interview/summary?sessionId={session_id}")
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert len(data["summary"]) > 0

    def test_get_summary_invalid_session(self, mock_redis):
        """Test getting summary with invalid session."""
        response = client.get("/interview/summary?sessionId=invalid-session")
        assert response.status_code == 404

    def test_get_summary_incomplete_answers(self, mock_redis):
        """Test getting summary before all answers submitted."""
        # Start interview but don't submit all answers
        start_response = client.post(
            "/interview/start",
            json={"candidateName": "John Doe"}
        )
        session_id = start_response.json()["sessionId"]
        
        # Submit only one answer
        client.post(
            "/interview/answer",
            json={
                "sessionId": session_id,
                "answer": "Answer 1"
            }
        )
        
        # Try to get summary
        response = client.get(f"/interview/summary?sessionId={session_id}")
        assert response.status_code == 400

# Test health endpoint
class TestHealth:
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
