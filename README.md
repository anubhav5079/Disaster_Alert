# SafeSchool AI 🏫🛡️

> A digital disaster preparedness platform for Indian schools and colleges — powered by Gemini AI.

## Overview

SafeSchool AI integrates disaster management education into school life through:
- 🤖 **AI Chatbot** — Ask anything about disaster safety (powered by Gemini)
- 🎮 **Gamified Quizzes** — Earn points and badges for disaster knowledge
- 🚨 **Virtual Drills** — Simulate earthquake, flood, and fire scenarios
- 📊 **Admin Dashboard** — Track preparedness scores and drill participation
- 📍 **Region-Specific Alerts** — Localized disaster awareness for Indian states
- 📞 **Emergency Directory** — NDMA, fire, police, ambulance contacts

## Tech Stack

- **Backend**: Python + FastAPI
- **Frontend**: HTML/CSS/JS (Jinja2 templates)
- **AI**: Google Gemini (gemma-4-31b-it)
- **Database**: SQLite (via SQLAlchemy)
- **Auth**: Simple session-based login

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:8000

## Environment Variables

Copy `.env.example` to `.env` and fill in your Gemini API key.

```
LLM_PROVIDER=gemini
LLM_API_KEY=your_key_here
LLM_MODEL=gemma-4-31b-it
```

## Project Structure

```
safeschool/
├── app.py                  # FastAPI main app
├── models.py               # Database models
├── ai_engine.py            # Gemini AI integration
├── drill_engine.py         # Virtual drill scenarios
├── quiz_data.py            # Quiz questions bank
├── requirements.txt
├── .env.example
└── templates/
    ├── base.html
    ├── index.html
    ├── dashboard.html
    ├── quiz.html
    ├── drill.html
    ├── chatbot.html
    ├── alerts.html
    └── emergency.html
```
