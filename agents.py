
"""Small, beginner-friendly AI agent demonstrations used by FitBot."""

import re


def reflex_agent(message):
    """
    Simple Reflex Agent:
    Responds to clear inputs using condition-action rules.
    Returns None when Gemini should handle the message.
    """

    text = message.lower().strip()

    # Match only complete greeting messages.
    greetings = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    ]

    if text in greetings:
        return (
            "Hi! I'm FitBot. Tell me your fitness goal "
            "and I can help you get started."
        )

    # Warm-up rule.
    if re.search(r"\b(warm[ -]?up|warmup)\b", text):
        return (
            "Start with 5–10 minutes of easy walking or marching "
            "in place. Then perform gentle dynamic movements."
        )

    # Cool-down rule.
    if re.search(r"\b(cool[ -]?down|cooldown)\b", text):
        return (
            "Finish with 3–5 minutes of easy movement "
            "and gentle stretching. Do not force a stretch."
        )

    # Other messages are forwarded to Gemini.
    return None


def goal_based_agent(goal, place, level, equipment, days):
    """
    Goal-Based Agent:
    Selects a basic workout direction according to the user's goal.
    """

    goal_map = {
        "General fitness":
            "Use a balanced full-body routine with light cardio.",

        "Build strength":
            "Prioritize basic strength exercises with controlled technique.",

        "Build muscle":
            "Use beginner resistance exercises and allow recovery days.",

        "Lose weight safely":
            "Combine manageable full-body strength training with "
            "enjoyable cardio. Avoid crash diets."
    }

    recommendation = goal_map.get(
        goal,
        goal_map["General fitness"]
    )

    return (
        f"Goal-based plan: {recommendation}\n\n"
        f"Experience level: {level}\n"
        f"Training location: {place}\n"
        f"Available equipment: {equipment}\n"
        f"Workout days per week: {days}"
    )


def offline_fallback(message, goal):
    """
    Provides a basic response if Gemini is temporarily unavailable.
    """

    text = message.lower()

    fitness_keywords = [
        "gym",
        "workout",
        "plan",
        "exercise",
        "fitness",
        "stamina",
        "weight",
        "muscle",
        "diet"
    ]

    if any(word in text for word in fitness_keywords):
        return (
            f"Gemini is temporarily unavailable. "
            f"Your fitness goal is: {goal}.\n\n"
            "Here is a basic beginner suggestion:\n\n"
            "1. Warm up with 5–10 minutes of easy walking or marching.\n"
            "2. Try 2 sets of comfortable bodyweight squats.\n"
            "3. Try 2 sets of wall push-ups.\n"
            "4. Walk at a comfortable pace for a few minutes.\n"
            "5. Finish with gentle stretching.\n\n"
            "Rest between sets and stop if you experience pain. "
            "Tell me your available equipment for more suitable guidance."
        )

    return (
        "Gemini is temporarily unavailable right now. "
        "Please try again in a little while. "
        "I can still provide basic workout guidance. "
        "Tell me your fitness goal, training location "
        "and available equipment."
    )
