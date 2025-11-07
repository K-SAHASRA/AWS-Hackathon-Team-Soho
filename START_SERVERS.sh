#!/bin/bash

# Start both frontend and backend servers

echo "Starting Posture Monitor System..."
echo ""

# Start backend
echo "Starting backend on port 8000..."
cd /Users/anhlam/aws-columbia-hackathon/backend
source venv/bin/activate
PYTHONPATH=/Users/anhlam/aws-columbia-hackathon/backend/src uvicorn posture_monitor.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo "Backend started (PID: $BACKEND_PID)"

# Wait for backend to be ready
echo "Waiting for backend to start..."
sleep 5

# Start frontend
echo "Starting frontend on port 3000..."
cd /Users/anhlam/aws-columbia-hackathon/frontend
npm run dev &
FRONTEND_PID=$!
echo "Frontend started (PID: $FRONTEND_PID)"

echo ""
echo "=========================================="
echo "✅ SYSTEM STARTED"
echo "=========================================="
echo ""
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID

