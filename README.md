# FitBot — Beginner Fitness & Workout Planner Chatbot

A small student-level Streamlit chatbot. It uses Gemini for open-ended fitness conversation and includes two simple, visible AI-agent demonstrations written in Python.

## Features
- Streamlit chat interface and in-session conversation history
- Fitness profile: goal, experience, training location, days per week and equipment
- Gemini-powered responses
- **Simple Reflex Agent:** condition-action rules for greetings, warm-up and cool-down questions
- **Goal-Based Agent:** selects a workout direction using the user's selected fitness goal/profile
- Automatic retry for temporary Gemini 503/429/504 errors
- Basic offline response if Gemini is unavailable or no API key is configured
- Clear conversation button

## Windows setup (recommended: local .env file)

1. Open PowerShell in this project folder.
2. Create and activate the virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install packages:

```powershell
python -m pip install -r requirements.txt
```

4. Create your private `.env` file by copying the example:

```powershell
Copy-Item .env.example .env
notepad .env
```

5. In Notepad, replace `YOUR_NEW_API_KEY` with a **newly generated** Gemini API key. Keep the model line as `GEMINI_MODEL=gemini-2.5-flash`. Save and close Notepad.

6. Start FitBot:

```powershell
python -m streamlit run app.py
```

The app reads `.env` automatically on every start. You do not need to run `setx` or manually set `$env:` each time. Do not type the PowerShell continuation prompt `>>`; it is displayed by PowerShell when a quote or command is incomplete.

## Alternative: Windows environment variable

You may set `GEMINI_API_KEY` in Windows environment variables instead of `.env`. Open a new terminal after changing a Windows environment variable.

## Why use .venv?

A virtual environment keeps this project's Python packages separate from other Python projects. It does not store API keys; `.env` stores the local key separately.

## How to explain the AI concepts in viva

- **Simple Reflex Agent:** `reflex_agent()` checks the current message against simple rules and returns a fixed response for selected greetings/warm-up/cool-down questions. It reacts to the current input.
- **Goal-Based Agent:** `goal_based_agent()` uses the selected fitness goal and profile to choose the direction of the workout recommendation.
- **Gemini API:** handles broader natural-language questions that are not answered by the simple reflex rules.

This project does **not** implement Model-Based, Utility-Based or Learning-Based Agents, BFS, DFS, UCS, A*, Minimax, Alpha-Beta Pruning or Genetic Algorithms. Do not claim these in the presentation unless you add and test them.

## Troubleshooting
- If `GEMINI_API_KEY` is missing, check that `.env` exists beside `app.py`, contains `GEMINI_API_KEY=...`, and has no extra quotes or line breaks in the key.
- If PowerShell shows `>>`, press `Ctrl+C` to cancel the incomplete command.
- 503/504 means Gemini is temporarily unavailable/busy. FitBot retries automatically, then provides a basic offline response. No code can guarantee Google's service availability.
- 429 may mean rate limit/quota. Wait or check your Google AI Studio quota.
- Invalid key: revoke the exposed key and create a new one in Google AI Studio.

## Security
Never upload `.env` to GitHub or share its contents. `.env` is included in `.gitignore`.
The API key previously shared in chat should be revoked. Use a newly generated key.
This is an educational fitness assistant, not a medical service.
