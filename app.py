import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from agents import reflex_agent, goal_based_agent, offline_fallback

# Load .env from the project folder. Windows environment variables take precedence.
load_dotenv()

st.set_page_config(page_title="FitBot - Fitness Assistant", page_icon="💪", layout="centered")
st.markdown("""
<style>
.block-container {max-width: 850px; padding-top: 1.5rem; padding-bottom: 5rem;}
.hero {padding: 1.3rem 1.4rem; border-radius: 18px; background: #163b2c; color: white; margin-bottom: 1rem;}
.hero h1 {color: white; margin: 0;}
.hero p {color: #d9f5e4; margin-bottom: 0;}
div[data-testid="stChatMessage"] {border-radius: 14px;}
</style>
""", unsafe_allow_html=True)
st.markdown("""
<div class="hero">
  <h1>💪 FitBot</h1>
  <p>Your beginner-friendly fitness and workout assistant</p>
</div>
""", unsafe_allow_html=True)
st.write("Ask me about simple workouts, exercise basics, healthy habits, or a beginner workout plan.")

with st.sidebar:
    st.header("Your fitness details")
    goal = st.selectbox("Your goal", ["General fitness", "Build strength", "Build muscle", "Lose weight safely"])
    level = st.selectbox("Experience", ["Beginner", "Some experience" , "Expert"])
    place = st.selectbox("Where will you exercise?", ["At home", "At the gym", "Outside"])
    days = st.selectbox("Days per week", ["2", "3", "4", "5"])
    equipment = st.selectbox("Equipment", ["No equipment", "Dumbbells", "Resistance bands", "Gym equipment"])
    st.caption("Your choices help FitBot tailor its suggestions.")
    with st.expander("AI concepts used in this project"):
        st.write("**Simple Reflex Agent:** uses condition-action rules for greetings, warm-up and cool-down questions.")
        st.write("**Goal-Based Agent:** selects workout direction using your fitness goal and profile.")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

goal_context = goal_based_agent(goal, place, level, equipment, days)
system_prompt = f"""
You are FitBot, a friendly beginner-level fitness and workout assistant for a student project.
Explain things simply and practically. The user's profile: goal={goal}, experience={level},
location={place}, days per week={days}, equipment={equipment}.
{goal_context}
Help with basic workout plans, exercise explanations, sets and repetitions, warm-ups, rest,
healthy eating, hydration and consistency. Include rest days in weekly plans.
Do not diagnose medical conditions, promise guaranteed results, recommend crash diets, or advise
exercising through severe pain. For injuries or medical concerns, recommend a qualified health
professional. For chest pain, fainting or severe breathing trouble, advise stopping and seeking
urgent medical help. You are an educational assistant, not a doctor.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []
if not st.session_state.messages:
    st.info("Hi! I'm FitBot. Choose a prompt below or type your own fitness question.")
    prompts = [
        "Make me a simple 3-day beginner workout plan",
        "Explain how to warm up before exercise",
        "Suggest healthy and affordable meal ideas",
    ]
    cols = st.columns(3)
    for i, item in enumerate(prompts):
        if cols[i].button(item, use_container_width=True, key=f"prompt_{i}"):
            st.session_state.pending_prompt = item
            st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask FitBot a fitness question...")
if not prompt and "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Reflex agent handles simple rule-based inputs before calling Gemini.
    reflex_answer = reflex_agent(prompt)
    if reflex_answer:
        answer = reflex_answer
        with st.chat_message("assistant"):
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
    else:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            answer = offline_fallback(prompt, goal)
            with st.chat_message("assistant"):
                st.warning("Gemini API key is not configured. Showing an offline beginner response.")
                st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        else:
            with st.chat_message("assistant"):
                with st.spinner("FitBot is thinking..."):
                    answer = None
                    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
                    try:
                        client = genai.Client(api_key=api_key)
                        history = []
                        for item in st.session_state.messages[-13:-1]:
                            role = "user" if item["role"] == "user" else "model"
                            history.append({"role": role, "parts": [{"text": item["content"]}]})
                        chat = client.chats.create(
                            model=model_name,
                            config={"system_instruction": system_prompt},
                            history=history,
                        )
                        # Retry temporary service overload/rate-limit failures with backoff.
                        for attempt in range(3):
                            try:
                                response = chat.send_message(prompt)
                                answer = response.text or "Sorry, I couldn't create a response. Please try again."
                                break
                            except Exception as exc:
                                error_text = str(exc).lower()
                                temporary = any(code in error_text for code in ("503", "unavailable", "429", "resource_exhausted", "504"))
                                if temporary and attempt < 2:
                                    time.sleep(2 ** attempt)
                                    continue
                                raise
                        st.markdown(answer)
                    except Exception as exc:
                        err = str(exc)
                        lower = err.lower()
                        if "api_key_invalid" in lower or ("invalid" in lower and "key" in lower):
                            answer = "Gemini rejected the API key. Create a new key in Google AI Studio and update the .env file."
                        elif "429" in lower or "quota" in lower or "resource_exhausted" in lower:
                            answer = "Gemini usage quota/rate limit is currently reached. Please wait and try again later."
                        elif "503" in lower or "unavailable" in lower or "504" in lower:
                            answer = offline_fallback(prompt, goal) + "\n\nGemini's service appears temporarily busy. FitBot tried again automatically."
                        else:
                            answer = f"Could not contact Gemini: {err[:250]}"
                        st.warning(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
