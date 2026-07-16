"""
Sends the structured analysis (from analysis_engine.py) to Groq's free API
and asks it to generate business insights: pros, cons, and recommendations.

Groq gives free API access to fast open-source models (like Llama 3).
Sign up free at https://console.groq.com to get an API key.
"""

import os
import json
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

MODEL_NAME = "llama-3.1-8b-instant"  # fast + free tier friendly


def build_prompt(analysis: dict, user_question: str = "") -> str:
    question_block = ""
    if user_question and user_question.strip():
        question_block = f"""
The user specifically asked: "{user_question.strip()}"
Make sure your summary and recommendations directly address this question.
"""

    return f"""You are a senior business data analyst. Based on the structured
data analysis below, provide a clear business insight report.
{question_block}
DATA ANALYSIS:
- Total rows analyzed: {analysis['row_count']}
- Summary statistics: {json.dumps(analysis['summary_stats'], indent=2)}
- Correlations found: {json.dumps(analysis['correlations'], indent=2)}
- Trends detected: {json.dumps(analysis['trends'], indent=2)}
- Anomalies/outliers: {json.dumps(analysis['anomalies'], indent=2)}

Respond ONLY in valid JSON with this exact structure, no extra text:
{{
  "summary": "2-3 sentence plain-English overview of what this data shows",
  "pros": ["strength 1", "strength 2", "strength 3"],
  "cons": ["risk/weakness 1", "risk/weakness 2", "risk/weakness 3"],
  "recommendations": ["actionable recommendation 1", "recommendation 2", "recommendation 3"]
}}
"""


def generate_insights(analysis: dict, user_question: str = "") -> dict:
    prompt = build_prompt(analysis, user_question)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=800,
    )

    raw_text = response.choices[0].message.content.strip()

    # Clean up in case the model wraps JSON in markdown fences
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        raw_text = raw_text.replace("json", "", 1).strip()

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        # Fallback if the model didn't return clean JSON
        return {
            "summary": raw_text,
            "pros": [],
            "cons": [],
            "recommendations": []
        }
