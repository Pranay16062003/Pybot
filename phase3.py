# app3_final.py — Enhanced Logic for Python + DSA Chatbot

import random
import datetime
import os

# Optional OpenAI integration
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# XP system
USER_XP = 0
LEVEL_THRESHOLDS = [0, 100, 250, 500, 1000]

# Fun facts & tips
FUN_FACTS = [
    "Python was named after 'Monty Python’s Flying Circus'.",
    "DSA improves problem-solving by up to 80% in real-world coding.",
    "Python supports multiple programming paradigms.",
    "In Big-O, 'O(1)' means constant time, not 1 second!"
]

TIPS = [
    "Practice recursion daily to master trees and backtracking.",
    "Use a whiteboard or pen/paper to debug logic before coding.",
    "Leetcode's easy problems help cement core concepts.",
    "Don't memorize syntax — master the logic."
]

RESOURCES = [
    "GeeksforGeeks DSA Track: https://bit.ly/3Lh0f7y",
    "Python Docs: https://docs.python.org/3/",
    "DSA Cracker Sheet: https://takeuforward.org/interviews/striver-sde-sheet/"
]

QUIZ_QUESTIONS = [
    ("What is the time complexity of binary search?", "O(log n)"),
    ("Which data structure uses FIFO?", "Queue"),
    ("What does 'self' represent in Python classes?", "The instance of the class"),
    ("Which sort has the best average-case time?", "Merge sort"),
    ("Python keyword to define a function?", "def"),
]

# XP system helpers
def get_level(xp):
    level = 0
    for threshold in LEVEL_THRESHOLDS:
        if xp >= threshold:
            level += 1
    return level

def award_xp(amount=50):
    global USER_XP
    USER_XP += amount
    return USER_XP, get_level(USER_XP)

# AI prompt builder
def build_prompt(query, context=None):
    prompt = "You're an intelligent Python + DSA tutor bot helping students with beginner-to-advanced questions.\n"
    if context:
        for q, r in context[-3:]:
            prompt += f"Q: {q}\nA: {r}\n"
    prompt += f"Q: {query}\nA:"
    return prompt

# Main chatbot logic
def get_python_dsa_response(user_input, history=None, use_ai=False, ai_context=None, suggest_topics=False):
    user_input = user_input.lower().strip()

    if user_input in ["help", "commands", "?"]:
        return (
            "🤖 Commands:\n"
            "- 'quiz' : Start a DSA quiz\n"
            "- 'tip' / 'funfact' : Get a helpful insight\n"
            "- 'resources' : Get learning resources\n"
            "- 'xp' : Show your XP and level\n"
            "- 'help' : Show this message"
        )
    elif user_input == "resources":
        return "📚 Resources:\n" + "\n".join(f"- {r}" for r in RESOURCES)
    elif user_input == "funfact":
        return f"💡 Fun Fact: {random.choice(FUN_FACTS)}"
    elif user_input == "tip":
        return f"📌 Tip: {random.choice(TIPS)}"
    elif user_input == "xp":
        level = get_level(USER_XP)
        return f"🏅 XP: {USER_XP} | Level: {level}"

    if use_ai and OPENAI_AVAILABLE and os.environ.get("OPENAI_API_KEY"):
        try:
            openai.api_key = os.environ.get("OPENAI_API_KEY")
            prompt = build_prompt(user_input, ai_context)
            response = openai.Completion.create(
                model="text-davinci-003",
                prompt=prompt,
                max_tokens=400,
                temperature=0.7
            )
            return response.choices[0].text.strip()
        except Exception as e:
            return f"[AI Error] {str(e)}"

    # Default fallback
    if suggest_topics:
        fallback = {
            "stack": "A Stack is a LIFO structure. Use `.append()` and `.pop()` in Python.",
            "queue": "A Queue is FIFO. You can use `collections.deque` for efficient operations.",
            "recursion": "Recursion is a function calling itself. Key: base case + breaking down problems.",
            "linked list": "Linked List is a chain of nodes with data and next reference."
        }
        for key, val in fallback.items():
            if key in user_input:
                return val
    return "I didn't get that. Type 'help' for options or try rephrasing."

