#!/bin/bash

# Script to run all ChatRank services with Modern Frontend
# Usage: ./run-modern.sh

echo "🚀 Starting ChatRank services with Modern Frontend..."
echo ""

# Check if Python service is running
if ! lsof -Pi :8001 -sTCP:LISTEN -t >/dev/null ; then
    echo "📦 Starting Python service on port 8001..."
    cd python-service
    uvicorn app:app --reload --port 8001 &
    PYTHON_PID=$!
    cd ..
    sleep 3
else
    echo "✅ Python service already running on port 8001"
    PYTHON_PID=""
fi

# Check if Node backend is running
if ! lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null ; then
    echo "📦 Starting Node backend on port 3000..."
    cd node-backend
    npm run dev &
    NODE_PID=$!
    cd ..
    sleep 3
else
    echo "✅ Node backend already running on port 3000"
    NODE_PID=""
fi

# Check if Modern Frontend (Vite) is running
if ! lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null ; then
    echo "📦 Starting Modern Frontend (Vite) on port 5173..."
    cd modern-frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    sleep 3
else
    echo "✅ Modern Frontend already running on port 5173"
    FRONTEND_PID=""
fi

echo ""
echo "✅ All services started!"
echo ""
echo "📍 Services:"
echo "   - Python Service: http://localhost:8001"
echo "   - Node Backend: http://localhost:3000"
echo "   - Modern Frontend: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "echo ''; echo '🛑 Stopping services...'; kill $PYTHON_PID $NODE_PID $FRONTEND_PID 2>/dev/null; exit" INT
wait


