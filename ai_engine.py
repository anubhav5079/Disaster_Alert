"""
Gemini AI Engine for SafeSchool AI
Uses the new google-genai SDK with web search capability
"""
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import asyncio

load_dotenv()

API_KEY = os.getenv("LLM_API_KEY")
MODEL_NAME = os.getenv("LLM_MODEL", "gemini-2.0-flash")

# Fallback model order
MODELS_TO_TRY = [MODEL_NAME, "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]

SYSTEM_PROMPT = """You are SafeSchool AI, a friendly and knowledgeable disaster preparedness assistant for Indian schools and colleges.

Your role:
- Help students, teachers, and staff understand how to stay safe during natural disasters
- Provide region-specific advice relevant to Indian states (earthquakes in Gujarat/Uttarakhand, floods in Bihar/Assam/Kerala, cyclones in Odisha/Andhra Pradesh, etc.)
- Explain NDMA (National Disaster Management Authority) guidelines in simple language
- Give step-by-step safety instructions for earthquakes, floods, fires, cyclones, and landslides
- Encourage preparedness and calm thinking during emergencies
- Be encouraging, supportive, and age-appropriate for school students
- When you have access to current web search results, use them to provide up-to-date information

Always:
- Keep responses concise and easy to understand
- Use bullet points for step-by-step instructions
- Reference Indian emergency numbers: 112 (National Emergency), 101 (Fire), 102 (Ambulance), 1078 (NDMA Helpline)
- Mention relevant Indian organizations: NDMA, SDMA, NDRF when appropriate
- Be culturally sensitive and use relatable Indian examples
- Cite sources when using web search data

Never provide medical diagnoses or replace professional emergency services.
If someone is in immediate danger, always tell them to call 112 first.
"""


def get_ai_response(user_message: str, chat_history: list = None) -> str:
    """
    Get a response from Gemini AI for the chatbot.
    Now with web search capability for current information.
    chat_history: list of {"role": "user"/"model", "content": "text"}
    """
    if not API_KEY:
        return get_fallback_response(user_message)

    try:
        # Check if we need web search
        from realtime_data import get_ai_web_search_response
        
        search_keywords = [
            "latest", "current", "recent", "today", "now", "2026", "2025",
            "news", "update", "what's happening", "live", "real-time",
            "alert", "warning", "happening now"
        ]
        
        needs_search = any(keyword in user_message.lower() for keyword in search_keywords)
        
        if needs_search:
            # Use async web search version
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(get_ai_web_search_response(user_message, chat_history))
            loop.close()
            return response
        
        # Standard AI response without web search
        client = genai.Client(api_key=API_KEY)

        # Build conversation history
        history = []
        if chat_history:
            for msg in chat_history[-6:]:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                history.append(
                    types.Content(
                        role=role,
                        parts=[types.Part(text=content)]
                    )
                )

        # Add current user message
        history.append(
            types.Content(
                role="user",
                parts=[types.Part(text=user_message)]
            )
        )

        # Try models in order
        last_error = None
        for model_name in MODELS_TO_TRY:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        max_output_tokens=1024,
                        temperature=0.7,
                    )
                )
                return response.text
            except Exception as e:
                last_error = e
                err_str = str(e).lower()
                # If model not found, try next; otherwise raise
                if "not found" in err_str or "404" in err_str or "invalid" in err_str:
                    continue
                raise e

        # All models failed
        return get_fallback_response(user_message)

    except Exception as e:
        err_str = str(e)
        if "api_key" in err_str.lower() or "api key" in err_str.lower():
            return "⚠️ AI service configuration error. Please check the API key."
        elif "quota" in err_str.lower():
            return "⚠️ AI service quota exceeded. Please try again later."
        else:
            return get_fallback_response(user_message)


