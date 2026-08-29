# Digital Twin

A Gradio-based AI chat interface that acts as your digital twin — answering questions about your experience, skills, and projects using context files you provide.

## Features

- **Profile Page** — Full-page profile with photo, name, social links (LinkedIn, GitHub), tagline, and description
- **Floating Chat** — Side-panel chat with sticky positioning, stays visible while scrolling
- **Context-Based AI** — Answers questions using your PDF, TXT, or MD files
- **OpenAI Function Calling** — AI decides when to use tools based on conversation
- **Contact Notification** — When someone says "get in touch", sends Pushover notification with their email/phone
- **Unknown Question Alert** — When AI can't answer, sends email to you via Resend
- **LLM as Judge** — Checks responses for offensive/inappropriate content before showing to user
- **Example Chips** — Clickable prompt suggestions in the profile section

## Setup

```bash
uv sync
cp .env.example .env
```

Edit `.env` and set your keys:

```env
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
CONTEXT_DIR=static
PUSHOVER_USER=your-pushover-user-key
PUSHOVER_TOKEN=your-pushover-app-token
RESEND_API_KEY=your-resend-api-key
SWATI_EMAIL=your-email@gmail.com
```

### Getting API Keys

| Service | Purpose | Get Key |
|---------|---------|---------|
| OpenAI | AI responses | [platform.openai.com](https://platform.openai.com) |
| Pushover | Push notifications | [pushover.net](https://pushover.net) |
| Resend | Email alerts | [resend.com](https://resend.com) |

## Context Files

Add your source files to the `static/` folder:

- `.pdf`
- `.txt`
- `.md`

The app loads all supported files from `static/` at startup. Restart after adding or updating files.

## Run

```bash
uv run digital-twin
# or
uv run python -m digital_twin
```

Open the local URL printed in the terminal (typically http://127.0.0.1:7860).

## Project Structure

```
digital-twin/
├── src/digital_twin/
│   ├── main.py          # Gradio UI and chat logic
│   ├── tools.py         # OpenAI tools (Pushover, Resend)
│   ├── config.py        # Environment variables
│   └── context.py       # Context file loader
├── static/              # Your context files (PDF, TXT, MD)
├── .env.example         # Environment template
├── pyproject.toml       # Project dependencies
└── README.md
```

## How It Works

1. User sends a message
2. OpenAI receives the message + available tools
3. AI decides: answer directly OR use a tool
4. If tool needed → executes it → returns result
5. LLM as Judge checks response for offensive content
6. Safe response displayed to user

## Tools

| Tool | Trigger | Action |
|------|---------|--------|
| `send_contact_notification` | "get in touch", "contact", "hire" | Sends Pushover notification with visitor's email/phone |
| `notify_swati_unknown_question` | AI can't answer from context | Sends email via Resend with the unanswered question |
