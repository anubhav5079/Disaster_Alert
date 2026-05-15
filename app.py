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

from models import init_db, get_db, User, QuizAttempt, DrillAttempt, ChatMessage, SafetyCheckIn, EmergencyEvent, HazardReport, NewsDigest
from quiz_data import QUIZ_QUESTIONS, get_badge, BADGE_ICONS, DISASTER_COLORS
from drill_engine import DRILL_SCENARIOS, calculate_drill_result
from ai_engine import get_ai_response
from realtime_data import (
    fetch_disaster_alerts_realtime,
    fetch_regional_climate_news,
    fetch_emergency_contacts_realtime
)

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


# ─── Region Alerts (Now with Real-Time Data) ──────────────────────────────────

@app.get("/alerts", response_class=HTMLResponse)
async def alerts_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    
    # Fetch real-time alerts for all states
    states = [
        "Uttarakhand", "Gujarat", "Bihar", "Assam", "Kerala",
        "Odisha", "Andhra Pradesh", "Maharashtra", "Himachal Pradesh", "Tamil Nadu"
    ]
    
    region_data = {}
    for state in states:
        try:
            alerts = await fetch_disaster_alerts_realtime(state)
            
            # Build region data with real-time info
            region_data[state] = {
                "risks": _get_state_risks(state),
                "color": _get_state_color(state),
                "alert_level": _determine_alert_level(alerts),
                "tip": alerts.get("ai_summary", _get_default_tip(state)),
                "recent_news": alerts.get("recent_incidents", [])[:3],
                "weather_warnings": alerts.get("weather_warnings", [])[:2]
            }
        except Exception as e:
            print(f"Error fetching alerts for {state}: {e}")
            # Fallback to static data
            region_data[state] = _get_fallback_region_data(state)
    
    return templates.TemplateResponse("alerts.html", {
        "request": request,
        "user": user,
        "region_data": region_data
    })


def _get_state_risks(state: str) -> list:
    """Get primary disaster risks for a state"""
    risk_map = {
        "Uttarakhand": ["Earthquake (Zone V)", "Landslides", "Flash Floods", "Cloudbursts"],
        "Gujarat": ["Earthquake (Zone III-V)", "Cyclones", "Drought"],
        "Bihar": ["Floods (Ganga/Kosi)", "Earthquakes", "Drought"],
        "Assam": ["Floods (Brahmaputra)", "Earthquakes", "Landslides"],
        "Kerala": ["Floods", "Landslides", "Cyclones"],
        "Odisha": ["Cyclones (Bay of Bengal)", "Floods", "Drought"],
        "Andhra Pradesh": ["Cyclones", "Floods", "Drought"],
        "Maharashtra": ["Floods (Mumbai)", "Earthquakes", "Drought"],
        "Himachal Pradesh": ["Earthquakes (Zone V)", "Landslides", "Flash Floods", "Avalanches"],
        "Tamil Nadu": ["Cyclones", "Floods", "Drought"]
    }
    return risk_map.get(state, ["General Disaster Risk"])


def _get_state_color(state: str) -> str:
    """Get color code for state based on primary risk"""
    color_map = {
        "Uttarakhand": "#e67e22", "Gujarat": "#e67e22", "Bihar": "#2980b9",
        "Assam": "#2980b9", "Kerala": "#27ae60", "Odisha": "#8e44ad",
        "Andhra Pradesh": "#8e44ad", "Maharashtra": "#e74c3c",
        "Himachal Pradesh": "#e67e22", "Tamil Nadu": "#8e44ad"
    }
    return color_map.get(state, "#333")


def _determine_alert_level(alerts: dict) -> str:
    """Determine alert level based on real-time data"""
    if not alerts or "error" in alerts:
        return "Medium"
    
    # Check for active warnings
    warnings = alerts.get("weather_warnings", [])
    incidents = alerts.get("recent_incidents", [])
    
    if len(warnings) >= 2 or len(incidents) >= 3:
        return "Very High"
    elif len(warnings) >= 1 or len(incidents) >= 2:
        return "High"
    elif len(incidents) >= 1:
        return "Medium"
    else:
        return "Low"


