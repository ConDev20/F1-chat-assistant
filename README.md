# 🏎️ F1 Chat Assistant

An AI-powered Formula 1 racing assistant built with FastAPI, Streamlit, and modern LLMs.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose (v2+)
  - Check: `docker compose version`
  - On Ubuntu: `sudo apt install docker-compose-plugin`
- API Keys (at least one):
  - [Groq](https://console.groq.com/) (recommended - free & fast)
  - [Gemini](https://ai.google.dev/) (optional fallback)

### Installation

1. **Clone the repository**
```bash
   git clone <your-repo-url>
   cd f1-chat-assistant
```

2. **Setup environment**
```bash
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
```
   
   This will:
   - Create `.env` file (you'll need to add API keys)
   - Build Docker containers
   - Start all services

3. **Add API keys to `.env`**
```bash
   nano .env
   # Add your GROQ_API_KEY and/or GEMINI_API_KEY
```

4. **Restart services**
```bash
   docker compose restart
```

5. **Open your browser**
   - Frontend: http://localhost:8501
   - API Docs: http://localhost:8000/docs

## 📦 Project Status

- ✅ **Phase 1**: Basic chat with LLM integration (CURRENT)
- 🚧 **Phase 2**: RAG pipeline + historical data
- 🚧 **Phase 3**: Pre-race analysis, trivia, stats

## 🛠️ Development

### Run locally (without Docker)
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend (in another terminal)
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

### Useful commands
```bash
# View logs
docker compose logs -f

# Restart a service
docker compose restart backend

# Rebuild after code changes
docker compose up -d --build

# Stop everything
docker compose down

# Reset everything (including data)
docker compose down -v
```

## 📝 Features

### Current (Phase 1)
- ✅ Chat with AI about F1
- ✅ Multi-turn conversations
- ✅ Groq/Gemini integration with fallback
- ✅ Clean Streamlit UI
- ✅ 2026 regulation knowledge

### Coming Soon (Phase 2-3)
- RAG with F1 2026 regulations & historical data
- Pre-race analysis
- Driver/team comparisons
- Trivia game mode
- Historical statistics (1950-2025)

## 🏎️ 2026 F1 Season

This assistant is aware of the major 2026 technical regulation changes:
- New hybrid power units (50/50 ICE/electric split)
- Active aerodynamics (movable front/rear wings)
- Reduced car weight and dimensions
- Sustainable fuel requirements

## 🤝 Contributing

This is a learning project. Feel free to experiment!

## 📄 License

MIT