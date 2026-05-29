from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import redis
import uuid
import os
import json
from openai import OpenAI

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis client
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
)

# If Redis is unavailable (local dev without Redis), fall back to an in-memory store.
use_redis = True
in_memory_sessions = {}
try:
    # quick ping to verify connectivity
    redis_client.ping()
except Exception:
    use_redis = False

def session_exists(key: str) -> bool:
    if use_redis:
        return redis_client.exists(key) == 1
    return key in in_memory_sessions

def session_hgetall(key: str) -> dict:
    if use_redis:
        return redis_client.hgetall(key)
    return in_memory_sessions.get(key, {}).copy()

def session_hset(key: str, mapping: dict):
    if use_redis:
        return redis_client.hset(key, mapping=mapping)
    # ensure we store simple dict of strings similar to Redis behaviour
    in_memory_sessions[key] = {k: (v if isinstance(v, str) else json.dumps(v)) for k, v in mapping.items()}
    return True

def session_expire(key: str, seconds: int):
    if use_redis:
        return redis_client.expire(key, seconds)
    # in-memory expiry not implemented for dev fallback
    return None

# OpenAI client
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Interview questions
QUESTIONS = [
    "Tell me about a challenging project you've worked on.",
    "How do you handle working in a team environment?",
    "What are your career goals for the next 3-5 years?",
]


def build_local_summary(answers, candidate_name: str) -> str:
    """Create a short fallback summary from stored answers."""
    a1 = answers[0] if len(answers) > 0 else ""
    a2 = answers[1] if len(answers) > 1 else ""
    a3 = answers[2] if len(answers) > 2 else ""
    parts = []
    if a1:
        parts.append(f"{candidate_name} described a challenging project: '{a1}'.")
    if a2:
        parts.append(f"They emphasized teamwork: '{a2}'.")
    if a3:
        parts.append(f"Career goals: {a3}.")
    summary = " ".join(parts).strip()
    if not summary:
        summary = f"{candidate_name} completed the interview."
    return summary

# Pydantic models
class StartInterviewRequest(BaseModel):
    candidateName: str

class SubmitAnswerRequest(BaseModel):
    sessionId: str
    answer: str

class StartInterviewResponse(BaseModel):
    sessionId: str
    question: str

class SubmitAnswerResponse(BaseModel):
    question: Optional[str] = None
    summaryReady: bool = False

class SummaryResponse(BaseModel):
    summary: str

# Endpoints
@app.post("/interview/start", response_model=StartInterviewResponse)
def start_interview(request: StartInterviewRequest):
    """
    Start a new interview session.
    Returns sessionId and first question.
    """
    try:
        session_id = str(uuid.uuid4())
        
        # Store session data in Redis (all values must be strings)
        session_data = {
            "candidate_name": request.candidateName,
            "answers": json.dumps([]),
            "current_question_index": "0",
            "completed": "False",
            "summary": "",
        }
        
        session_hset(f"session:{session_id}", mapping=session_data)
        session_expire(f"session:{session_id}", 3600)  # 1 hour expiry
        
        return StartInterviewResponse(
            sessionId=session_id,
            question=QUESTIONS[0],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@app.post("/interview/answer", response_model=SubmitAnswerResponse)
def submit_answer(request: SubmitAnswerRequest):
    """
    Submit an answer to the current question.
    Returns next question or summaryReady flag.
    """
    try:
        # Validate session exists
        session_key = f"session:{request.sessionId}"
        if not session_exists(session_key):
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get current session state
        session = session_hgetall(session_key)
        
        # Parse answers (stored as JSON string)
        answers = json.loads(session.get("answers", "[]"))
        
        # Add answer
        answers.append(request.answer)
        
        # Update session
        session["answers"] = json.dumps(answers)
        session["current_question_index"] = str(len(answers))
        
        session_hset(session_key, mapping=session)
        
        # Check if all answers collected
        if len(answers) >= 3:
            session["completed"] = "True"
            session_hset(session_key, mapping=session)
            return SubmitAnswerResponse(summaryReady=True)
        else:
            # Return next question
            next_idx = len(answers)
            return SubmitAnswerResponse(question=QUESTIONS[next_idx])
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@app.get("/interview/summary", response_model=SummaryResponse)
def get_summary(sessionId: str = Query(...)):
    """
    Get AI-generated summary of interview answers.
    """
    try:
        # Validate session exists
        session_key = f"session:{sessionId}"
        if not session_exists(session_key):
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get session data
        session = session_hgetall(session_key)
        
        # Parse answers
        answers = json.loads(session.get("answers", "[]"))
        candidate_name = session.get("candidate_name", "Candidate")
        
        # Validate we have answers
        if not answers or len(answers) < 3:
            raise HTTPException(status_code=400, detail="Not all answers submitted yet")
        
        # Check if summary is cached
        cached_summary = session.get("summary", "")
        if cached_summary:
            return SummaryResponse(summary=cached_summary)
        
        # Generate summary using OpenAI
        prompt = f"""Summarize the following interview responses from {candidate_name} in a brief, professional paragraph (3-4 sentences):

Question 1: {QUESTIONS[0]}
Answer: {answers[0]}

Question 2: {QUESTIONS[1]}
Answer: {answers[1]}

Question 3: {QUESTIONS[2]}
Answer: {answers[2]}

Provide a concise summary that captures the candidate's key strengths and fit."""
        
        # Attempt OpenAI; fall back to local summary on failure
        summary = ""
        try:
            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=200,
            )
            try:
                summary = response.choices[0].message.content.strip()
            except Exception:
                summary = ""
        except Exception as e:
            print(f"OpenAI call failed: {e}")
            summary = ""
        
        # Use local fallback if OpenAI failed
        if not summary:
            summary = build_local_summary(answers, candidate_name)
        
        # Cache summary
        session["summary"] = summary
        session_hset(session_key, mapping=session)
        
        return SummaryResponse(summary=summary)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


# Development helper endpoints (safe for local debugging)
@app.get("/debug/sessions")
def debug_list_sessions():
    """List session keys (local/dev only)."""
    if use_redis:
        keys = redis_client.keys("session:*")
        return {"keys": keys}
    return {"keys": list(in_memory_sessions.keys())}


@app.get("/debug/session/{session_id}")
def debug_get_session(session_id: str):
    """Return stored session data for a session id (local/dev only)."""
    key = f"session:{session_id}"
    if not session_exists(key):
        raise HTTPException(status_code=404, detail="Session not found")
    session = session_hgetall(key)
    return {"session": session}
