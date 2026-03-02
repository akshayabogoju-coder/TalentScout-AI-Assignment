## TalentScout AI – Hiring Assistant (AI/ML Intern)

TalentScout AI is a Streamlit-based hiring assistant for **AI/ML Intern** evaluations.  
It uses **Google Gemini** to generate tailored **technical interview questions** and to conduct a short, chat-based interview with candidates.

The app:

- **Collects candidate details**: Name, Email, Phone, Experience, and Tech Stack.
- **Automatically generates 3–5 technical questions** once a tech stack is provided.
- **Maintains chat history** using Streamlit session state.
- **Handles an `exit` command** to gracefully end the interview session.

---

### 1. Project Structure

- **`app.py`**: Streamlit application and Gemini-powered chatbot logic.
- **`requirements.txt`**: Python dependencies needed to run the app.
- **`README.md`**: Project overview, setup instructions, and prompt engineering notes.

---

### 2. Prerequisites

- **Python**: 3.9 or later is recommended.
- **Google API Key** for Gemini:
  - You need an API key from Google AI Studio (Gemini).
  - The key is used via the `google-generativeai` Python SDK.

---

### 3. Installation and Setup

#### 3.1. Clone / Open the Project

Place the project in a directory, for example:

```bash
d:\TalentScout_AI
```

Move into the project directory:

```bash
cd d:\TalentScout_AI
```

#### 3.2. Create and Activate a Virtual Environment (Recommended)

On Windows (PowerShell):

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

#### 3.3. Install Dependencies

Install the required packages:

```bash
pip install -r requirements.txt
```

---

### 4. Configure Environment Variables

The app expects a **`.env` file** in the project root containing your Google API key:

1. Create a file named `.env` in `d:\TalentScout_AI`.
2. Add the following line, replacing the placeholder with your own key:

```bash
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

The app uses **`python-dotenv`** to automatically load this environment variable at runtime.

---

### 5. Running the App

From the project directory (with your virtual environment activated), run:

```bash
streamlit run app.py
```

Your browser should open automatically at `http://localhost:8501` (or similar).

---

### 6. Using the TalentScout AI Assistant

#### 6.1. Candidate Information

1. Open the app in your browser.
2. In the **sidebar**, fill in:
   - **Full Name**
   - **Email**
   - **Phone**
   - **Experience** (e.g., `"6 months"`, `"1 year"`)
   - **Tech Stack** (languages, frameworks, tools, ML libraries)
3. Click **“Save Profile”**.

The assistant uses these details to contextualize questions and responses.

#### 6.2. Automatic Technical Question Generation

- As soon as a valid **tech stack** is saved and the profile is complete, the app:
  - Calls the **Gemini model**.
  - Requests **3–5 tailored, numbered technical questions**.
  - Displays them in the chat as an assistant message.

These questions focus on:

- AI/ML fundamentals  
- Coding and practical problem-solving  
- Tools and libraries relevant to the candidate’s stack  

#### 6.3. Chat Interaction and Exit Command

- The assistant greets the user and explains how to get started.
- Once the profile is complete, you may:
  - Answer the generated questions,
  - Ask for clarifications,
  - Request follow-up questions, etc.
- Type **`exit`** (case-insensitive) in the chat input to:
  - Mark the session as ended,
  - Receive a closing message,
  - Disable further inputs until the page is refreshed.

All messages are stored in **`st.session_state.messages`**, so the entire chat history is visible throughout the session.

---

### 7. Prompt Engineering and Design Choices

This project uses prompt engineering to make Gemini behave like a focused **AI/ML Hiring Assistant** rather than a general-purpose chatbot.

- **System Prompt (`SYSTEM_PROMPT`)**:
  - Clearly defines the assistant’s **role**: “TalentScout AI, a friendly but rigorous hiring assistant.”
  - Emphasizes:
    - Professional, encouraging tone.
    - Focus on AI/ML fundamentals, coding, and practical problem-solving.
    - Adapting question difficulty and content to the candidate’s experience and tech stack.
    - Avoiding full solutions by default and favoring hints and follow-up questions.

- **Profile Context**:
  - The candidate’s **Name, Email, Phone, Experience, and Tech Stack** are embedded into each prompt sent to Gemini.
  - This acts as a **context window** for the model, aligning its outputs with the candidate’s background.

- **Question Generation Prompt**:
  - A dedicated prompt is used to generate **only** questions, not answers.
  - It specifies:
    - “Generate 3 to 5 well-structured technical interview questions…”
    - “Reflect the listed tech stack…”
    - “Do NOT include answers or explanations.”
  - This keeps outputs constrained and predictable for assessment.

- **Conversation Prompt**:
  - For normal chat turns, the app builds a string including:
    - The fixed system instructions.
    - The candidate profile summary.
    - The last few user/assistant exchanges (chat history).
    - The latest user message.
  - This provides **short-term memory** without requiring long-lived server state.

By keeping prompts explicit, structured, and role-focused, the assistant behaves reliably as an AI/ML interviewer rather than drifting into unrelated topics.

---

### 8. Code Organization and Cleanliness

Key design decisions in `app.py`:

- **Configuration and Setup**:
  - `load_api_key()` and `configure_gemini()` isolate environment loading and model configuration.
  - Fail-fast behavior with `st.error()` + `st.stop()` if the API key is missing.

- **State Management**:
  - `init_session_state()` centralizes initialization of:
    - `messages` (chat history),
    - `user_profile` (candidate details),
    - `questions_generated` (to avoid regenerating on every rerun),
    - `chat_ended` (to honor the `exit` command).

- **Profile Handling**:
  - `profile_complete()` ensures all required fields are filled before enabling the main interview flow.
  - `build_profile_summary()` formats the profile for prompt injection.

- **Model Interaction**:
  - `generate_interview_questions()` handles the one-off creation of 3–5 tailored questions.
  - `build_conversation_prompt()` and `handle_user_message()` encapsulate prompt building and response handling for free-form chat.

- **UI Flow**:
  - Sidebar for profile capture.
  - Main area for:
    - Greeting and instructions,
    - Displaying chat history,
    - Chat input (with `exit` support).

Comments are included only where they add intent or clarify design choices, keeping the code clean and readable.

---

### 9. Extending the Project

Some ideas for future enhancements:

- **Scoring and Feedback**:
  - Add simple rubrics or checklists per question.
  - Capture evaluator notes alongside candidate responses.

- **Multi-Round Interviews**:
  - Separate rounds (e.g., fundamentals, coding, systems) with different prompt presets.

- **Persistence**:
  - Save interview transcripts and profiles to a database (e.g., SQLite, PostgreSQL, or a cloud datastore).

- **Dashboard for Recruiters**:
  - A separate Streamlit page for reviewing completed interviews and comparing candidates.

These can all be built on top of the existing structure with minimal refactoring.

