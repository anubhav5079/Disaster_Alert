"""
Quiz question bank for SafeSchool AI
Covers: Earthquake, Flood, Fire, Cyclone, General Preparedness
"""

QUIZ_QUESTIONS = {
    "earthquake": [
        {
            "id": "eq1",
            "question": "What is the correct action during an earthquake indoors?",
            "options": [
                "Run outside immediately",
                "Drop, Cover, and Hold On under a sturdy table",
                "Stand in a doorway",
                "Call for help immediately"
            ],
            "correct": 1,
            "explanation": "Drop, Cover, and Hold On is the internationally recommended action. Running outside risks injury from falling debris."
        },
        {
            "id": "eq2",
            "question": "Which Indian state has the highest earthquake risk (Zone V)?",
            "options": ["Goa", "Kerala", "Uttarakhand and Northeast India", "Tamil Nadu"],
            "correct": 2,
            "explanation": "Zone V (highest risk) includes Uttarakhand, Himachal Pradesh, J&K, and the entire Northeast India."
        },
        {
            "id": "eq3",
            "question": "After an earthquake, you should check for gas leaks by:",
            "options": [
                "Using a lighter to check",
                "Smelling for gas and checking the meter",
                "Turning on all gas appliances",
                "Ignoring it if you don't smell anything"
            ],
            "correct": 1,
            "explanation": "Smell for gas and visually check the meter. Never use open flames. If you suspect a leak, evacuate and call authorities."
        },
        {
            "id": "eq4",
            "question": "What does 'liquefaction' mean during an earthquake?",
            "options": [
                "Water flooding the area",
                "Soil behaving like liquid due to shaking",
                "Buildings melting",
                "Rivers changing course"
            ],
            "correct": 1,
            "explanation": "Liquefaction occurs when saturated soil temporarily loses strength during shaking, causing buildings to sink or tilt."
        },
        {
            "id": "eq5",
            "question": "The NDMA helpline number in India is:",
            "options": ["100", "1078", "108", "1800"],
            "correct": 1,
            "explanation": "1078 is the NDMA (National Disaster Management Authority) helpline. 112 is the national emergency number."
        }
    ],
    "flood": [
        {
            "id": "fl1",
            "question": "During a flood warning, you should first:",
            "options": [
                "Wait and watch the water level",
                "Move to higher ground immediately",
                "Drive through flooded roads to escape",
                "Store valuables in the basement"
            ],
            "correct": 1,
            "explanation": "Moving to higher ground immediately is the safest action. Never wait to see how high water rises."
        },
        {
            "id": "fl2",
            "question": "How deep does moving floodwater need to be to knock an adult off their feet?",
            "options": ["2 feet", "1 foot", "6 inches", "3 feet"],
            "correct": 2,
            "explanation": "Just 6 inches of moving water can knock an adult down. Never walk through moving floodwater."
        },
        {
            "id": "fl3",
            "question": "Which Indian state is most frequently affected by floods?",
            "options": ["Rajasthan", "Bihar and Assam", "Gujarat", "Karnataka"],
            "correct": 1,
            "explanation": "Bihar and Assam face annual flooding from the Ganga and Brahmaputra rivers. Kerala also faces severe floods."
        },
        {
            "id": "fl4",
            "question": "During a flood, electricity should be:",
            "options": [
                "Left on for emergency lighting",
                "Turned off at the main switch",
                "Used normally",
                "Only turned off if water enters the house"
            ],
            "correct": 1,
            "explanation": "Turn off electricity at the main switch to prevent electrocution. Water and electricity are a deadly combination."
        },
        {
            "id": "fl5",
            "question": "What should an emergency flood kit contain?",
            "options": [
                "Only food and water",
                "Water, food, medicines, documents, torch, and first aid",
                "Just important documents",
                "Mobile phone and charger only"
            ],
            "correct": 1,
            "explanation": "A complete emergency kit includes water (3 days supply), non-perishable food, medicines, copies of documents, torch, first aid kit, and warm clothes."
        }
    ],
    "fire": [
        {
            "id": "fi1",
            "question": "If your clothes catch fire, you should:",
            "options": [
                "Run to find water",
                "Stop, Drop, and Roll",
                "Fan the flames to put them out",
                "Remove clothes quickly while standing"
            ],
            "correct": 1,
            "explanation": "Stop, Drop, and Roll smothers the flames. Running fans the fire and makes it worse."
        },
        {
            "id": "fi2",
            "question": "When escaping a smoke-filled building, you should:",
            "options": [
                "Stand upright and run",
                "Crawl low to the ground",
                "Use the elevator",
                "Open all windows first"
            ],
            "correct": 1,
            "explanation": "Smoke rises, so cleaner air is near the floor. Crawl low to avoid inhaling toxic smoke."
        },
        {
            "id": "fi3",
            "question": "Before opening a door during a fire, you should:",
            "options": [
                "Open it quickly to check",
                "Feel the door and handle for heat",
                "Break it down",
                "Ignore it and use the window"
            ],
            "correct": 1,
            "explanation": "A hot door means fire is on the other side. Use an alternate exit. A cool door may be safe to open slowly."
        },
        {
            "id": "fi4",
            "question": "The fire emergency number in India is:",
            "options": ["100", "102", "101", "108"],
            "correct": 2,
            "explanation": "101 is the fire emergency number. 112 is the national emergency number that connects to all services."
        },
        {
            "id": "fi5",
            "question": "A fire extinguisher should be used with the PASS technique. What does PASS stand for?",
            "options": [
                "Pull, Aim, Squeeze, Sweep",
                "Push, Activate, Spray, Stop",
                "Point, Aim, Shoot, Spray",
                "Pull, Apply, Spray, Secure"
            ],
            "correct": 0,
            "explanation": "PASS: Pull the pin, Aim at the base of the fire, Squeeze the handle, Sweep side to side."
        }
    ],
    "cyclone": [
        {
            "id": "cy1",
            "question": "Which coast of India is most vulnerable to cyclones?",
            "options": [
                "West coast (Arabian Sea)",
                "East coast (Bay of Bengal)",
                "Both coasts equally",
                "Neither coast"
            ],
            "correct": 1,
            "explanation": "The Bay of Bengal generates more cyclones than the Arabian Sea. States like Odisha, Andhra Pradesh, and West Bengal are most affected."
        },
        {
            "id": "cy2",
            "question": "During a cyclone, you should stay away from:",
            "options": [
                "Interior rooms",
                "Windows and glass doors",
                "Ground floor",
                "Staircases"
            ],
            "correct": 1,
            "explanation": "Windows and glass doors can shatter from high winds and flying debris. Stay in interior rooms away from windows."
        },
        {
            "id": "cy3",
            "question": "The 'eye' of a cyclone is:",
            "options": [
                "The most dangerous part",
                "A calm area at the center — but danger returns after it passes",
                "Where the cyclone starts",
                "The outer rain bands"
            ],
            "correct": 1,
            "explanation": "The eye appears calm, but the eyewall (just outside) has the strongest winds. Do NOT go outside when the eye passes — the other side is equally dangerous."
        },
        {
            "id": "cy4",
            "question": "India's cyclone warning system is managed by:",
            "options": ["NDMA", "IMD (India Meteorological Department)", "ISRO", "Coast Guard"],
            "correct": 1,
            "explanation": "IMD issues cyclone warnings and tracks storms. They use a color-coded alert system: Yellow, Orange, and Red."
        },
        {
            "id": "cy5",
            "question": "What should you do with loose outdoor objects before a cyclone?",
            "options": [
                "Leave them outside",
                "Secure or bring them indoors",
                "Tie them to trees",
                "Move them to the roof"
            ],
            "correct": 1,
            "explanation": "Loose objects become dangerous projectiles in high winds. Secure or bring indoors furniture, pots, signs, and any loose items."
        }
    ],
    "general": [
        {
            "id": "ge1",
            "question": "What is the national emergency number in India?",
            "options": ["100", "108", "112", "1078"],
            "correct": 2,
            "explanation": "112 is India's unified emergency number connecting to police, fire, and ambulance services."
        },
        {
            "id": "ge2",
            "question": "NDMA stands for:",
            "options": [
                "National Disaster Management Authority",
                "National Defense and Military Agency",
                "Natural Disaster Monitoring Association",
                "National Development and Management Agency"
            ],
            "correct": 0,
            "explanation": "NDMA (National Disaster Management Authority) is India's apex body for disaster management, established under the DM Act 2005."
        },
        {
            "id": "ge3",
            "question": "An emergency kit should have enough supplies for at least:",
            "options": ["12 hours", "24 hours", "72 hours (3 days)", "1 week"],
            "correct": 2,
            "explanation": "NDMA recommends a 72-hour emergency kit as it may take that long for rescue teams to reach you after a major disaster."
        },
        {
            "id": "ge4",
            "question": "The Sendai Framework for Disaster Risk Reduction aims to reduce disaster losses by:",
            "options": ["2025", "2030", "2035", "2040"],
            "correct": 1,
            "explanation": "The Sendai Framework (2015-2030) is a global agreement to reduce disaster risk and losses, endorsed by India."
        },
        {
            "id": "ge5",
            "question": "During any disaster, the most important first step is:",
            "options": [
                "Take photos for social media",
                "Stay calm and assess the situation",
                "Call friends and family",
                "Look for valuables"
            ],
            "correct": 1,
            "explanation": "Staying calm allows you to think clearly and make better decisions. Panic leads to poor choices that can worsen the situation."
        }
    ]
}

BADGE_THRESHOLDS = {
    "Beginner": 0,
    "Aware": 100,
    "Prepared": 300,
    "Guardian": 600
}

def get_badge(points: int) -> str:
    badge = "Beginner"
    for level, threshold in BADGE_THRESHOLDS.items():
        if points >= threshold:
            badge = level
    return badge

BADGE_ICONS = {
    "Beginner": "🌱",
    "Aware": "🔵",
    "Prepared": "🟡",
    "Guardian": "🛡️"
}

DISASTER_COLORS = {
    "earthquake": "#e67e22",
    "flood": "#2980b9",
    "fire": "#e74c3c",
    "cyclone": "#8e44ad",
    "general": "#27ae60"
}
