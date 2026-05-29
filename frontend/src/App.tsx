import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './App.css';

interface Message {
  id: string;
  type: 'system' | 'user';
  content: string;
  timestamp: Date;
}

interface InterviewState {
  sessionId: string | null;
  candidateName: string;
  started: boolean;
  completed: boolean;
  currentQuestion: string;
  messages: Message[];
  answerCount: number;
  loading: boolean;
  error: string | null;
}

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const App: React.FC = () => {
  const [state, setState] = useState<InterviewState>({
    sessionId: null,
    candidateName: '',
    started: false,
    completed: false,
    currentQuestion: '',
    messages: [],
    answerCount: 0,
    loading: false,
    error: null,
  });

  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [state.messages]);

  const handleStartInterview = async () => {
    if (!state.candidateName.trim()) {
      setState((prev) => ({ ...prev, error: 'Please enter your name' }));
      return;
    }

    setState((prev) => ({ ...prev, loading: true, error: null }));

    try {
      const response = await axios.post(`${API_BASE_URL}/interview/start`, {
        candidateName: state.candidateName,
      });

      const { sessionId, question } = response.data;

      setState((prev) => ({
        ...prev,
        sessionId,
        started: true,
        currentQuestion: question,
        messages: [
          {
            id: '1',
            type: 'system',
            content: question,
            timestamp: new Date(),
          },
        ],
        loading: false,
      }));
    } catch (err) {
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || 'Failed to start interview'
        : 'An error occurred';
      setState((prev) => ({ ...prev, error: errorMessage, loading: false }));
    }
  };

  const handleSubmitAnswer = async () => {
    if (!inputValue.trim()) {
      return;
    }

    if (!state.sessionId) {
      setState((prev) => ({ ...prev, error: 'Session not found' }));
      return;
    }

    const newMessages = [
      ...state.messages,
      {
        id: String(state.messages.length + 1),
        type: 'user' as const,
        content: inputValue,
        timestamp: new Date(),
      },
    ];

    setState((prev) => ({
      ...prev,
      messages: newMessages,
      loading: true,
      error: null,
    }));
    setInputValue('');

    try {
      const response = await axios.post(`${API_BASE_URL}/interview/answer`, {
        sessionId: state.sessionId,
        answer: inputValue,
      });

      if (response.data.summaryReady) {
        setState((prev) => ({
          ...prev,
          completed: true,
          answerCount: prev.answerCount + 1,
          loading: false,
        }));
      } else {
        setState((prev) => ({
          ...prev,
          currentQuestion: response.data.question,
          messages: [
            ...newMessages,
            {
              id: String(newMessages.length + 1),
              type: 'system',
              content: response.data.question,
              timestamp: new Date(),
            },
          ],
          answerCount: prev.answerCount + 1,
          loading: false,
        }));
      }
    } catch (err) {
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || 'Failed to submit answer'
        : 'An error occurred';
      setState((prev) => ({
        ...prev,
        error: errorMessage,
        loading: false,
        messages: newMessages,
      }));
    }
  };

  const handleGetSummary = async () => {
    if (!state.sessionId) {
      setState((prev) => ({ ...prev, error: 'Session not found' }));
      return;
    }

    setState((prev) => ({ ...prev, loading: true, error: null }));

    try {
      const response = await axios.get(`${API_BASE_URL}/interview/summary`, {
        params: { sessionId: state.sessionId },
      });

      const summaryMessage: Message = {
        id: String(state.messages.length + 1),
        type: 'system',
        content: `Summary: ${response.data.summary}`,
        timestamp: new Date(),
      };

      setState((prev) => ({
        ...prev,
        messages: [...prev.messages, summaryMessage],
        loading: false,
      }));
    } catch (err) {
      const errorMessage = axios.isAxiosError(err)
        ? err.response?.data?.detail || 'Failed to get summary'
        : 'An error occurred';
      setState((prev) => ({ ...prev, error: errorMessage, loading: false }));
    }
  };

  const handleReset = () => {
    setState({
      sessionId: null,
      candidateName: '',
      started: false,
      completed: false,
      currentQuestion: '',
      messages: [],
      answerCount: 0,
      loading: false,
      error: null,
    });
    setInputValue('');
  };

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>AI Interview Simulator</h1>
          <p>Answer three questions and get an AI-generated summary</p>
        </header>

        {!state.started ? (
          <div className="initial-screen">
            <div className="input-group">
              <label htmlFor="candidateName">Candidate Name</label>
              <input
                id="candidateName"
                type="text"
                placeholder="Enter your name"
                value={state.candidateName}
                onChange={(e) =>
                  setState((prev) => ({ ...prev, candidateName: e.target.value }))
                }
                disabled={state.loading}
              />
            </div>
            {state.error && <div className="error-message">{state.error}</div>}
            <button
              onClick={handleStartInterview}
              disabled={state.loading}
              className="button button-primary"
            >
              {state.loading ? 'Starting...' : 'Start Interview'}
            </button>
          </div>
        ) : (
          <div className="interview-screen">
            <div className="messages-container">
              {state.messages.map((message) => (
                <div
                  key={message.id}
                  className={`message message-${message.type}`}
                >
                  <div className="message-content">
                    {message.content}
                  </div>
                  <div className="message-time">
                    {message.timestamp.toLocaleTimeString()}
                  </div>
                </div>
              ))}
              {state.error && (
                <div className="error-message">{state.error}</div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="input-section">
              {!state.completed ? (
                <div className="input-group">
                  <input
                    type="text"
                    placeholder="Type your answer..."
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyPress={(e) => {
                      if (e.key === 'Enter' && !state.loading) {
                        handleSubmitAnswer();
                      }
                    }}
                    disabled={state.loading}
                  />
                  <button
                    onClick={handleSubmitAnswer}
                    disabled={state.loading || !inputValue.trim()}
                    className="button button-primary"
                  >
                    {state.loading ? 'Sending...' : 'Send'}
                  </button>
                </div>
              ) : (
                <div className="completion-section">
                  <p>You have answered all three questions!</p>
                  <button
                    onClick={handleGetSummary}
                    disabled={state.loading}
                    className="button button-success"
                  >
                    {state.loading ? 'Loading Summary...' : 'Get Summary'}
                  </button>
                </div>
              )}
            </div>

            {state.started && (
              <button
                onClick={handleReset}
                className="button button-secondary"
              >
                New Interview
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default App;
