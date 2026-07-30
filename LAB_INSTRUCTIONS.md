# Lab Instructions Extracted

PRACTICAL AI FOR SOFTWARE ENGINEERING

Week 1 · Session 1 — Hands-On Lab

Build “AskBot”: a working LLM-powered command-line tool

Format: 3-hour lab · individual · bring a laptop.  Assessment: Lab 0 (submit your repo at the end).

The idea: no long lecture. You write and run code from minute one, and leave with a real tool you built. Concepts (tokens, context, temperature, statelessness) are introduced in 5-minute bursts exactly when the code needs them.

What you will build

A CLI chatbot that: (1) answers a single prompt, (2) holds a conversation with memory, (3) takes a persona + temperature from the command line, (4) survives real-world API errors and tracks token usage, and (5) — if you’re fast — streams output and summarises a file.

Learning goals

Call a real LLM through an OpenAI-compatible API from your own code.

Understand messages/roles and why a chat needs you to resend history (statelessness).

Control behaviour with a system prompt and temperature.

Write production-minded code: error handling, retries, and token/cost tracking.

PART 0   Setup & smoke test      ·  20 min

Get a working project and confirm you can reach a model before writing any logic.

Pick a provider. For class we use Groq — free, no credit card, fast, and OpenAI-compatible. (OpenAI or a local Ollama model also work; see .env.example.)

# 1) Get a free key: https://console.groq.com  ->  API Keys  ->  Create

 

# 2) In your project folder:

python -m venv venv

source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

 

# 3) Configure your key

cp .env.example .env              # then paste your key into .env

 

# 4) Smoke test — one-shot question:

python askbot.py --once "Say hello in one short sentence."

✓  Done when

Running the smoke-test command prints a sentence from the model. If not, fix setup now — the rest of the lab builds on it.

⚠  Guardrail

Your API key is a secret. It lives only in .env (already in .gitignore). Never hard-code it or commit it.

PART 1   Your first completion      ·  25 min

Open askbot.py and implement ask_once(prompt) (marked TODO 1a/1b).

Call client.chat.completions.create(...) with the model and a single user message.

Return response.choices[0].message.content.

Concept burst (5 min): messages & roles — a call is a list of {role, content} dicts. Right now you send one user turn and get one reply.

✓  Done when

`python askbot.py --once "…"` returns a real answer via your ask_once().

PART 2   Make it remember — interactive REPL      ·  30 min

Implement chat_loop(system_prompt, temperature) (TODO 2a/2b): a loop that reads input, sends the growing conversation, and prints replies.

Start history with a single system message.

Each turn: append the user message, send the full history, then append the assistant reply.

Exit on quit / exit.

Prove statelessness (do this)

First, DON’T append history — send only the latest message each turn. Tell the bot your name, then ask what it is. It fails. Now append history and repeat — it works. That failure is the whole point: the model remembers nothing; your code is the memory.

✓  Done when

The bot correctly answers a follow-up that depends on something you said two turns earlier.

PART 3   Persona & temperature from the CLI      ·  25 min

The argument parser is already wired. Run the tool with different flags and observe behaviour — this is temperature and the system prompt in action.

python askbot.py --persona "You are a terse senior code reviewer." --temp 0.2

python askbot.py --persona "You are an enthusiastic hype-man."       --temp 1.3

Ask the same question to both. Note how persona changes tone and temperature changes variability.

Run the --temp 0.2 bot 3× with the same prompt; then the --temp 1.3 bot 3×. Which is repeatable?

Concept burst (5 min): temperature = randomness. Low for anything you need reliable or testable; high for brainstorming.

✓  Done when

You can explain, from your own output, what --persona and --temp each changed.



Break — 10 minutes

Parts 4–5 are the meat of the lab.

PART 4   Make it production-ready      ·  30 min

A demo that crashes on the first rate-limit isn’t a tool. Harden the loop.

Wrap the API call in try/except for RateLimitError and APIError; print a friendly message instead of a traceback.

Add a retry with exponential backoff (e.g., wait 1s, 2s, 4s) for transient failures.

Track token usage: add response.usage.total_tokens to a running total and print it.

Concept burst (5 min): tokens are the unit of cost and the context-window limit. Tracking usage is how real teams watch spend.

Deliberately break it

Set your temperature flag to 3.0 (out of range) and observe the error your handler catches. Then paste a very long block of text and watch token counts climb toward the context limit.

✓  Done when

The bot keeps running after an API error, and you can print total tokens used this session.

PART 5   Stretch goals (pick any)      ·  remaining

For students who finish early. Each is self-contained; do them in any order.

Streaming: pass stream=True and print tokens as they arrive (typewriter effect).

Slash commands: add /reset (clear history), /tokens (show usage), /summarize <file> (read a text file and summarise it).

Guardrail: truncate the file to fit the context window; explain your chosen limit in a comment.

Provider swap: change only .env to point at a different provider/model and confirm your code is unchanged.

A full reference implementation of Parts 1–5 is in askbot_solution.py (instructor copy).

Submission (Lab 0)

Before you leave, push your repository (without .env) and submit the link. It should contain:

Your working askbot.py (Parts 1–4 complete).

.env.example, requirements.txt, .gitignore, and a short README with run instructions.

A one-paragraph NOTES.md: what you observed about statelessness, temperature, and tokens.

Grading (10 pts)

Runs & answers (3) · conversation memory works (2) · persona/temperature via CLI (2) · error handling + token meter (2) · notes/observations (1). Stretch goals = up to +2 bonus.



Instructor notes

Run-of-show (3 hours)

Setup 20 · Part 1 25 · Part 2 30 · Part 3 25 · break 10 · Part 4 30 · Part 5 + submit 40. Keep every concept burst to ~5 minutes and tie it to the code students just wrote.

Common blockers & fixes

“No module named openai” — venv not activated; re-activate and re-install.

401 / auth error — key not in .env, wrong variable name, or load_dotenv() not called.

Bot forgets everything — student isn’t appending to history, or rebuilds the list each turn.

Rate-limited on free tier — expected; it motivates Part 4’s retry/backoff perfectly.

Provider setup

Have every student create a free Groq key before class if possible (saves ~10 min). Fallback: a shared classroom key, or local Ollama for offline rooms. The code is identical across providers — only .env changes.

