import requests
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL

OPENROUTER_URL = "https://openrouter.ai/v1/chat/completions"


def call_openrouter(messages, max_tokens=600, temperature=0.7):

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

        if response.status_code != 200:
            return f"API ERROR: {response.status_code} - {response.text}"

        data = response.json()

        if "choices" not in data or len(data["choices"]) == 0:
            return "API ERROR: No choices returned"

        return data["choices"][0]["message"]["content"].strip()

    except Exception as e:
        return f"REQUEST ERROR: {str(e)}"


def generate_questions(industry, product_type):

    prompt = f"""
Generate exactly 10 short, clear startup evaluation questions.

Industry: {industry}
Product: {product_type}

Return only plain numbered questions.
"""

    messages = [
        {"role": "system", "content": "You are a startup investment analyst."},
        {"role": "user", "content": prompt}
    ]

    result = call_openrouter(messages)

    if "ERROR" in result.upper():
        print("QUESTION GENERATION FAILED:", result)
        return []

    lines = result.split("\n")
    questions = []

    for line in lines:
        clean = line.strip()
        if not clean:
            continue

        # Remove numbering safely
        if clean[0].isdigit():
            parts = clean.split(".", 1)
            if len(parts) > 1:
                clean = parts[1].strip()

        questions.append(clean)

    return questions[:10]


def generate_feedback(responses, industry, product_type, score):

    prompt = f"""
Startup Evaluation Report

Industry: {industry}
Product: {product_type}
Score: {score}%

Answers:
{responses}

Provide:
1. Overall Assessment
2. Weak Areas
3. Strategic Improvements
4. Monetization Advice
5. 90-Day Action Plan
"""

    messages = [
        {"role": "system", "content": "You are a VC advisor."},
        {"role": "user", "content": prompt}
    ]

    return call_openrouter(messages)