def _get_default_tip(state: str) -> str:
    """Get default safety tip for a state"""
    tips = {
        "Uttarakhand": "Keep emergency kit ready. Know your evacuation route. Avoid river banks during monsoon.",
        "Gujarat": "Bhuj earthquake (2001) killed 20,000+. Earthquake-resistant construction is mandatory.",
        "Bihar": "Annual floods affect millions. Know your nearest flood shelter. Keep documents waterproof.",
        "Assam": "Brahmaputra floods are annual. Move to higher ground early. Follow ASDMA alerts.",
        "Kerala": "2018 floods were catastrophic. Monsoon preparedness is essential. Follow KSNDMC alerts.",
        "Odisha": "Odisha has the best cyclone preparedness in India. Follow IMD cyclone warnings immediately.",
        "Andhra Pradesh": "Coastal districts face cyclone risk. Know your nearest cyclone shelter.",
        "Maharashtra": "Mumbai floods can be sudden. Avoid low-lying areas during heavy rain. Keep emergency kit.",
        "Himachal Pradesh": "Mountain terrain increases landslide risk. Avoid travel during heavy rain.",
        "Tamil Nadu": "Northeast monsoon brings cyclone risk. Chennai floods (2015) showed urban flood dangers."
    }
    return tips.get(state, "Stay prepared and follow local disaster management authority guidelines.")


def _get_fallback_region_data(state: str) -> dict:
    """Fallback to static data if real-time fetch fails"""
    return {
        "risks": _get_state_risks(state),
        "color": _get_state_color(state),
        "alert_level": "Medium",
        "tip": _get_default_tip(state),
        "recent_news": [],
        "weather_warnings": []
    }


# ─── Emergency Directory (Now with Real-Time Data) ────────────────────────────

@app.get("/emergency", response_class=HTMLResponse)
async def emergency_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    
    # Fetch real-time emergency contacts
    state = user.state if user else None
    contacts = await fetch_emergency_contacts_realtime(state)
    
    return templates.TemplateResponse("emergency.html", {
        "request": request,
        "user": user,
        "contacts": contacts
    })


# ─── Gemini Newspaper (Daily Climate News Digest) ─────────────────────────────

@app.get("/news", response_class=HTMLResponse)
async def news_digest_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    
    # Fetch today's climate news
    news_items = await fetch_regional_climate_news()
    
    return templates.TemplateResponse("news_digest.html", {
        "request": request,
        "user": user,
        "news_items": news_items,
        "digest_date": datetime.now().strftime("%B %d, %Y")
    })


# ─── Safety Check-In System (Phase 2 Feature) ─────────────────────────────────

@app.get("/safety-checkin", response_class=HTMLResponse)
async def safety_checkin_page(request: Request, db: Session = Depends(get_db)):
    user = require_login(request, db)
    
    # Get active emergencies for user's school
    active_emergencies = db.query(EmergencyEvent).filter(
        EmergencyEvent.school == user.school,
        EmergencyEvent.is_active == True
    ).all()
    
    return templates.TemplateResponse("safety_checkin.html", {
        "request": request,
        "user": user,
        "active_emergencies": active_emergencies
    })


@app.post("/safety-checkin/submit")
async def submit_safety_checkin(
    request: Request,
    db: Session = Depends(get_db)
):
    user = require_login(request, db)
    body = await request.json()
    
    emergency_id = body.get("emergency_id")
    status = body.get("status", "safe")
    location = body.get("location", "")
    message = body.get("message", "")
    
    # Create check-in
    checkin = SafetyCheckIn(
        user_id=user.id,
        emergency_id=emergency_id,
        status=status,
        location=location,
        message=message
    )
    db.add(checkin)
    db.commit()
    
    return JSONResponse({
        "success": True,
        "message": "Check-in recorded successfully",
        "checkin_id": checkin.id
    })


@app.get("/safety-checkin/roster/{emergency_id}")
async def get_safety_roster(
    request: Request,
    emergency_id: int,
    db: Session = Depends(get_db)
):
    user = require_login(request, db)
    
    # Get emergency event
    emergency = db.query(EmergencyEvent).filter(EmergencyEvent.id == emergency_id).first()
    if not emergency:
        raise HTTPException(status_code=404, detail="Emergency not found")
    
    # Get all users from the school
    school_users = db.query(User).filter(User.school == emergency.school).all()
    
    # Get check-ins for this emergency
    checkins = db.query(SafetyCheckIn).filter(
        SafetyCheckIn.emergency_id == emergency_id
    ).all()
    
    checkin_map = {c.user_id: c for c in checkins}
    
    # Build roster
    roster = []
    for school_user in school_users:
        checkin = checkin_map.get(school_user.id)
        roster.append({
            "user_id": school_user.id,
            "name": school_user.full_name,
            "role": school_user.role,
            "status": checkin.status if checkin else "not_checked_in",
            "checked_in_at": checkin.checked_in_at.isoformat() if checkin else None,
            "location": checkin.location if checkin else None
        })
    
    return JSONResponse({
        "emergency": {
            "id": emergency.id,
            "type": emergency.event_type,
            "severity": emergency.severity,
            "started_at": emergency.started_at.isoformat()
        },
        "roster": roster,
        "stats": {
            "total": len(roster),
            "checked_in": len([r for r in roster if r["status"] != "not_checked_in"]),
            "safe": len([r for r in roster if r["status"] == "safe"]),
            "need_help": len([r for r in roster if r["status"] == "need_help"])
        }
    })


