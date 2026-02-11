#!/bin/bash

echo "F1 Chat Assistant - Setup Script"
echo "======================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker compose is available (new syntax)
if ! docker compose version &> /dev/null; then
    echo "Docker Compose is not available. Please install Docker Compose plugin."
    echo "   On Ubuntu: sudo apt install docker-compose-plugin"
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env and add your API keys!"
    echo "   - Get Groq key: https://console.groq.com/"
    echo "   - Get Gemini key: https://ai.google.dev/ (optional)"
    echo ""
    read -p "Press Enter after you've added your API keys to .env..."
fi

# Create volumes directories
echo "Creating volume directories..."
mkdir -p volumes/postgres_data
mkdir -p volumes/chroma_data

# Build and start services
echo "Building Docker containers..."
docker compose build

echo "Starting services..."
docker compose up -d

# Wait for services to be healthy
echo "Waiting for services to start..."
sleep 10

# Check if services are running
if docker compose ps | grep -q "Up"; then
    echo ""
    echo "Setup complete!"
    echo ""
    echo "Access the app at:"
    echo "   Frontend (Streamlit): http://localhost:8501"
    echo "   Backend API: http://localhost:8000"
    echo "   API Docs: http://localhost:8000/docs"
    echo ""
    echo "View logs with: docker compose logs -f"
    echo "Stop with: docker compose down"
else
    echo "Something went wrong. Check logs with: docker compose logs"
    exit 1
fi