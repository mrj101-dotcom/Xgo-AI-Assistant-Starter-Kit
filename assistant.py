#!/usr/bin/env python3
"""
Garland AI Assistant Starter Kit
---------------------------------
A small, original personal-AI-assistant starter template, inspired by
the idea of a helpful assistant -- NOT a copy or clone of Margot, Muse,
or any Meta product.

What it does
- Reads an editable persona (PERSONA.md) and durable facts (MEMORY.md).
- Keeps a short conversation history for the current session only.
- If the buyer sets OPENAI_API_KEY or ANTHROPIC_API_KEY, it calls that
  provider's chat API with their own key (their account, their costs).
- Otherwise it runs in demo / offline mode with canned helpful replies,
  so it can be tried without a key and without spending anything.

What it does NOT do
- No sending files, no passwords, no real money, no trading.
- No access to the buyer's email, calendar, or accounts.
- It is a starter template. The buyer is responsible for their API
  costs, their API key safety, and for checking any answer it gives.

Requirements: Python 3.9+ and the standard library only.
No external packages are required.

Run it:
    python3 assistant.py

Set a key first (optional, for live mode):
    export OPENAI_API_KEY="sk-..."
    # or
    export ANTHROPIC_API_KEY="sk-ant-..."

Edit PERSONA.md and MEMORY.md to make it yours. See README.md.
"""

import json
import os
import sys
import urllib.error
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def read_text_file(name, default=""):
    """Read a small text file next to this script, or return a default."""
    path = os.path.join(BASE_DIR, name)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return default


def load_config():
    """Load config.json if present, otherwise use config.example.json
    values as safe defaults. Never load a real API key from a file."""
    defaults = {
        "assistant_name": "My Assistant",
        "openai_model": "gpt-4o-mini",
        "anthropic_model": "claude-3-5-haiku-latest",
        "temperature": 0.7,
        "max_history_messages": 10,
    }
    for name in ("config.json", "config.example.json"):
        path = os.path.join(BASE_DIR, name)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    defaults.update(data)
                break
            except (json.JSONDecodeError, OSError):
                pass
    # Safety: never let a config file carry a real key into the code.
    defaults.pop("openai_api_key", None)
    defaults.pop("anthropic_api_key", None)
    defaults.pop("api_key", None)
    return defaults


def build_system_prompt(persona, memory, assistant_name):
    """Build the system prompt from the buyer's own persona/memory."""
    parts = [
        "You are %s, a helpful personal assistant." % assistant_name,
        "Be warm, direct, and concise. Say when you do not know something.",
        "Do not ask for passwords, card details, or government IDs.",
        "Do not make purchases, move money, or send messages for the user.",
    ]
    if persona:
        parts.append("Your persona:\n" + persona)
    if memory:
        parts.append("Things to remember about the user:\n" + memory)
    return "\n\n".join(parts)


def demo_reply(user_text, assistant_name):
    """Canned helpful replies for offline / demo mode (no API key)."""
    text = user_text.lower().strip()

    if not text:
        return "I didn't catch that — could you say it again?"
    if any(w in text for w in ("hello", "hi", "hey", "good morning", "good afternoon")):
        return (
            "Hello! I'm %s, running in demo mode — no API key is set, "
            "so I'm using built-in replies. Try asking me to help plan "
            "your day, draft a short message, or make a list."
            % assistant_name
        )
    if "help" in text or "what can you do" in text:
        return (
            "In demo mode I can: chat, help you plan, draft short messages, "
            "make simple lists, and explain things. Set OPENAI_API_KEY or "
            "ANTHROPIC_API_KEY to switch on live answers from your own "
            "provider account. Type /quit to stop, /clear to clear history."
        )
    if "plan" in text or "today" in text or "schedule" in text:
        return (
            "Let's plan it simply: 1) the one thing that matters most today, "
            "2) two smaller jobs, 3) one break. Tell me the most important "
            "thing and I'll help you order the rest."
        )
    if "list" in text:
        return (
            "Here's a starter list format you can use:\n"
            "- [ ] Most important\n- [ ] Next\n- [ ] Nice to have\n"
            "Tell me the items and I'll tidy them into that list."
        )
    if "thank" in text:
        return "You're welcome — happy to help."
    if "bye" in text or "goodbye" in text:
        return "Goodbye for now — type /quit when you're ready to stop."
    return (
        "Demo mode: I don't have a live AI connection, so I can't give a "
        "full answer to that yet. Set an API key (see README.md) for live "
        "answers, or ask me to help plan, draft, or list something."
    )


def call_openai(messages, config):
    """Call OpenAI's chat API with the buyer's own key. Returns text."""
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    payload = {
        "model": config.get("openai_model", "gpt-4o-mini"),
        "temperature": float(config.get("temperature", 0.7)),
        "messages": messages,
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError) as e:
        return "[Live mode error: could not reach OpenAI (%s). Check your key and connection, or remove the key to return to demo mode.]" % e


def call_anthropic(messages, config):
    """Call Anthropic's messages API with the buyer's own key. Returns text."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return None
    # Anthropic expects a system prompt separate from the messages.
    system = messages[0]["content"] if messages and messages[0]["role"] == "system" else ""
    chat_messages = [m for m in messages if m["role"] != "system"]
    payload = {
        "model": config.get("anthropic_model", "claude-3-5-haiku-latest"),
        "max_tokens": 1024,
        "temperature": float(config.get("temperature", 0.7)),
        "system": system,
        "messages": chat_messages,
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        blocks = data.get("content", [])
        return "".join(b.get("text", "") for b in blocks).strip() or "[No text returned.]"
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError) as e:
        return "[Live mode error: could not reach Anthropic (%s). Check your key and connection, or remove the key to return to demo mode.]" % e


def get_reply(messages, config, assistant_name):
    """Live mode if a key is set, otherwise demo mode."""
    if os.environ.get("OPENAI_API_KEY"):
        return call_openai(messages, config)
    if os.environ.get("ANTHROPIC_API_KEY"):
        return call_anthropic(messages, config)
    user_text = messages[-1]["content"] if messages else ""
    return demo_reply(user_text, assistant_name)


def main():
    config = load_config()
    assistant_name = config.get("assistant_name", "My Assistant")
    persona = read_text_file("PERSONA.md")
    memory = read_text_file("MEMORY.md")

    live = bool(os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY"))
    mode = "LIVE mode (your own API key)" if live else "DEMO / offline mode (no API key set)"
    print("%s — %s" % (assistant_name, mode))
    print("Type /help for commands, /quit to stop.")
    print()

    system_prompt = build_system_prompt(persona, memory, assistant_name)
    history = []  # in-session only; nothing is saved to disk
    max_history = int(config.get("max_history_messages", 10))

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_text:
            continue
        if user_text in ("/quit", "/exit", "quit"):
            print("%s: Goodbye!" % assistant_name)
            break
        if user_text == "/help":
            print(
                "%s: Commands: /help, /clear (clear history), /quit. "
                "Otherwise just chat. %s"
                % (assistant_name, "Live mode is on." if live else "Demo mode is on — set an API key for live answers.")
            )
            continue
        if user_text == "/clear":
            history = []
            print("%s: History cleared." % assistant_name)
            continue

        history.append({"role": "user", "content": user_text})
        history = history[-max_history:]
        messages = [{"role": "system", "content": system_prompt}] + history
        reply = get_reply(messages, config, assistant_name)
        print("%s: %s\n" % (assistant_name, reply))
        history.append({"role": "assistant", "content": reply})
        history = history[-max_history:]


if __name__ == "__main__":
    main()
