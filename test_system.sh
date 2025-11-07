#!/bin/bash

# Comprehensive system test for Posture Monitor

echo "=========================================="
echo "POSTURE MONITOR - SYSTEM TEST"
echo "=========================================="
echo ""

# Test 1: Backend Health Check
echo "Test 1: Backend Health Check..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/health/)
if [ "$response" = "200" ]; then
    echo "✅ Backend is running on port 8000"
else
    echo "❌ Backend health check failed (HTTP $response)"
    echo "   Make sure to start the backend with:"
    echo "   cd backend && source venv/bin/activate && PYTHONPATH=/Users/anhlam/aws-columbia-hackathon/backend/src uvicorn posture_monitor.main:app --host 0.0.0.0 --port 8000"
    exit 1
fi
echo ""

# Test 2: Frontend Check
echo "Test 2: Frontend Check..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$response" = "200" ]; then
    echo "✅ Frontend is running on port 3000"
else
    echo "❌ Frontend check failed (HTTP $response)"
    echo "   Make sure to start the frontend with:"
    echo "   cd frontend && npm run dev"
    exit 1
fi
echo ""

# Test 3: Agent List
echo "Test 3: Agent List..."
agents=$(curl -s http://localhost:8000/api/v1/agents | grep -o "PostureCoachAgent")
if [ ! -z "$agents" ]; then
    echo "✅ PostureCoachAgent is registered"
else
    echo "❌ Agent not found"
    exit 1
fi
echo ""

# Test 4: Create Session
echo "Test 4: Create Session..."
session_response=$(curl -s -X POST http://localhost:8000/api/v1/agents/sessions \
  -H "Content-Type: application/json" \
  -d '{"agent_name": "PostureCoachAgent"}')
session_id=$(echo $session_response | grep -o '"session_id":"[^"]*"' | cut -d'"' -f4)
if [ ! -z "$session_id" ]; then
    echo "✅ Session created: $session_id"
else
    echo "❌ Failed to create session"
    echo "   Response: $session_response"
    exit 1
fi
echo ""

# Test 5: Chat with Agent
echo "Test 5: Chat with Agent..."
chat_response=$(curl -s -X POST http://localhost:8000/api/v1/agents/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"Hello, can you introduce yourself?\", \"session_id\": \"$session_id\", \"agent_name\": \"PostureCoachAgent\"}")
agent_response=$(echo $chat_response | grep -o '"response"')
if [ ! -z "$agent_response" ]; then
    echo "✅ Agent responded successfully"
    echo "   Agent said: $(echo $chat_response | grep -o '"response":"[^"]*"' | cut -d'"' -f4 | head -c 100)..."
else
    echo "❌ Agent failed to respond"
    echo "   Response: $chat_response"
    exit 1
fi
echo ""

echo "=========================================="
echo "✅ ALL TESTS PASSED!"
echo "=========================================="
echo ""
echo "System is ready to use:"
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""

