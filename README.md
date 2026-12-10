# Garland AI Assistant Starter Kit — US$49 one-off

By Joel Garland — Garland AI

A small, original personal-AI-assistant starter template, inspired by
the idea of a helpful assistant. **It is NOT a copy or clone of Margot,
Muse, or any Meta product**, and it is not affiliated with Meta.

## What you get

- `assistant.py` — a small Python CLI assistant (standard library only)
- `PERSONA.md` — editable persona template
- `MEMORY.md` — editable template for durable facts/preferences
- `config.example.json` — example settings, no real keys

## Setup in 5 steps

1. **Install Python 3.9+** from https://www.python.org/downloads/
   (tick "Add Python to PATH" on Windows).
2. **Unzip this kit** into a folder on your computer.
3. **Try demo mode first** — no key needed:
   ```
   python3 assistant.py
   ```
   Type `hello`, ask it to help plan your day, then `/quit` to stop.
4. **Edit it to make it yours** — open `PERSONA.md` and `MEMORY.md`
   in any text editor and change the name, vibe, and facts.
   Copy `config.example.json` to `config.json` if you want to
   change the model name or temperature.
5. **Switch on live mode (optional)** — get your own API key from
   OpenAI or Anthropic, then set it for that session only:
   ```
   export OPENAI_API_KEY="sk-..."
   # or
   export ANTHROPIC_API_KEY="sk-ant-..."
   python3 assistant.py
   ```
   On Windows (PowerShell): `$env:OPENAI_API_KEY="sk-..."`

## Commands (inside the chat)

- `/help` — show commands
- `/clear` — clear the in-session history
- `/quit` — stop

## How it works

- It reads `PERSONA.md` and `MEMORY.md` at startup and uses them
  to shape its answers.
- Conversation history is kept in memory for that session only —
  nothing is saved to disk.
- With a key set, it calls your provider's chat API with your key.
  Without a key, it runs in demo / offline mode with canned replies.

## Limits — please read

- **Demo only / starter template.** Not a finished product, and not
  a replacement for a real assistant service.
- **You need your own API key for live answers.** API costs are
  yours and depend on your provider and usage — check their pricing
  before you use it a lot.
- **Keep your key secret.** Never paste it into a chat, email, or
  a shared file. Never commit it to GitHub.
- **No guarantee.** Answers can be wrong. Check anything important,
  especially health, money, or legal matters, with a professional.
- **It does not** send files, ask for passwords, make purchases,
  move money, or access your email, calendar, or accounts.
- **Do not put passwords, card details, or government IDs** in
  `MEMORY.md` or `PERSONA.md`.

## Price

US$49 one-off for this starter kit, for your own use.
