#!/bin/bash

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== AI Voice-Bot Monitor - Setup Script ===${NC}\n"

# Check Node.js
echo -e "${YELLOW}Checking Node.js...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}Node.js not found. Please install from https://nodejs.org${NC}"
    exit 1
fi
NODE_VERSION=$(node -v)
echo -e "${GREEN}✓ Node.js ${NODE_VERSION}${NC}\n"

# Check Python
echo -e "${YELLOW}Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 not found. Please install from https://python.org${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}✓ ${PYTHON_VERSION}${NC}\n"

# Setup Backend
echo -e "${YELLOW}Setting up backend...${NC}"
cd public/fastapi_backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install requirements
echo "Installing Python packages..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1

# Setup .env
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env with your database credentials${NC}"
    
    # Open editor
    if [ -n "$EDITOR" ]; then
        $EDITOR .env
    elif command -v nano &> /dev/null; then
        nano .env
    elif command -v vi &> /dev/null; then
        vi .env
    fi
fi

echo -e "${GREEN}✓ Backend setup complete${NC}\n"

# Go back to root
cd ../..

# Setup Frontend
echo -e "${YELLOW}Setting up frontend...${NC}"
echo "Installing Node.js packages..."
npm install > /dev/null 2>&1

echo -e "${GREEN}✓ Frontend setup complete${NC}\n"

# Summary
echo -e "${GREEN}=== Setup Complete ===${NC}\n"
echo -e "To start the application:\n"
echo -e "${YELLOW}Terminal 1 - Backend:${NC}"
echo "cd public/fastapi_backend"
echo "source venv/bin/activate"
echo "uvicorn main:app --reload"
echo ""
echo -e "${YELLOW}Terminal 2 - Frontend:${NC}"
echo "npm run dev"
echo ""
echo -e "${YELLOW}Terminal 3 - Database (if using local PostgreSQL):${NC}"
echo "brew services start postgresql  # macOS"
echo "# or: sudo service postgresql start  # Linux"
echo ""
echo -e "${GREEN}Then open http://localhost:3000${NC}\n"

echo -e "${YELLOW}Before starting, make sure to:${NC}"
echo "1. Edit .env with your DATABASE_URL"
echo "2. Ensure PostgreSQL is running"
echo "3. Test connection: python public/fastapi_backend/test_db_connection.py\n"
