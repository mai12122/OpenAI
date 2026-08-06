# Configurable Text Assistant — Lab 2

Practical AI for Software Engineering · Week 2 · Lab 2

A command-line assistant built on the Chat Completions API. Its persona,
temperature, output length, and streaming behaviour are all configurable, and
it handles API failures gracefully instead of crashing.

> This is a **reference implementation**. If you are a student, your task is to
> build the equivalent yourself starting from your Lab 1 AskBot — use this only
> the way your instructor tells you to.

## Project layout

```
askbot/
├── main.py            # CLI, input/output loop, interactive commands
├── llm.py             # LLM service wrapper (errors, retries, usage)
├── config.py          # defaults + personas
├── requirements.txt   # dependencies
├── .env.example       # template for your key (copy to .env)
├── .gitignore         # ignores .env, .venv, __pycache__
└── README.md          # this file
```

The flow of control is a straight line:
`main.py → conversation logic → LLM service (llm.py) → OpenAI API`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate           # Windows

pip install -r requirements.txt

cp .env.example .env               # then edit .env and add your real key
```

Set the model name in `config.py` (`DEFAULT_MODEL`) to whatever your course
environment provides, or export `OPENAI_MODEL`.

## Running

```bash
python main.py
python main.py --persona tutor
python main.py --persona reviewer --temperature 0.2
python main.py --persona tutor --temperature 0.4 --max-tokens 500 --stream
```

### Flags

| Flag            | Default | Description                          |
| --------------- | ------- | ------------------------------------ |
| `--persona`     | default | tutor · reviewer · interviewer       |
| `--temperature` | 0.7     | 0.0 (focused) → 2.0 (varied)         |
| `--max-tokens`  | 500     | maximum length of the reply          |
| `--model`       | YOUR_MODEL | override the model name           |
| `--stream`      | off     | show the reply progressively         |

### Interactive commands

```
/help        /persona <name>     /temperature <value>
/tokens <n>  /usage              /clear            /quit
/save <file> /load <file>
```

## How the requirements map to the code

| Req | Where |
| --- | ----- |
| R1  API integration   | `llm.py` → `LLMService.ask` / `stream` |
| R2  Persona           | `config.py` personas + `--persona`     |
| R3  Temperature       | `--temperature`, `/temperature`        |
| R4  Output limit      | `--max-tokens`, `/tokens`              |
| R5  Conversation memory | `main.py` → `Session.messages`       |
| R6  Error handling    | `llm.py` error classes + friendly messages |
| R7  Token tracking    | `llm.py` → `Usage`, printed each turn  |
| R8  Streaming         | `llm.py` → `stream`, `--stream`        |
| R9  Security          | `.env` + `.gitignore`, no key in source |
| R10 Documentation     | this README                            |

## Stretch goals (optional)

Finished early, or want more of a challenge? Pick one of these. Each pushes past
what Lab 1 covered and touches a different part of the design.

### S1 — Handle "context too long" as its own error

**Goal:** teach the assistant to recognise when a request is too large for the
model and tell the user what to do about it, instead of showing a generic error.

**Why it matters:** not every failure is the same. A too long request will fail
again no matter how many times you retry, so it is a terminal error, and the
user needs a different message from "the service is busy".

**What to build:**

1. In `llm.py`, add a `ContextLengthError` (a terminal error, like `InvalidRequestError`) with a `user_message` that suggests clearing history or lowering `--max-tokens`.
2. Extend `_classify_error()` so a context length failure maps to it. Match on the class name and on message text such as "context length" or "maximum context".
3. Make sure the retry loop treats it as terminal, so it is never retried.
4. In `main.py`, when this error is raised, roll back the unanswered user message the same way other errors do.

**Done when:** sending a very long prompt (paste a large block of text, or set a
tiny model context) prints your friendly message once, with no retries, and the
conversation history stays clean.

### S2 — Save and restore a conversation

**Goal:** add `/save <file>` and `/load <file>` commands so a chat can be kept
between runs.

**Why it matters:** the conversation is just data, a list of role and content
messages. Once you see that, persisting it is a small step, and it makes the
memory idea from R5 concrete.

**What to build:**

1. In `main.py`, add `/save <file>` that writes `self.messages` to a JSON file.
2. Add `/load <file>` that reads the JSON back into `self.messages`, replacing the current history.
3. Validate the loaded file: it should be a list of dicts that each have a `role` and `content`. On a bad file, print a friendly message and keep the current conversation.
4. Update `/help` and the README command list to include the two new commands.

**Done when:** you can hold a short chat, run `/save chat.json`, quit, start a
fresh session, run `/load chat.json`, and the assistant answers the next
question with the earlier context in mind.

Add a short note in `NOTES.md` about which stretch goal you did and what you
learned from it.
## Reflection questions

_Answer these here as part of your submission._
1. **What happens when temperature is changed from 0.2 to 1.0?**
   - **Deterministic vs. Creative Output:** The temperature parameter scales the logits before the softmax function is applied during token generation.
   - **At 0.2:** The model's behavior is highly deterministic and predictable. It almost always chooses the highest-probability tokens, making it ideal for factual queries, explanations, and code generation where correctness and structure are crucial.
   - **At 1.0:** The model's behavior is much more creative and diverse. It samples from a broader distribution of tokens, which increases the likelihood of varied, unexpected, or creative phrasing. However, it also increases the chance of hallucinations, rambling, or logical contradictions.

2. **Why should an application not retry every API error?**
   - **Transient vs. Terminal Errors:** Retrying is only useful for *transient* errors (which may resolve on their own after a brief period). Retrying *terminal* errors is wasteful and can cause performance issues.
   - **Terminal Errors (Do NOT retry):**
     - **Authentication & Configuration Errors:** Invalid API keys or lack of quota (`credit_balance_exhausted` / `insufficient_quota`). No amount of retrying will fix this until billing is updated or the key is corrected.
     - **Client/Validation Errors:** Invalid request parameters, unsupported model names (such as the default `YOUR_MODEL` placeholder), or exceeding the model's context window. Retrying the exact same request will result in the exact same failure.
   - **Transient Errors (Do retry with backoff):**
     - **Network Timeouts:** Temporary connectivity issues.
     - **Server Errors (5xx):** Temporary server crashes or overloads.
     - **Rate Limits (429):** If we hit the rate limits, retrying using exponential backoff + jitter allows requests to succeed once the rate window resets.
   - **Consequences of retrying everything:** It increases user latency, consumes unnecessary computing resources, wastes network bandwidth, and can exacerbate server-side congestion, potentially leading to the client being throttled or blocked.

3. **Why should the API key not be stored directly in the source code?**
   - **Security Risk & Leakage:** Hardcoded API keys are easily exposed if the source code is pushed to a shared or public repository (like GitHub). Automated bots constantly scan repositories for keys to hijack credits.
   - **Access Control & Key Rotation:** When keys are hardcoded, changing or rotating them requires modifying the source code and redeploying the application. Externalizing keys to environment variables (e.g. `.env`) allows for zero-downtime updates.
   - **Environment Separation:** A production environment should use different keys and permissions than a development or staging environment. Using environment variables allows the exact same code to run across environments with different configurations.

4. **Why does conversation history increase token usage?**
   - **Stateless API Design:** LLM APIs (like OpenAI's Chat Completions) are completely stateless; they do not remember any prior requests or turns in a conversation.
   - **Accumulating Context:** To maintain the illusion of memory, the application must bundle and re-send the entire conversation history (all previous user messages and assistant responses) as context with every single new prompt.
   - **Linear/Quadratic Token Growth:** As the chat session grows longer, the payload size increases with every turn. Because billing is determined by the total tokens processed (input + output), longer conversations consume exponentially more tokens and increase costs.

5. **What is the main advantage of streaming?**
   - **Reduced Time to First Token (TTFT):** Streaming allows the user to see the response chunks as they are generated in real-time, rather than waiting for the entire block of text to be generated (which can take several seconds).
   - **Improved User Experience (UX):** It makes the application feel fast, highly responsive, and interactive, keeping the user engaged instead of staring at a loading spinner.

6. **If 10,000 users use your application, what engineering problems might appear?**
   - **API Rate Limits (TPM/RPM):** Exceeding the API provider's limits on Requests Per Minute (RPM) and Tokens Per Minute (TPM). This would require load balancing across multiple API keys/endpoints or moving to provisioned throughput.
   - **State Management & Memory Exhaustion:** Storing the chat history of 10,000 concurrent sessions in-memory on a single server would crash the application. A centralized, fast storage layer (like Redis or a database) is required.
   - **Cost Management:** API usage costs would scale rapidly. Mitigations like response caching (caching common queries), token quotas/throttling per user, and aggressive history-truncation strategies would be necessary.
   - **Concurrency & Stream Management:** Streaming via Server-Sent Events (SSE) to thousands of concurrent users requires highly efficient, asynchronous backend servers (e.g., using ASGI servers and frameworks like FastAPI or Node.js) to manage long-lived connections without exhausting thread pools.

