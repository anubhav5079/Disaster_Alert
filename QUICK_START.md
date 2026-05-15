# 🚀 SafeSchool AI - Quick Start Guide

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:

```env
# Required: Gemini AI API Key for chatbot and web search
LLM_API_KEY=your_gemini_api_key_here

# Optional: Model selection (default: gemini-2.0-flash)
LLM_MODEL=gemini-2.0-flash

# Optional: Security key (default provided)
SECRET_KEY=safeschool-secret-2024

# Optional: Database URL (default: SQLite)
DATABASE_URL=sqlite:///safeschool.db
```

**Get your Gemini API Key:**
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy and paste into `.env` file

### 3. Run the Application
```bash
python app.py
```

The application will start at: **http://localhost:8000**

---

## 🎭 Demo Accounts

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Access**: Full system access, emergency management

### Teacher Account
- **Username**: `teacher1`
- **Password**: `teacher123`
- **Access**: Emergency management, roster viewing

### Student Account
- **Username**: `student1`
- **Password**: `student123`
- **Access**: Quizzes, drills, check-ins, hazard reports

---

## 🌟 Feature Tour

### 1. **Dashboard** (`/dashboard`)
- View your points and badge level
- See recent quiz and drill attempts
- Check leaderboard rankings
- Quick access to all features

### 2. **Quiz System** (`/quiz`)
- Test your disaster preparedness knowledge
- Categories: Earthquake, Flood, Fire, Cyclone, General
- Earn 20 points per correct answer
- Get detailed explanations

### 3. **Virtual Drills** (`/drills`)
- Interactive scenario-based training
- Make decisions in realistic emergencies
- Get feedback on your choices
- Earn up to 120 points per drill

### 4. **AI Chatbot** (`/chatbot`) ⭐ NEW
- Ask questions about disaster safety
- **Web search capability** for current information
- NDMA-aligned guidance
- 24/7 available

**Try asking:**
- "What are the latest weather warnings in India?"
- "How do I prepare for an earthquake?"
- "What should be in my emergency kit?"

### 5. **Gemini Newspaper** (`/news`) ⭐ NEW
- Daily digest of disaster and climate news
- Real-time updates from trusted sources
- India-specific coverage
- Refreshed every hour

### 6. **Regional Alerts** (`/alerts`) ⭐ ENHANCED
- **Live data** from IMD and news sources
- State-specific disaster risks
- Recent incidents (last 7 days)
- AI-generated risk summaries

### 7. **Safety Check-In** (`/safety-checkin`) ⭐ NEW
- "I Am Safe" button during emergencies
- Report your status (Safe/Injured/Need Help)
- Add location and message
- **Teachers/Admins**: View live roster with color-coded status

### 8. **Hazard Reporting** (`/hazard-report`) ⭐ NEW
- Report safety hazards at your school
- Types: Broken lights, blocked exits, fire hazards, etc.
- Priority levels: Low, Medium, High, Critical
- Track status: Reported → Acknowledged → Resolved

### 9. **Emergency Contacts** (`/emergency`) ⭐ ENHANCED
- National emergency numbers
- **State-specific SDMA contacts**
- Organization phone numbers and websites
- Always accessible (no login required)

### 10. **Emergency Management** (`/admin/emergency`) ⭐ NEW
**Admin/Teacher Only**
- Create emergency events
- Activate safety check-in system
- View live roster
- End emergencies

---

## 📱 Typical User Flows

### For Students

#### Learning Flow
1. Login → Dashboard
2. Take a Quiz → Earn points
3. Practice a Drill → Earn more points
4. Level up your badge (Beginner → Aware → Prepared → Guardian)

