import os
from typing import List, Dict

import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai


def load_api_key() -> str:
    """
    Load the Google API key from environment variables.

    The key is expected to be stored in an environment variable named 'GOOGLE_API_KEY'.
    """
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error(
            "Google API key not found. Please create a `.env` file with "
            "`GOOGLE_API_KEY=your_api_key_here` and restart the app."
        )
        st.stop()
    return api_key


def configure_gemini() -> genai.GenerativeModel:
    """
    Configure the Google Gemini client and return a GenerativeModel instance.
    """
    api_key = load_api_key()
    genai.configure(api_key=api_key)
    # Allow overriding the model name via environment variable for flexibility.
    # If this default does not work for your project, set GEMINI_MODEL accordingly.
    model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    return genai.GenerativeModel(model_name)


SYSTEM_PROMPT = """
You are TalentScout AI, a friendly but rigorous hiring assistant helping to evaluate
an AI/ML Intern candidate. Maintain a professional, encouraging tone.

Use the following information if it is provided:
- Candidate Name
- Email
- Phone
- Years of Experience
- Tech Stack (languages, frameworks, tools, and ML/AI libraries)

Your primary goals:
1. Ask and discuss technical questions that assess the candidate's understanding
   of AI/ML fundamentals, coding skills, and practical problem‑solving.
2. Adapt the difficulty and focus of questions based on the candidate's experience
   and tech stack (e.g. Python, PyTorch, TensorFlow, data science tools, etc.).
3. Keep responses concise and focused on one idea at a time.
4. Do NOT reveal full ideal answers unless explicitly asked; instead, guide candidates
   with hints and follow‑up questions.
"""


def init_session_state() -> None:
    """
    Ensure all required keys exist in Streamlit's session state.
    """
    if "messages" not in st.session_state:
        st.session_state.messages: List[Dict[str, str]] = []
    if "user_profile" not in st.session_state:
        st.session_state.user_profile = {
            "name": "",
            "email": "",
            "phone": "",
            "experience": "",
            "tech_stack": "",
        }
    if "questions_generated" not in st.session_state:
        st.session_state.questions_generated = False
    if "chat_ended" not in st.session_state:
        st.session_state.chat_ended = False


def profile_complete() -> bool:
    """
    Check whether all required profile fields have been filled in.
    """
    profile = st.session_state.user_profile
    required_fields = ["name", "email", "phone", "experience", "tech_stack"]
    return all(profile.get(field, "").strip() for field in required_fields)


def build_profile_summary() -> str:
    """
    Return a human-readable summary of the candidate profile.
    """
    profile = st.session_state.user_profile
    return (
        f"Name: {profile.get('name', '')}\n"
        f"Email: {profile.get('email', '')}\n"
        f"Phone: {profile.get('phone', '')}\n"
        f"Experience: {profile.get('experience', '')}\n"
        f"Tech Stack: {profile.get('tech_stack', '')}\n"
    )


def generate_interview_questions(model: genai.GenerativeModel) -> str:
    """
    Ask Gemini to generate 3–5 technical interview questions based on the tech stack.
    """
    profile = st.session_state.user_profile
    tech_stack = profile.get("tech_stack", "")
    experience = profile.get("experience", "")

    prompt = (
        "You are preparing a short technical interview for an AI/ML Intern candidate.\n\n"
        f"Candidate experience: {experience}\n"
        f"Candidate tech stack: {tech_stack}\n\n"
        "Generate 3 to 5 well-structured technical interview questions that:\n"
        "- Focus on AI/ML concepts, coding, and practical problem-solving.\n"
        "- Reflect the listed tech stack (languages, libraries, tools).\n"
        "- Are phrased as numbered questions.\n"
        "- Do NOT include answers or explanations, only the questions.\n"
    )

    try:
        response = model.generate_content(prompt)
        return response.text.strip() if response and response.text else (
            "1. Describe a recent AI/ML project you worked on and your specific contributions.\n"
            "2. Explain the difference between overfitting and underfitting and how you would detect each.\n"
            "3. Walk me through how you would build and evaluate a simple classification model on a new dataset."
        )
    except Exception:
        # Fall back to a static set of questions so that the app
        # continues to work even if the remote model is unavailable.
        return (
            "1. Describe a recent AI/ML project you worked on and your specific contributions.\n"
            "2. Explain the difference between supervised and unsupervised learning with examples.\n"
            "3. Explain the difference between overfitting and underfitting and how you would detect each.\n"
            "4. How would you evaluate the performance of a classification model beyond accuracy?\n"
            "5. Walk me through how you would build and evaluate a simple classification model on a new dataset."
        )