def get_fallback_response(message: str) -> str:
    """Fallback responses when AI is unavailable."""
    message_lower = message.lower()

    if any(word in message_lower for word in ["earthquake", "bhukamp", "seismic"]):
        return """**During an Earthquake:**
• **DROP** to hands and knees immediately
• Take **COVER** under a sturdy desk or table
• **HOLD ON** until shaking stops
• Stay away from windows and heavy furniture
• If outdoors, move away from buildings and power lines
• After shaking stops, check for injuries and exit carefully

📞 Emergency: **112** | NDMA Helpline: **1078**"""

    elif any(word in message_lower for word in ["flood", "baarish", "water", "inundation"]):
        return """**During a Flood:**
• Move to higher ground immediately
• Do NOT walk through moving water (even 6 inches can knock you down)
• Avoid driving through flooded roads
• Turn off electricity at the main switch
• Keep emergency kit ready: water, food, medicines, documents
• Follow evacuation orders from authorities

📞 Emergency: **112** | NDMA Helpline: **1078**"""

    elif any(word in message_lower for word in ["fire", "aag", "blaze"]):
        return """**During a Fire:**
• Activate the fire alarm immediately
• Call **101** (Fire) and **112** (Emergency)
• Crawl low under smoke — clean air is near the floor
• Feel doors before opening — if hot, use another exit
• Never use elevators during a fire
• Meet at the designated assembly point
• Stop, Drop, and Roll if clothes catch fire

📞 Fire: **101** | Emergency: **112**"""

    elif any(word in message_lower for word in ["cyclone", "toofan", "hurricane", "typhoon"]):
        return """**During a Cyclone:**
• Stay indoors away from windows
• Secure loose objects outside
• Keep emergency supplies ready
• Follow weather alerts and evacuation orders
• After the cyclone, beware of fallen power lines and debris

📞 Emergency: **112** | NDMA Helpline: **1078**"""

    elif any(word in message_lower for word in ["kit", "emergency kit", "bag", "supplies"]):
        return """**72-Hour Emergency Kit (NDMA Recommended):**
• 💧 Water — 3 litres per person per day
• 🍱 Non-perishable food (3-day supply)
• 💊 Medicines and first aid kit
• 📄 Copies of important documents (Aadhaar, insurance)
• 🔦 Torch with extra batteries
• 📻 Battery-powered radio
• 🧥 Warm clothes and blankets
• 📞 Emergency contact list (written, not just on phone)
• 💰 Some cash

📞 Emergency: **112** | NDMA Helpline: **1078**"""

    elif any(word in message_lower for word in ["number", "helpline", "call", "contact"]):
        return """**India Emergency Numbers:**
• 🚨 **112** — National Emergency (Police + Fire + Ambulance)
• 🔥 **101** — Fire Brigade
• 🚑 **102** — Ambulance
• 👮 **100** — Police
• 🏛️ **1078** — NDMA Disaster Helpline
• 🆘 **108** — Emergency Response Services
• 👶 **1098** — Childline
• 👩 **1091** — Women Helpline

Save these in your phone **right now** — don't wait for an emergency!"""

    else:
        return """I'm here to help with disaster preparedness! You can ask me about:
• 🌍 **Earthquakes** — Drop, Cover, Hold On
• 🌊 **Floods** — Evacuation and safety tips
• 🔥 **Fires** — Escape routes and fire safety
• 🌀 **Cyclones** — Shelter and preparation
• 🎒 **Emergency Kits** — What to pack
• 📞 **Emergency Numbers** — Who to call
• 🏛️ **NDMA Guidelines** — Official safety protocols

**Key Numbers:** 112 (Emergency) | 101 (Fire) | 102 (Ambulance) | 1078 (NDMA)"""


def generate_drill_hint(scenario: str, choice_made: str) -> str:
    """Generate AI feedback for drill choices."""
    if not API_KEY:
        return "Good thinking! Always prioritize safety first."
    try:
        client = genai.Client(api_key=API_KEY)
        prompt = f"""In a disaster drill scenario: "{scenario}"
A student chose: "{choice_made}"

Give a brief 2-sentence feedback on whether this was a good safety choice and why,
from the perspective of NDMA guidelines. Be encouraging and educational."""

        for model_name in MODELS_TO_TRY:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                return response.text
            except Exception:
                continue
        return "Remember: In any emergency, stay calm, follow safety protocols, and help others when it's safe to do so."
    except Exception:
        return "Remember: In any emergency, stay calm, follow safety protocols, and help others when it's safe to do so."