#### Emergency Flow
1. Emergency occurs
2. Go to Safety Check-In
3. Select status (I'm Safe / Injured / Need Help)
4. Add location and message
5. Submit check-in

#### Reporting Flow
1. Notice a safety hazard
2. Go to Hazard Report
3. Select hazard type
4. Describe and locate
5. Set priority
6. Submit report

### For Teachers/Admins

#### Create Emergency Drill
1. Login → Dashboard
2. Click "Manage Emergencies"
3. Select event type (e.g., "Emergency Drill")
4. Set severity and description
5. Create event
6. Students can now check in
7. View live roster
8. End emergency when complete

#### Monitor Safety
1. Check Hazard Reports regularly
2. Review Safety Check-In roster during emergencies
3. Monitor student engagement on Dashboard

---

## 🔧 Troubleshooting

### Issue: AI Chatbot not working
**Solution**: 
- Check if `LLM_API_KEY` is set in `.env`
- Verify API key is valid at https://aistudio.google.com
- Check console for error messages

### Issue: No real-time data showing
**Solution**:
- Ensure internet connection is active
- Check console for API errors
- Data is cached (30min-1hr), wait for refresh

### Issue: Database errors
**Solution**:
```bash
# Delete database and restart
rm safeschool.db
python app.py
```

### Issue: Import errors
**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

---

## 🎯 Testing Checklist

### Basic Features
- [ ] Login with demo accounts
- [ ] Take a quiz and earn points
- [ ] Complete a virtual drill
- [ ] Chat with AI assistant
- [ ] View dashboard stats

### Real-Time Features
- [ ] Check regional alerts (should show live data)
- [ ] Read Gemini Newspaper (should show today's news)
- [ ] Ask AI about current events (should search web)
- [ ] View emergency contacts (should include state-specific)

### Phase 2 Features
- [ ] Create emergency event (admin/teacher)
- [ ] Submit safety check-in (student)
- [ ] View live roster (teacher)
- [ ] Report a hazard
- [ ] View hazard reports

---

## 📊 Understanding the System

### Badge Levels
- **🌱 Beginner**: 0-99 points
- **🔵 Aware**: 100-299 points
- **🟡 Prepared**: 300-599 points
- **🛡️ Guardian**: 600+ points

### Points System
- Quiz: 20 points per correct answer (5 questions = 100 max)
- Drill: Up to 120 points based on performance
- Check-in: Participation tracked (no points)
- Hazard Report: Contribution tracked (no points)

### Data Refresh Rates
- Regional Alerts: 30 minutes
- Climate News: 1 hour
- Emergency Contacts: 24 hours
- AI Responses: Real-time (no cache)

---

## 🌐 API Endpoints

### Public (No Auth)
- `GET /` - Home page
- `GET /alerts` - Regional alerts
- `GET /emergency` - Emergency contacts
- `POST /login` - User login
- `POST /register` - User registration

### Authenticated
- `GET /dashboard` - User dashboard
- `GET /quiz` - Quiz home
- `POST /quiz/{type}/submit` - Submit quiz
- `GET /drills` - Drills home
- `POST /drills/{id}/submit` - Submit drill
- `POST /chatbot/message` - Chat with AI
- `GET /news` - News digest
- `GET /safety-checkin` - Check-in page
- `POST /safety-checkin/submit` - Submit check-in
- `GET /hazard-report` - Hazard reporting
- `POST /hazard-report/submit` - Submit report

### Admin/Teacher Only
- `GET /admin/emergency` - Emergency management
- `POST /admin/emergency/create` - Create emergency
- `POST /admin/emergency/{id}/end` - End emergency
- `GET /admin/emergency/list` - List emergencies
- `GET /safety-checkin/roster/{id}` - View roster

---

## 🔐 Security Notes

- Passwords are hashed with SHA-256
- Session tokens expire after 24 hours
- Role-based access control enforced
- SQL injection protection via SQLAlchemy
- XSS protection via Jinja2 auto-escaping

---

## 📞 Support

### Common Questions

**Q: Can I use this without internet?**
A: Basic features work offline, but real-time data (news, alerts, AI web search) requires internet.

**Q: Is the data real or simulated?**
A: All data is real and fetched from live sources (IMD, Google News, Gemini AI).

**Q: Can I add more users?**
A: Yes! Use the registration page or create them via the database.

**Q: How do I reset my password?**
A: Currently, passwords must be reset via database. Password reset feature coming soon.

**Q: Can I customize the school name?**
A: Yes, edit the user's `school` field in the database or during registration.

---

## 🎓 Educational Use

This platform is designed for:
- **Schools**: Disaster preparedness training
- **Students**: Interactive learning about safety
- **Teachers**: Emergency management practice
- **Administrators**: Safety protocol implementation

---

## 🚀 Next Steps

1. **Explore all features** using demo accounts
2. **Create your own account** with your school details
3. **Invite classmates** to join and compete on leaderboard
4. **Practice regularly** to improve your preparedness
5. **Report real hazards** to make your school safer

---

## 📚 Additional Resources

- **NDMA Website**: https://ndma.gov.in
- **IMD Weather**: https://mausam.imd.gov.in
- **Emergency Numbers**: 112 (National), 1078 (NDMA)
- **Gemini AI**: https://aistudio.google.com

---

**Stay Safe, Stay Prepared! 🛡️**

For technical issues, check `IMPLEMENTATION_NOTES.md` or console logs.