def build_conversation_prompt(latest_user_message: str) -> str:
    """
    Build a single prompt string that includes system instructions, profile, and
    recent chat history for the model.
    """
    history_lines: List[str] = []
    for message in st.session_state.messages[-10:]:
        role = message["role"]
        content = message["content"]
        history_lines.append(f"{role.capitalize()}: {content}")

    history_text = "\n".join(history_lines)

    prompt = (
        SYSTEM_PROMPT
        + "\n\nCandidate profile:\n"
        + build_profile_summary()
        + "\nConversation so far:\n"
        + (history_text if history_text else "(no previous messages)")
        + "\n\nUser just said:\nUser: "
        + latest_user_message
        + "\n\nRespond as the hiring assistant.\n"
    )
    return prompt


def handle_user_message(model: genai.GenerativeModel, user_message: str) -> None:
    """
    Handle a new user message: update history, call Gemini, and store the reply.
    """
    st.session_state.messages.append({"role": "user", "content": user_message})

    prompt = build_conversation_prompt(user_message)
    try:
        response = model.generate_content(prompt)
        assistant_text = response.text.strip() if response and response.text else (
            "I did not receive a clear response from the model. "
            "Could you please try rephrasing your message?"
        )
    except Exception as exc:
        # Keep the chat alive even if the API call fails, and surface a helpful message.
        assistant_text = (
            "I ran into a problem while contacting the Gemini API, "
            "so I cannot generate a dynamic reply right now.\n\n"
            f"Technical details: {exc}"
        )

    st.session_state.messages.append({"role": "assistant", "content": assistant_text})


def main() -> None:
    """
    Entry point for the Streamlit app.
    """
    st.set_page_config(
        page_title="TalentScout AI - Hiring Assistant",
        layout="centered",
    )

    st.title("TalentScout AI – Hiring Assistant")
    st.caption(
        "An interactive assistant to help evaluate AI/ML Intern candidates."
    )

    init_session_state()
    model = configure_gemini()

    # Sidebar: candidate information collection
    with st.sidebar:
        st.header("Candidate Information")
        st.markdown(
            "Please provide your details. These help tailor the interview questions."
        )
        with st.form("candidate_form", clear_on_submit=False):
            name = st.text_input("Full Name", value=st.session_state.user_profile["name"])
            email = st.text_input("Email", value=st.session_state.user_profile["email"])
            phone = st.text_input("Phone", value=st.session_state.user_profile["phone"])
            experience = st.text_input(
                "Experience (e.g. '6 months', '1 year')",
                value=st.session_state.user_profile["experience"],
            )
            tech_stack = st.text_area(
                "Tech Stack (languages, tools, ML libraries, etc.)",
                value=st.session_state.user_profile["tech_stack"],
                height=100,
            )

            submitted = st.form_submit_button("Save Profile")

        if submitted:
            st.session_state.user_profile.update(
                {
                    "name": name.strip(),
                    "email": email.strip(),
                    "phone": phone.strip(),
                    "experience": experience.strip(),
                    "tech_stack": tech_stack.strip(),
                }
            )
            # Force new question generation once a valid tech stack is available.
            st.session_state.questions_generated = False
            st.success("Profile saved. You can now proceed with the interview.")

    # Greet the user when they arrive.
    if not st.session_state.messages:
        greeting = (
            "Hello, I am TalentScout AI, your AI/ML Intern hiring assistant.\n\n"
            "Start by filling in your details in the sidebar. Once your tech stack "
            "is provided, I will generate tailored technical interview questions for you. "
            "You can chat with me here, and type 'exit' at any time to end the session."
        )
        st.session_state.messages.append({"role": "assistant", "content": greeting})

    # If profile is complete and we have not yet generated interview questions, do it once.
    if profile_complete() and not st.session_state.questions_generated:
        questions_text = generate_interview_questions(model)
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Here are some tailored technical interview questions for you:\n\n"
                + questions_text,
            }
        )
        st.session_state.questions_generated = True

    # Display chat history.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if st.session_state.chat_ended:
        st.info("The interview session has ended. Refresh the page to start a new session.")
        return

    # Require profile completion before allowing further chat.
    if not profile_complete():
        st.info("Please complete all fields in the candidate information form to begin the interview.")
        return

    # Chat input from the user.
    user_input = st.chat_input("Type your response or questions here (or 'exit' to finish):")

    if user_input:
        stripped = user_input.strip()
        if stripped.lower() == "exit":
            # Mark chat as ended and append a final assistant message.
            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": stripped,
                }
            )
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "Thank you for participating in this interview session. "
                        "We will review your responses and get back to you by email. "
                        "You may close this window now."
                    ),
                }
            )
            st.session_state.chat_ended = True
        else:
            handle_user_message(model, stripped)


if __name__ == "__main__":
    main()

