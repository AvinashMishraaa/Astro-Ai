import os
import json
from datetime import datetime

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


# ---------- LLM helper (Groq only) ---------- #

def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")
    return ChatGroq(
        groq_api_key=api_key,
        model_name="llama-3.3-70b-versatile",
        temperature=0.7,
    )


def build_profile(name: str, dob: str, tob: str, place: str) -> str:
    return (
        f"Name: {name}\n"
        f"Date of birth: {dob}\n"
        f"Time of birth: {tob}\n"
        f"Place of birth: {place}\n"
    )


# ---------- Full birth-chart reading (multi-section) ---------- #

def run_astro_reading(name: str, dob: str, tob: str, place: str) -> str:
    """
    One Groq model, used in 3 different 'roles' (like 3 agents):
      - Natal overview
      - Career/finance
      - Relationships/emotions
    We then combine them into one long report.
    """
    llm = get_llm()
    profile = build_profile(name, dob, tob, place)

    # 1) Natal overview
    natal_prompt = f"""
You are a Vedic astrologer focusing on the overall natal chart.

Using the birth data:

{profile}

Write a clear, modern-language overview including:
- Core personality & mindset
- Major strengths & talents
- Key challenges / growth areas
- Overall life themes

Write 3–5 short sections with headings. Avoid fear-based language.
"""
    natal_res = llm.invoke(natal_prompt).content

    # 2) Career & finance
    career_prompt = f"""
You are a Vedic astrologer specialising in career and finances.

Using the same birth data:

{profile}

Focus ONLY on:
- Suitable careers / fields
- Work style & skills
- Money habits and financial potential
- 3–4 practical suggestions

Write 2–3 short sections. Keep it practical and encouraging.
"""
    career_res = llm.invoke(career_prompt).content

    # 3) Relationships & emotions
    rel_prompt = f"""
You are a Vedic astrologer specialising in relationships and emotional patterns.

Using the same birth data:

{profile}

Discuss:
- Emotional needs & inner nature
- Relationship style (love & friendships)
- Communication patterns
- What helps them create healthy relationships

Write 2–3 short sections, warm and supportive.
"""
    rel_res = llm.invoke(rel_prompt).content

    report = (
        "=== Overall Birth-Chart Overview ===\n"
        f"{natal_res.strip()}\n\n"
        "=== Career, Education & Finances ===\n"
        f"{career_res.strip()}\n\n"
        "=== Relationships & Emotional Nature ===\n"
        f"{rel_res.strip()}\n"
    )

    return report


# ---------- Sun sign calculator ---------- #

SUN_MEANINGS = {
    "Aries": "Energetic, pioneering, direct. Strong desire to lead and start new things.",
    "Taurus": "Grounded, patient and sensual. Values stability, comfort and possessions.",
    "Gemini": "Curious, talkative and adaptable. Loves ideas, learning and variety.",
    "Cancer": "Emotional, nurturing and protective. Deep connection to home and family.",
    "Leo": "Confident, expressive and dramatic. Needs recognition and creative self-expression.",
    "Virgo": "Detail-oriented, analytical and helpful. Strong need to be useful and improve things.",
    "Libra": "Diplomatic, charming and fair-minded. Seeks harmony and balanced relationships.",
    "Scorpio": "Intense, passionate and probing. Drawn to depth, truth and transformation.",
    "Sagittarius": "Optimistic, adventurous and philosophical. Loves freedom and exploration.",
    "Capricorn": "Ambitious, disciplined and realistic. Focus on achievement and responsibility.",
    "Aquarius": "Independent, unconventional and humanitarian. Values freedom and originality.",
    "Pisces": "Sensitive, imaginative and compassionate. Strong intuition and artistic nature.",
}


def sun_sign_from_dob(dob: str):
    dt = datetime.fromisoformat(dob)
    d = dt.day
    m = dt.month

    if (m == 3 and d >= 21) or (m == 4 and d <= 19):
        sign = "Aries"
    elif (m == 4 and d >= 20) or (m == 5 and d <= 20):
        sign = "Taurus"
    elif (m == 5 and d >= 21) or (m == 6 and d <= 20):
        sign = "Gemini"
    elif (m == 6 and d >= 21) or (m == 7 and d <= 22):
        sign = "Cancer"
    elif (m == 7 and d >= 23) or (m == 8 and d <= 22):
        sign = "Leo"
    elif (m == 8 and d >= 23) or (m == 9 and d <= 22):
        sign = "Virgo"
    elif (m == 9 and d >= 23) or (m == 10 and d <= 22):
        sign = "Libra"
    elif (m == 10 and d >= 23) or (m == 11 and d <= 21):
        sign = "Scorpio"
    elif (m == 11 and d >= 22) or (m == 12 and d <= 21):
        sign = "Sagittarius"
    elif (m == 12 and d >= 22) or (m == 1 and d <= 19):
        sign = "Capricorn"
    elif (m == 1 and d >= 20) or (m == 2 and d <= 18):
        sign = "Aquarius"
    else:
        sign = "Pisces"

    return sign, SUN_MEANINGS.get(sign, "")


def sun_sign_calculator(dob: str):
    sign, meaning = sun_sign_from_dob(dob)
    return {"sign": sign, "meaning": meaning}


# ---------- Moon sign insight (JSON) ---------- #

def moon_sign_insight(dob: str, tob: str, place: str):
    llm = get_llm()
    profile = build_profile("User", dob, tob, place)

    prompt = f"""
You are a Vedic astrologer.

Based on the following birth details (approximate is fine), infer the SINGLE most likely Moon sign,
and explain the emotional nature.

Birth data:
{profile}

Return ONLY valid JSON in this form:

{{
  "moon_sign": "NameOfSign",
  "explanation": "2-3 paragraphs explaining emotions, instincts, inner world and patterns."
}}

Do NOT include any extra keys or text.
"""

    res = llm.invoke(prompt).content

    try:
        data = json.loads(res)
        if "moon_sign" not in data or "explanation" not in data:
            raise ValueError("missing keys")
        return data
    except Exception:
        # safe fallback
        return {
            "moon_sign": "Gemini",
            "explanation": (
                "Approximate Moon-sign reading. Emotions are quick, curious and changeable, "
                "with a strong need for mental stimulation and conversation. The mind is active "
                "and expressive, and moods can shift with new ideas and surroundings."
            ),
        }


# ---------- Numerology (Moolaank & Bhaagyank) ---------- #

def _digit_sum(n: int) -> int:
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n


def numerology_from_dob(dob: str):
    dt = datetime.fromisoformat(dob)
    moolaank = _digit_sum(dt.day)
    bhaagyank = _digit_sum(dt.day + dt.month + dt.year)

    llm = get_llm()
    prompt = f"""
You are a professional numerologist.

Explain the meaning of:
- Moolaank (Birth Number) = {moolaank}
- Bhaagyank (Life Path Number) = {bhaagyank}

Write 2-3 short paragraphs:
1) Briefly define both numbers.
2) Interpret them together for personality, relationships and career.
3) Keep it positive and practical.

Return plain text only, no JSON.
"""

    explanation = llm.invoke(prompt).content

    return {
        "moolaank": moolaank,
        "bhaagyank": bhaagyank,
        "explanation": explanation,
    }