# ─── Hazard Reporting (Phase 2 Feature) ───────────────────────────────────────

@app.get("/hazard-report", response_class=HTMLResponse)
async def hazard_report_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    
    # Get recent hazard reports for user's school
    reports = []
    if user:
        reports = db.query(HazardReport).filter(
            HazardReport.school == user.school
        ).order_by(HazardReport.reported_at.desc()).limit(20).all()
    
    return templates.TemplateResponse("hazard_report.html", {
        "request": request,
        "user": user,
        "reports": reports
    })


@app.post("/hazard-report/submit")
async def submit_hazard_report(
    request: Request,
    db: Session = Depends(get_db)
):
    user = require_login(request, db)
    body = await request.json()
    
    hazard_type = body.get("hazard_type")
    description = body.get("description")
    location = body.get("location", "")
    priority = body.get("priority", "medium")
    
    # Create hazard report
    report = HazardReport(
        user_id=user.id,
        school=user.school,
        hazard_type=hazard_type,
        description=description,
        location=location,
        priority=priority
    )
    db.add(report)
    db.commit()
    
    return JSONResponse({
        "success": True,
        "message": "Hazard report submitted successfully",
        "report_id": report.id
    })


# ─── Admin: Emergency Management ──────────────────────────────────────────────

@app.get("/admin/emergency", response_class=HTMLResponse)
async def admin_emergency_page(request: Request, db: Session = Depends(get_db)):
    user = require_login(request, db)
    if user.role not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return templates.TemplateResponse("admin_emergency.html", {
        "request": request,
        "user": user
    })


@app.post("/admin/emergency/create")
async def create_emergency(request: Request, db: Session = Depends(get_db)):
    user = require_login(request, db)
    if user.role not in ["admin", "teacher"]:
        return JSONResponse({"success": False, "message": "Access denied"}, status_code=403)
    
    body = await request.json()
    event_type = body.get("event_type")
    severity = body.get("severity")
    description = body.get("description")
    
    # Create emergency event
    emergency = EmergencyEvent(
        school=user.school,
        event_type=event_type,
        severity=severity,
        description=description,
        is_active=True,
        created_by=user.id
    )
    db.add(emergency)
    db.commit()
    
    return JSONResponse({
        "success": True,
        "message": "Emergency event created",
        "emergency_id": emergency.id
    })


@app.post("/admin/emergency/{emergency_id}/end")
async def end_emergency(
    request: Request,
    emergency_id: int,
    db: Session = Depends(get_db)
):
    user = require_login(request, db)
    if user.role not in ["admin", "teacher"]:
        return JSONResponse({"success": False, "message": "Access denied"}, status_code=403)
    
    emergency = db.query(EmergencyEvent).filter(EmergencyEvent.id == emergency_id).first()
    if not emergency:
        return JSONResponse({"success": False, "message": "Emergency not found"}, status_code=404)
    
    if emergency.school != user.school:
        return JSONResponse({"success": False, "message": "Access denied"}, status_code=403)
    
    emergency.is_active = False
    emergency.ended_at = datetime.now()
    db.commit()
    
    return JSONResponse({
        "success": True,
        "message": "Emergency ended"
    })


@app.get("/admin/emergency/list")
async def list_emergencies(request: Request, db: Session = Depends(get_db)):
    user = require_login(request, db)
    if user.role not in ["admin", "teacher"]:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    
    # Get all emergencies for user's school
    emergencies = db.query(EmergencyEvent).filter(
        EmergencyEvent.school == user.school
    ).order_by(EmergencyEvent.started_at.desc()).all()
    
    # Get check-in counts
    result = []
    for emergency in emergencies:
        checkin_count = db.query(SafetyCheckIn).filter(
            SafetyCheckIn.emergency_id == emergency.id
        ).count()
        
        result.append({
            "id": emergency.id,
            "event_type": emergency.event_type,
            "severity": emergency.severity,
            "description": emergency.description,
            "is_active": emergency.is_active,
            "started_at": emergency.started_at.isoformat(),
            "ended_at": emergency.ended_at.isoformat() if emergency.ended_at else None,
            "checkin_count": checkin_count
        })
    
    return JSONResponse({"emergencies": result})


# ─── Static Data (Removed - Now Using Real-Time) ──────────────────────────────

# REGION_DISASTER_DATA and EMERGENCY_CONTACTS removed - now fetched in real-time


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
