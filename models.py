"""
Database models for SafeSchool AI
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///safeschool.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    full_name = Column(String(100))
    role = Column(String(20), default="student")  # student, teacher, admin
    school = Column(String(100))
    state = Column(String(50), default="Maharashtra")
    points = Column(Integer, default=0)
    badge_level = Column(String(20), default="Beginner")  # Beginner, Aware, Prepared, Guardian
    created_at = Column(DateTime, default=datetime.utcnow)

    quiz_attempts = relationship("QuizAttempt", back_populates="user")
    drill_attempts = relationship("DrillAttempt", back_populates="user")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    disaster_type = Column(String(50))  # earthquake, flood, fire, cyclone
    score = Column(Integer)
    total_questions = Column(Integer)
    points_earned = Column(Integer)
    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="quiz_attempts")


class DrillAttempt(Base):
    __tablename__ = "drill_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    drill_type = Column(String(50))  # earthquake, flood, fire
    scenario_id = Column(String(50))
    choices_made = Column(Text)  # JSON string of choices
    outcome = Column(String(20))  # survived, injured, failed
    points_earned = Column(Integer)
    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="drill_attempts")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    session_id = Column(String(100))
    role = Column(String(10))  # user, assistant
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class SafetyCheckIn(Base):
    """Real-time 'I Am Safe' check-ins during emergencies"""
    __tablename__ = "safety_checkins"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    emergency_id = Column(Integer, ForeignKey("emergency_events.id"))
    status = Column(String(20), default="safe")  # safe, need_help, injured
    location = Column(String(200), nullable=True)  # GPS coordinates or description
    message = Column(Text, nullable=True)
    checked_in_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    emergency = relationship("EmergencyEvent", back_populates="checkins")


class EmergencyEvent(Base):
    """Active emergency events for real-time tracking"""
    __tablename__ = "emergency_events"

    id = Column(Integer, primary_key=True, index=True)
    school = Column(String(100))
    event_type = Column(String(50))  # earthquake, fire, flood, drill
    severity = Column(String(20))  # low, medium, high, critical
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"))

    checkins = relationship("SafetyCheckIn", back_populates="emergency")


class HazardReport(Base):
    """User-reported safety hazards with geo-tagged photos"""
    __tablename__ = "hazard_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    school = Column(String(100))
    hazard_type = Column(String(50))  # broken_light, blocked_exit, damaged_equipment, etc.
    description = Column(Text)
    location = Column(String(200))  # GPS or description
    photo_path = Column(String(300), nullable=True)
    status = Column(String(20), default="reported")  # reported, acknowledged, resolved
    priority = Column(String(20), default="medium")  # low, medium, high, critical
    reported_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    user = relationship("User")


class NewsDigest(Base):
    """Cached news digests for Gemini Newspaper feature"""
    __tablename__ = "news_digests"

    id = Column(Integer, primary_key=True, index=True)
    digest_date = Column(DateTime, default=datetime.utcnow)
    state = Column(String(50), nullable=True)  # null for national
    content = Column(Text)  # JSON string of news items
    ai_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    # Seed a demo admin and student
    db = SessionLocal()
    try:
        from hashlib import sha256
        if not db.query(User).filter(User.username == "admin").first():
            admin = User(
                username="admin",
                password_hash=sha256("admin123".encode()).hexdigest(),
                full_name="School Admin",
                role="admin",
                school="Demo High School",
                state="Maharashtra",
                points=500,
                badge_level="Guardian"
            )
            db.add(admin)

        if not db.query(User).filter(User.username == "student1").first():
            student = User(
                username="student1",
                password_hash=sha256("student123".encode()).hexdigest(),
                full_name="Arjun Sharma",
                role="student",
                school="Demo High School",
                state="Maharashtra",
                points=120,
                badge_level="Aware"
            )
            db.add(student)

        if not db.query(User).filter(User.username == "teacher1").first():
            teacher = User(
                username="teacher1",
                password_hash=sha256("teacher123".encode()).hexdigest(),
                full_name="Priya Nair",
                role="teacher",
                school="Demo High School",
                state="Kerala",
                points=300,
                badge_level="Prepared"
            )
            db.add(teacher)

        db.commit()
    finally:
        db.close()
