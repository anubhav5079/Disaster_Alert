"""
SafeSchool AI - Main FastAPI Application
Disaster Preparedness Platform for Indian Schools
"""
import os
import json
import uuid
from hashlib import sha256
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from itsdangerous import URLSafeTimedSerializer
from dotenv import load_dotenv

from models import init_db, get_db, User, QuizAttempt, DrillAttempt, ChatMessage
from quiz_data import QUIZ_QUESTIONS, get_badge, BADGE_ICONS, DISASTER_COLORS
from drill_engine import DRILL_SCENARIOS, calculate_drill_result
from ai_engine import get_ai_response

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="SafeSchool AI", lifespan=lifespan)

# Templates
templates = Jinja2Templates(directory="templates")

# Session serializer
SECRET_KEY = os.getenv("SECRET_KEY", "safeschool-secret-2024")
serializer = URLSafeTimedSerializer(SECRET_KEY)

# Mount static files if directory exists
import pathlib
if pathlib.Path("static").exists():
    app.mount("/static", StaticFiles(directory="static"), name="static")


# ─── Session Helpers ──────────────────────────────────────────────────────────

def get_session_token(request: Request) -> Optional[str]:
    return request.cookies.get("session_token")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    token = get_session_token(request)
    if not token:
        return None
    try:
        data = serializer.loads(token, max_age=86400)  # 24h
        user = db.query(User).filter(User.id == data["user_id"]).first()
        return user
    except Exception:
        return None


def require_login(request: Request, db: Session = Depends(get_db)) -> User:
    user = get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=302, headers={"Location": "/login"})
    return user


# ─── Home / Landing ───────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": user
    })


# ─── Auth ─────────────────────────────────────────────────────────────────────

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@app.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    pw_hash = sha256(password.encode()).hexdigest()
    user = db.query(User).filter(
        User.username == username,
        User.password_hash == pw_hash
    ).first()

    if not user:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Invalid username or password"
        })

    token = serializer.dumps({"user_id": user.id})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("session_token", token, httponly=True, max_age=86400)
    return response


@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("session_token")
    return response


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "error": None})


@app.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    role: str = Form("student"),
    school: str = Form(""),
    state: str = Form("Maharashtra"),
    db: Session = Depends(get_db)
):
    if db.query(User).filter(User.username == username).first():
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Username already taken"
        })

    user = User(
        username=username,
        password_hash=sha256(password.encode()).hexdigest(),
        full_name=full_name,
        role=role,
        school=school,
        state=state,
        points=0,
        badge_level="Beginner"
    )
    db.add(user)
    db.commit()

    token = serializer.dumps({"user_id": user.id})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie("session_token", token, httponly=True, max_age=86400)
    return response


# ─── Dashboard ────────────────────────────────────────────────────────────────

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    # Get recent activity
    recent_quizzes = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user.id
    ).order_by(QuizAttempt.completed_at.desc()).limit(5).all()

    recent_drills = db.query(DrillAttempt).filter(
        DrillAttempt.user_id == user.id
    ).order_by(DrillAttempt.completed_at.desc()).limit(5).all()

    # Leaderboard (top 10)
    leaderboard = db.query(User).order_by(User.points.desc()).limit(10).all()

    # Admin stats
    admin_stats = None
    if user.role == "admin":
        total_users = db.query(User).count()
        total_quizzes = db.query(QuizAttempt).count()
        total_drills = db.query(DrillAttempt).count()
        avg_points = db.query(User).all()
        avg_pts = sum(u.points for u in avg_points) / len(avg_points) if avg_points else 0

        # Drill participation by type
        drill_stats = {}
        for dtype in ["earthquake", "flood", "fire"]:
            count = db.query(DrillAttempt).filter(DrillAttempt.drill_type == dtype).count()
            drill_stats[dtype] = count

        admin_stats = {
            "total_users": total_users,
            "total_quizzes": total_quizzes,
            "total_drills": total_drills,
            "avg_points": round(avg_pts),
            "drill_stats": drill_stats
        }

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
        "recent_quizzes": recent_quizzes,
        "recent_drills": recent_drills,
        "leaderboard": leaderboard,
        "badge_icons": BADGE_ICONS,
        "admin_stats": admin_stats
    })


# ─── Quiz ─────────────────────────────────────────────────────────────────────

@app.get("/quiz", response_class=HTMLResponse)
async def quiz_home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("quiz.html", {
        "request": request,
        "user": user,
        "categories": list(QUIZ_QUESTIONS.keys()),
        "disaster_colors": DISASTER_COLORS
    })


