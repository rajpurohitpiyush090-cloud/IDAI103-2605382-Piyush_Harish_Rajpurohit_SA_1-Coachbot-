import os
import time
from datetime import datetime

import pandas as pd
import streamlit as st
from google import genai
from google.genai import errors, types

# Tried in order: the backups are used when a model is busy.
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash-lite"]

FEATURES = {
    "Position workout": "Create a full-body workout plan suited to the demands of this position. Give a table: exercise, sets, reps, rest, why it helps.",
    "Injury recovery plan": "Create a cautious 2-week return-to-training schedule around the injury. List movements to avoid and signs that mean stop.",
    "Tactical coaching": "Give tactical tips for this position, with 3 decision-making drills and what good execution looks like.",
    "Week of nutrition": "Make a 7-day meal table using affordable local foods that respects the diet and allergies.",
    "Warm-up and cool-down": "Design a timed warm-up and cool-down for this sport and position.",
    "Stamina builder": "Build a 4-week progressive stamina plan with an effort level (1-10) for each session.",
    "Mobility routine": "Give a 15-minute mobility routine that protects the risk areas, with cues for each move.",
    "Hydration plan": "Plan fluids and electrolytes before, during and after training and matches, including hot weather.",
    "Match-day mindset": "Write a pre-match routine: visualisation, breathing, self-talk and how to reset after a mistake.",
    "Weekly schedule": "Lay out a 7-day table balancing training, matches, school, sleep and at least 1 full rest day.",
}

STYLES = {
    "Careful": ("low", "Stick to well-established, conservative advice."),
    "Balanced": ("medium", "Mix proven advice with some variety."),
    "Creative": ("medium", "Suggest inventive drills and games, while keeping every safety limit."),
}

SYSTEM = """You are CoachBot, a supportive youth sports coach.
The athlete is a young person. Safety comes first:
- Never suggest training through pain, maximal lifts, supplements, crash diets or calorie deficits.
- If an injury is mentioned, adapt the plan and say a doctor or physiotherapist must clear it.
- Suit the advice to the athlete's age and to low-cost equipment.
Use short headings, plain words and tables where useful."""


def get_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY")


def build_prompt(profile, feature, style, extra):
    lines = "\n".join(f"- {k}: {v or 'none given'}" for k, v in profile.items())
    return (f"Athlete profile:\n{lines}\n\nTask: {FEATURES[feature]}\n"
            f"Coaching style: {STYLES[style][1]}\nExtra request: {extra or 'none'}")


def ask_coach(prompt, style):
    client = genai.Client(api_key=get_key())
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        thinking_config=types.ThinkingConfig(thinking_level=STYLES[style][0]),
    )
    for number, model in enumerate(MODELS):
        try:
            reply = client.models.generate_content(model=model, contents=prompt, config=config)
            break
        except errors.APIError as e:
            if e.code not in (429, 500, 503, 504) or number == len(MODELS) - 1:
                raise
            time.sleep(2)
    if not reply.text:
        raise ValueError("The model returned no text. Try rewording your request.")
    return reply.text, model


st.set_page_config(page_title="CoachBot AI", page_icon="🏅", layout="wide")
st.title("CoachBot AI")
st.write("Your training, built around your sport, position and body.")
st.session_state.setdefault("log", [])

with st.sidebar:
    st.header("Athlete profile")
    sport = st.selectbox("Sport", ["Cricket", "Football", "Basketball", "Athletics", "Badminton", "Kabaddi", "Hockey"])
    position = st.text_input("Position or event", placeholder="Fast bowler")
    age = st.slider("Age", 10, 19, 15)
    injury = st.text_area("Injuries or risk areas", placeholder="Recovering from knee strain")
    goal = st.selectbox("Goal", ["Build stamina", "Get stronger", "Improve tactics", "Recover from injury"])
    intensity = st.select_slider("Intensity", ["Light", "Moderate", "Hard"], "Moderate")
    diet = st.selectbox("Diet", ["Vegetarian", "Non-vegetarian", "Vegan", "Eggetarian"])
    allergies = st.text_input("Food allergies")

feature = st.selectbox("What do you need?", list(FEATURES))
style = st.radio("Coaching style", list(STYLES), horizontal=True)
extra = st.text_input("Anything else?", placeholder="Tournament in two weeks")

if st.button("Get my plan", type="primary"):
    if not get_key():
        st.error("Add GEMINI_API_KEY to Streamlit secrets or your environment.")
    elif not position.strip():
        st.warning("Enter your position or event in the sidebar.")
    else:
        profile = {"Sport": sport, "Position": position, "Age": age, "Injuries": injury,
                   "Goal": goal, "Intensity": intensity, "Diet": diet, "Allergies": allergies}
        entry = {"time": datetime.now().isoformat(timespec="seconds"), "model": "",
                 "feature": feature, "style": style,
                 "prompt": build_prompt(profile, feature, style, extra),
                 "response": "", "error": ""}
        try:
            with st.spinner("Your coach is writing..."):
                entry["response"], entry["model"] = ask_coach(entry["prompt"], style)
        except Exception as e:
            entry["error"] = str(e)
            st.error(f"Couldn't get a plan: {e}")
        st.session_state.log.append(entry)

good = [e for e in st.session_state.log if e["response"]]
if good:
    latest = good[-1]
    st.subheader(f"{latest['feature']} ({latest['style'].lower()} style)")
    st.caption(f"Answered by {latest['model']}")
    st.markdown(latest["response"])
    st.caption("AI advice can be wrong. Check it with your coach, and see a doctor or physio about pain or injury.")
    with st.expander("Prompt sent to Gemini"):
        st.code(latest["prompt"], language=None, wrap_lines=True)

if st.session_state.log:
    st.download_button("Download test log (CSV)",
                       pd.DataFrame(st.session_state.log).to_csv(index=False),
                       "coachbot_log.csv", "text/csv")
