"""
Virtual Drill Engine for SafeSchool AI
Scenario-based interactive disaster simulations
"""

DRILL_SCENARIOS = {
    "earthquake_school": {
        "id": "earthquake_school",
        "title": "Earthquake at School",
        "disaster": "earthquake",
        "description": "It's 10 AM. You're in your classroom on the 2nd floor when the ground starts shaking violently.",
        "icon": "🌍",
        "steps": [
            {
                "id": "step1",
                "situation": "The ground starts shaking. Books fall off shelves. Your classmates are panicking.",
                "question": "What do you do FIRST?",
                "choices": [
                    {"id": "a", "text": "Run to the door and try to exit the building", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Drop to the floor, get under your desk, and hold on", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Stand near the window to see what's happening", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Shout for the teacher and wait standing", "outcome": "neutral", "points": 10}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Excellent! DROP, COVER, HOLD ON is the correct action. You protected yourself from falling objects.",
                    "bad": "❌ Running during shaking is dangerous — you can fall or be hit by debris. Always take cover first.",
                    "neutral": "⚠️ Waiting standing exposes you to falling objects. Always drop and take cover immediately."
                }
            },
            {
                "id": "step2",
                "situation": "The shaking has stopped. The classroom is dusty. Some ceiling tiles have fallen.",
                "question": "The shaking stopped. What do you do now?",
                "choices": [
                    {"id": "a", "text": "Immediately run outside as fast as possible", "outcome": "neutral", "points": 15},
                    {"id": "b", "text": "Check yourself and others for injuries, then calmly evacuate", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Use the elevator to get down faster", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Stay under the desk and wait for rescue", "outcome": "neutral", "points": 10}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Perfect! Check for injuries first, then evacuate calmly. Rushing can cause more injuries.",
                    "bad": "❌ Never use elevators after an earthquake — power may fail and aftershocks can trap you.",
                    "neutral": "⚠️ Good instinct to evacuate, but always check for injuries first and move calmly."
                }
            },
            {
                "id": "step3",
                "situation": "You're evacuating. You smell gas near the staircase.",
                "question": "You smell gas near the staircase. What do you do?",
                "choices": [
                    {"id": "a", "text": "Light a match to see if there's a leak", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Use your phone to call for help while standing there", "outcome": "bad", "points": 5},
                    {"id": "c", "text": "Move away quickly, don't use switches, alert others, and exit via another route", "outcome": "good", "points": 30},
                    {"id": "d", "text": "Ignore it and continue down the same staircase", "outcome": "bad", "points": 0}
                ],
                "correct": "c",
                "feedback": {
                    "good": "✅ Brilliant! Gas leaks are extremely dangerous. Move away, avoid sparks/switches, alert others, and use an alternate exit.",
                    "bad": "❌ Any spark near a gas leak can cause an explosion. Never use flames or electrical switches near a suspected gas leak."
                }
            },
            {
                "id": "step4",
                "situation": "You've reached the school assembly point outside. Your friend is missing.",
                "question": "Your friend is missing. What should you do?",
                "choices": [
                    {"id": "a", "text": "Go back into the building alone to find them", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Inform a teacher or rescue personnel immediately", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Wait at the assembly point and hope they come out", "outcome": "neutral", "points": 10},
                    {"id": "d", "text": "Call their phone repeatedly", "outcome": "neutral", "points": 15}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Correct! Always inform trained rescue personnel. Going back alone puts you at risk too.",
                    "bad": "❌ Never re-enter a damaged building alone. Inform rescue teams who have proper equipment and training.",
                    "neutral": "⚠️ Informing authorities is the most effective action — they can organize a proper search."
                }
            }
        ]
    },

    "flood_evacuation": {
        "id": "flood_evacuation",
        "title": "Flash Flood Evacuation",
        "disaster": "flood",
        "description": "Heavy rains have been falling for 2 days. A flood warning has been issued for your area. Water is rising near your school.",
        "icon": "🌊",
        "steps": [
            {
                "id": "step1",
                "situation": "The school principal announces a flood warning. Water is 500 meters away and rising.",
                "question": "What is your immediate priority?",
                "choices": [
                    {"id": "a", "text": "Go to the ground floor to monitor the water level", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Move to the upper floors of the school building", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Pack all your belongings before moving", "outcome": "bad", "points": 5},
                    {"id": "d", "text": "Call your parents and wait for them to pick you up", "outcome": "neutral", "points": 10}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Moving to higher ground (upper floors) is the right call when water is rising rapidly.",
                    "bad": "❌ Ground floor is the most dangerous during floods. Always move UP, not down.",
                    "neutral": "⚠️ Waiting for parents may take too long. Move to safety first, then communicate."
                }
            },
            {
                "id": "step2",
                "situation": "Water has entered the ground floor. You need to evacuate the building.",
                "question": "There's knee-deep water outside. How do you move?",
                "choices": [
                    {"id": "a", "text": "Run through the water as fast as possible", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Walk slowly and carefully, using a stick to check depth", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Swim through the water", "outcome": "neutral", "points": 10},
                    {"id": "d", "text": "Wait for the water to recede", "outcome": "neutral", "points": 15}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Walking slowly and checking depth prevents you from stepping into hidden holes or drains.",
                    "bad": "❌ Running in floodwater is dangerous — hidden obstacles, open drains, and currents can cause falls.",
                    "neutral": "⚠️ Moving carefully on foot is safer than swimming in potentially contaminated floodwater."
                }
            },
            {
                "id": "step3",
                "situation": "You see an electrical pole that has fallen into the water ahead.",
                "question": "There's a fallen electrical pole in the water. What do you do?",
                "choices": [
                    {"id": "a", "text": "Walk around it carefully — it's probably not live", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Stop, warn others, and find a completely different route", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Jump over the pole", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Use a wooden stick to move the pole", "outcome": "bad", "points": 5}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Excellent! Fallen power lines in water are extremely dangerous. Always find an alternate route and warn others.",
                    "bad": "❌ Water conducts electricity. A live wire in floodwater can electrocute anyone in the water nearby."
                }
            },
            {
                "id": "step4",
                "situation": "You've reached a relief camp. You're thirsty and see water in a container.",
                "question": "You're thirsty. There's water in an open container at the camp.",
                "choices": [
                    {"id": "a", "text": "Drink it immediately — you're very thirsty", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Ask relief workers if it's safe drinking water", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Drink floodwater if nothing else is available", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Wait until you get home to drink", "outcome": "neutral", "points": 10}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Always verify water safety with relief workers. Contaminated water causes cholera and other diseases after floods.",
                    "bad": "❌ Floodwater is heavily contaminated with sewage and chemicals. Drinking it causes serious illness."
                }
            }
        ]
    },

    "fire_escape": {
        "id": "fire_escape",
        "title": "School Fire Escape",
        "disaster": "fire",
        "description": "It's lunch break. You smell smoke coming from the school canteen area.",
        "icon": "🔥",
        "steps": [
            {
                "id": "step1",
                "situation": "You smell smoke. You can see a small fire in the canteen through the window.",
                "question": "What do you do first?",
                "choices": [
                    {"id": "a", "text": "Try to put out the fire yourself with water", "outcome": "bad", "points": 5},
                    {"id": "b", "text": "Activate the fire alarm and shout 'FIRE!'", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Go closer to see how big the fire is", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Call your parents first", "outcome": "bad", "points": 5}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Activating the alarm and alerting others is the most important first step — it saves everyone.",
                    "bad": "❌ Never approach a fire to investigate. Alert everyone first, then call 101 (Fire) or 112."
                }
            },
            {
                "id": "step2",
                "situation": "The fire alarm is ringing. Smoke is filling the corridor.",
                "question": "The corridor is smoky. How do you move toward the exit?",
                "choices": [
                    {"id": "a", "text": "Stand upright and run through the smoke", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Crawl low to the ground, covering your nose with cloth", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Go back to your classroom and close the door", "outcome": "neutral", "points": 15},
                    {"id": "d", "text": "Use the elevator to exit faster", "outcome": "bad", "points": 0}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ Crawling low keeps you below the toxic smoke. Cover your nose and mouth with a wet cloth if possible.",
                    "bad": "❌ Smoke rises — the air near the floor is cleaner. Never use elevators during a fire.",
                    "neutral": "⚠️ Closing the door can slow fire spread, but evacuating is safer if you can do so without passing through heavy smoke."
                }
            },
            {
                "id": "step3",
                "situation": "You reach a door. It feels warm to the touch.",
                "question": "The door feels warm. What do you do?",
                "choices": [
                    {"id": "a", "text": "Open it quickly and run through", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Do not open it — find another exit route", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Kick it open", "outcome": "bad", "points": 0},
                    {"id": "d", "text": "Pour water on the door first, then open it", "outcome": "neutral", "points": 15}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ A warm door means fire is on the other side. Opening it can cause a flashover. Find another exit.",
                    "bad": "❌ Opening a hot door can cause a sudden burst of flames (flashover) that can be fatal."
                }
            },
            {
                "id": "step4",
                "situation": "You've escaped the building. Your bag with your phone is inside.",
                "question": "You're safely outside. Your bag with your phone is inside. What do you do?",
                "choices": [
                    {"id": "a", "text": "Go back in quickly to get your phone", "outcome": "bad", "points": 0},
                    {"id": "b", "text": "Stay at the assembly point and report to your teacher", "outcome": "good", "points": 30},
                    {"id": "c", "text": "Wait near the entrance for firefighters to bring your bag", "outcome": "bad", "points": 5},
                    {"id": "d", "text": "Ask a friend to get your bag", "outcome": "bad", "points": 0}
                ],
                "correct": "b",
                "feedback": {
                    "good": "✅ No possession is worth your life. Report to your teacher at the assembly point so everyone is accounted for.",
                    "bad": "❌ Never re-enter a burning building for any reason. Material things can be replaced — lives cannot."
                }
            }
        ]
    }
}


def calculate_drill_result(scenario_id: str, choices: dict) -> dict:
    """
    Calculate drill outcome based on choices made.
    choices: {"step1": "b", "step2": "a", ...}
    Returns: outcome, points, feedback
    """
    scenario = DRILL_SCENARIOS.get(scenario_id)
    if not scenario:
        return {"outcome": "error", "points": 0, "feedback": []}

    total_points = 0
    max_points = 0
    feedback_list = []

    for step in scenario["steps"]:
        step_id = step["id"]
        max_points += 30
        choice_id = choices.get(step_id)

        if not choice_id:
            continue

        # Find the chosen option
        chosen = next((c for c in step["choices"] if c["id"] == choice_id), None)
        if not chosen:
            continue

        points = chosen["points"]
        total_points += points
        outcome_type = chosen["outcome"]

        feedback_text = step["feedback"].get(outcome_type, step["feedback"].get("neutral", ""))
        feedback_list.append({
            "step": step_id,
            "situation": step["situation"],
            "choice": chosen["text"],
            "feedback": feedback_text,
            "points": points,
            "is_correct": choice_id == step["correct"]
        })

    # Determine overall outcome
    percentage = (total_points / max_points * 100) if max_points > 0 else 0
    if percentage >= 80:
        outcome = "survived"
        outcome_msg = "🎉 Outstanding! You made excellent decisions and kept everyone safe."
    elif percentage >= 50:
        outcome = "injured"
        outcome_msg = "⚠️ You survived but made some risky choices. Review the feedback to improve."
    else:
        outcome = "failed"
        outcome_msg = "❌ Several critical mistakes were made. Study the correct actions and try again!"

    return {
        "outcome": outcome,
        "outcome_msg": outcome_msg,
        "points": total_points,
        "max_points": max_points,
        "percentage": round(percentage),
        "feedback": feedback_list
    }
