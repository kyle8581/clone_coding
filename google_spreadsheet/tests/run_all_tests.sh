#!/bin/bash

# Comprehensive Test Runner for Spreadsheet Application

echo "================================================================================"
echo "COMPREHENSIVE SPREADSHEET APPLICATION TESTS"
echo "================================================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is running
echo "1. Checking Docker..."
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}✗ Docker is not running${NC}"
    echo "  Please start Docker Desktop and try again"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Check if services are running
echo "2. Checking services..."
cd /Users/hyungjoo/Documents/clone_coding/google_spreadsheet

if ! docker-compose ps | grep -q "Up"; then
    echo -e "${YELLOW}⚠ Services not running, starting them...${NC}"
    docker-compose up -d
    echo "  Waiting 15 seconds for services to start..."
    sleep 15
else
    echo -e "${GREEN}✓ Services are already running${NC}"
fi
echo ""

# Check backend health
echo "3. Checking backend health..."
for i in {1..10}; do
    if curl -s http://localhost:8000/health | grep -q "healthy"; then
        echo -e "${GREEN}✓ Backend is healthy${NC}"
        break
    fi
    if [ $i -eq 10 ]; then
        echo -e "${RED}✗ Backend health check failed${NC}"
        echo "  Check logs: docker-compose logs backend"
        exit 1
    fi
    echo "  Attempt $i/10..."
    sleep 2
done
echo ""

# Install Python dependencies
echo "4. Installing Python test dependencies..."
pip install requests > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Run Backend API Tests
echo "5. Running Backend API Tests..."
echo "================================================================================"
python tests/test_backend.py
BACKEND_TEST_RESULT=$?
echo ""

# Run Python SDK Tests
echo "6. Running Python SDK Tests..."
echo "================================================================================"
python tests/test_python_sdk.py
SDK_TEST_RESULT=$?
echo ""

# Summary
echo "================================================================================"
echo "TEST SUMMARY"
echo "================================================================================"

if [ $BACKEND_TEST_RESULT -eq 0 ]; then
    echo -e "${GREEN}✓ Backend API Tests: PASSED${NC}"
else
    echo -e "${RED}✗ Backend API Tests: FAILED${NC}"
fi

if [ $SDK_TEST_RESULT -eq 0 ]; then
    echo -e "${GREEN}✓ Python SDK Tests: PASSED${NC}"
else
    echo -e "${RED}✗ Python SDK Tests: FAILED${NC}"
fi

echo ""

if [ $BACKEND_TEST_RESULT -eq 0 ] && [ $SDK_TEST_RESULT -eq 0 ]; then
    echo -e "${GREEN}================================================================================"
    echo "ALL TESTS PASSED! ✅"
    echo "================================================================================${NC}"
    echo ""
    echo "Your application is working perfectly!"
    echo ""
    echo "Access points:"
    echo "  - Frontend:  http://localhost"
    echo "  - Backend:   http://localhost:8000"
    echo "  - API Docs:  http://localhost:8000/docs"
    exit 0
else
    echo -e "${RED}================================================================================"
    echo "SOME TESTS FAILED ❌"
    echo "================================================================================${NC}"
    echo ""
    echo "Check the output above for details."
    echo "View logs with: docker-compose logs"
    exit 1
fi