@app.get("/quiz/{disaster_type}", response_class=HTMLResponse)
async def quiz_start(request: Request, disaster_type: str, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    questions = QUIZ_QUESTIONS.get(disaster_type)
    if not questions:
        return RedirectResponse(url="/quiz", status_code=302)

    return templates.TemplateResponse("quiz_play.html", {
        "request": request,
        "user": user,
        "disaster_type": disaster_type,
        "questions": questions,
        "color": DISASTER_COLORS.get(disaster_type, "#333")
    })


@app.post("/quiz/{disaster_type}/submit")
async def quiz_submit(
    request: Request,
    disaster_type: str,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not user:
        return JSONResponse({"error": "Not logged in"}, status_code=401)

    body = await request.json()
    answers = body.get("answers", {})  # {"eq1": 1, "eq2": 0, ...}

    questions = QUIZ_QUESTIONS.get(disaster_type, [])
    score = 0
    results = []

    for q in questions:
        user_answer = answers.get(q["id"])
        is_correct = user_answer == q["correct"]
        if is_correct:
            score += 1
        results.append({
            "id": q["id"],
            "question": q["question"],
            "user_answer": user_answer,
            "correct_answer": q["correct"],
            "is_correct": is_correct,
            "explanation": q["explanation"],
            "options": q["options"]
        })

    points_earned = score * 20  # 20 points per correct answer

    # Save attempt
    attempt = QuizAttempt(
        user_id=user.id,
        disaster_type=disaster_type,
        score=score,
        total_questions=len(questions),
        points_earned=points_earned
    )
    db.add(attempt)

    # Update user points and badge
    user.points += points_earned
    user.badge_level = get_badge(user.points)
    db.commit()

    return JSONResponse({
        "score": score,
        "total": len(questions),
        "points_earned": points_earned,
        "total_points": user.points,
        "badge": user.badge_level,
        "badge_icon": BADGE_ICONS.get(user.badge_level, "🌱"),
        "results": results
    })


# ─── Drills ───────────────────────────────────────────────────────────────────

@app.get("/drills", response_class=HTMLResponse)
async def drills_home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("drill.html", {
        "request": request,
        "user": user,
        "scenarios": DRILL_SCENARIOS
    })


@app.get("/drills/{scenario_id}", response_class=HTMLResponse)
async def drill_play(request: Request, scenario_id: str, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    scenario = DRILL_SCENARIOS.get(scenario_id)
    if not scenario:
        return RedirectResponse(url="/drills", status_code=302)

    return templates.TemplateResponse("drill_play.html", {
        "request": request,
        "user": user,
        "scenario": scenario
    })


@app.post("/drills/{scenario_id}/submit")
async def drill_submit(
    request: Request,
    scenario_id: str,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not user:
        return JSONResponse({"error": "Not logged in"}, status_code=401)

    body = await request.json()
    choices = body.get("choices", {})  # {"step1": "b", "step2": "a", ...}

    result = calculate_drill_result(scenario_id, choices)
    scenario = DRILL_SCENARIOS.get(scenario_id, {})

    # Save attempt
    attempt = DrillAttempt(
        user_id=user.id,
        drill_type=scenario.get("disaster", "unknown"),
        scenario_id=scenario_id,
        choices_made=json.dumps(choices),
        outcome=result["outcome"],
        points_earned=result["points"]
    )
    db.add(attempt)

    # Update user points
    user.points += result["points"]
    user.badge_level = get_badge(user.points)
    db.commit()

    result["total_points"] = user.points
    result["badge"] = user.badge_level
    result["badge_icon"] = BADGE_ICONS.get(user.badge_level, "🌱")

    return JSONResponse(result)


# ─── AI Chatbot ───────────────────────────────────────────────────────────────

@app.get("/chatbot", response_class=HTMLResponse)
async def chatbot_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse("chatbot.html", {
        "request": request,
        "user": user
    })


@app.post("/chatbot/message")
async def chatbot_message(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    body = await request.json()
    user_message = body.get("message", "").strip()
    session_id = body.get("session_id", str(uuid.uuid4()))
    chat_history = body.get("history", [])

    if not user_message:
        return JSONResponse({"error": "Empty message"}, status_code=400)

    # Save user message
    db.add(ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        role="user",
        content=user_message
    ))

    # Get AI response
    ai_response = get_ai_response(user_message, chat_history)

    # Save AI response
    db.add(ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        role="assistant",
        content=ai_response
    ))
    db.commit()

    return JSONResponse({
        "response": ai_response,
        "session_id": session_id
    })


# ─── Region Alerts ────────────────────────────────────────────────────────────

@app.get("/alerts", response_class=HTMLResponse)
async def alerts_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse("alerts.html", {
        "request": request,
        "user": user,
        "region_data": REGION_DISASTER_DATA
    })


# ─── Emergency Directory ──────────────────────────────────────────────────────

@app.get("/emergency", response_class=HTMLResponse)
async def emergency_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse("emergency.html", {
        "request": request,
        "user": user,
        "contacts": EMERGENCY_CONTACTS
    })


# ─── Static Data ──────────────────────────────────────────────────────────────

REGION_DISASTER_DATA = {
    "Uttarakhand": {
        "risks": ["Earthquake (Zone V)", "Landslides", "Flash Floods", "Cloudbursts"],
        "color": "#e67e22",
        "tip": "Keep emergency kit ready. Know your evacuation route. Avoid river banks during monsoon.",
        "alert_level": "High"
    },
    "Gujarat": {
        "risks": ["Earthquake (Zone III-V)", "Cyclones", "Drought"],
        "color": "#e67e22",
        "tip": "Bhuj earthquake (2001) killed 20,000+. Earthquake-resistant construction is mandatory.",
        "alert_level": "High"
    },
    "Bihar": {
        "risks": ["Floods (Ganga/Kosi)", "Earthquakes", "Drought"],
        "color": "#2980b9",
        "tip": "Annual floods affect millions. Know your nearest flood shelter. Keep documents waterproof.",
        "alert_level": "Very High"
    },
    "Assam": {
        "risks": ["Floods (Brahmaputra)", "Earthquakes", "Landslides"],
        "color": "#2980b9",
        "tip": "Brahmaputra floods are annual. Move to higher ground early. Follow ASDMA alerts.",
        "alert_level": "Very High"
    },
    "Kerala": {
        "risks": ["Floods", "Landslides", "Cyclones"],
        "color": "#27ae60",
        "tip": "2018 floods were catastrophic. Monsoon preparedness is essential. Follow KSNDMC alerts.",
        "alert_level": "High"
    },
    "Odisha": {
        "risks": ["Cyclones (Bay of Bengal)", "Floods", "Drought"],
        "color": "#8e44ad",
        "tip": "Odisha has the best cyclone preparedness in India. Follow IMD cyclone warnings immediately.",
        "alert_level": "High"
    },
    "Andhra Pradesh": {
        "risks": ["Cyclones", "Floods", "Drought"],
        "color": "#8e44ad",
        "tip": "Coastal districts face cyclone risk. Know your nearest cyclone shelter.",
        "alert_level": "High"
    },
    "Maharashtra": {
        "risks": ["Floods (Mumbai)", "Earthquakes", "Drought"],
        "color": "#e74c3c",
        "tip": "Mumbai floods can be sudden. Avoid low-lying areas during heavy rain. Keep emergency kit.",
        "alert_level": "Medium"
    },
    "Himachal Pradesh": {
        "risks": ["Earthquakes (Zone V)", "Landslides", "Flash Floods", "Avalanches"],
        "color": "#e67e22",
        "tip": "Mountain terrain increases landslide risk. Avoid travel during heavy rain.",
        "alert_level": "High"
    },
    "Tamil Nadu": {
        "risks": ["Cyclones", "Floods", "Drought"],
        "color": "#8e44ad",
        "tip": "Northeast monsoon brings cyclone risk. Chennai floods (2015) showed urban flood dangers.",
        "alert_level": "Medium"
    }
}

EMERGENCY_CONTACTS = {
    "national": [
        {"name": "National Emergency Number", "number": "112", "icon": "🚨", "desc": "Police, Fire, Ambulance"},
        {"name": "NDMA Helpline", "number": "1078", "icon": "🏛️", "desc": "National Disaster Management Authority"},
        {"name": "Fire Emergency", "number": "101", "icon": "🔥", "desc": "Fire Brigade"},
        {"name": "Ambulance", "number": "102", "icon": "🚑", "desc": "Medical Emergency"},
        {"name": "Police", "number": "100", "icon": "👮", "desc": "Police Emergency"},
        {"name": "Disaster Management", "number": "108", "icon": "⛑️", "desc": "Emergency Response"},
        {"name": "Child Helpline", "number": "1098", "icon": "👶", "desc": "Childline India"},
        {"name": "Women Helpline", "number": "1091", "icon": "👩", "desc": "Women in Distress"},
    ],
    "organizations": [
        {"name": "NDMA", "full": "National Disaster Management Authority", "website": "ndma.gov.in", "icon": "🏛️"},
        {"name": "NDRF", "full": "National Disaster Response Force", "website": "ndrf.gov.in", "icon": "⛑️"},
        {"name": "IMD", "full": "India Meteorological Department", "website": "imd.gov.in", "icon": "🌦️"},
        {"name": "ISRO", "full": "Space Applications for Disaster Management", "website": "isro.gov.in", "icon": "🛰️"},
        {"name": "Red Cross", "full": "Indian Red Cross Society", "website": "indianredcross.org", "icon": "🔴"},
    ]
}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
