#!/bin/bash

# ============================================
# Agentic HR AI Platform - Project Runner
# ============================================

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════╗"
echo "║   Agentic HR AI Platform - Starting Up  ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# Check .env file
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found. Copy .env.example to .env and fill in credentials.${NC}"
    exit 1
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

echo -e "${YELLOW}📦 Installing backend dependencies...${NC}"
cd backend
pip install -r requirements.txt --quiet
cd ..

echo -e "${YELLOW}📦 Installing frontend dependencies...${NC}"
cd frontend
npm install --silent
cd ..

echo -e "${GREEN}✅ Dependencies installed.${NC}"

echo -e "${YELLOW}🗄️  Starting database migrations...${NC}"
cd backend
python -c "from app.database.db import init_db; init_db()" 2>/dev/null || echo "DB init skipped (check DB connection)"
cd ..

echo -e "${YELLOW}🤖 Starting backend API server...${NC}"
cd backend
uvicorn app.main:app --host 0.0.0.0 --port ${APP_PORT:-8000} --reload &
BACKEND_PID=$!
cd ..

sleep 2

echo -e "${YELLOW}🌐 Starting frontend dev server...${NC}"
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo -e "${GREEN}"
echo "╔══════════════════════════════════════════╗"
echo "║        Platform Running Successfully!   ║"
echo "╠══════════════════════════════════════════╣"
echo "║  Frontend : http://localhost:3000        ║"
echo "║  Backend  : http://localhost:8000        ║"
echo "║  API Docs : http://localhost:8000/docs   ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# Trap to kill both processes on exit
trap "echo 'Shutting down...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT

wait
