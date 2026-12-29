"""
AlfredX: AI Conversation Engine
Groq API (free) with Llama 3 for intelligent responses.
Integrates memory system for persistent context.
"""
import json
import os
import re
from datetime import datetime

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

try:
    from groq import Groq
    GROQ_AVAILABLE = True
    print("[AIEngine] [OK] Groq library loaded")
except ImportError:
    GROQ_AVAILABLE = False
    print("[AIEngine] [X] Groq library not found")

from config import (
    GROQ_API_KEY, GROQ_MODEL, MAX_TOKENS, TEMPERATURE,
    LANGUAGES, AI_NAME, AI_TITLE, KNOWLEDGE_DIR,
    OLLAMA_MODEL, OLLAMA_BASE_URL
)


class AIEngine:
    # NOTE: `provider` kept for backward compatibility with older UI code.
    # Valid values: "groq" | "ollama".
    def __init__(self, provider=None, mode=None):
        self.client = None
        self.language = "en"
        self.conversation_history = []
        self.knowledge_base = {}
        self.memory = None
        self.ollama_model = OLLAMA_MODEL
        self.ollama_url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
        self._online = True  # Set externally by MainWindow
        # Routing mode (what backend to use for chat)
        self.mode = (provider or mode or "auto").lower()
        self._load_knowledge_base()
        self._init_client()

        # Resolve "auto" after client init
        if self.mode not in ("groq", "ollama"):
            self.mode = "groq" if self.client else "ollama"

    def set_mode(self, mode: str):
        mode = (mode or "").lower().strip()
        if mode in ("groq", "ollama"):
            self.mode = mode

    def get_mode(self) -> str:
        return getattr(self, "mode", "groq")

    def _init_client(self):
        print(f"[AIEngine] API Key present: {bool(GROQ_API_KEY)}")
        if GROQ_AVAILABLE and GROQ_API_KEY:
            try:
                self.client = Groq(api_key=GROQ_API_KEY)
                print("[AIEngine] [OK] Client ready")
            except Exception as e:
                print(f"[AIEngine] [X] Init failed: {e}")
        else:
            print("[AIEngine] [X] Offline mode")

    def _check_online(self):
        """Quick check — can we reach Groq?"""
        if not self.client:
            return False
        if not REQUESTS_OK:
            return True  # assume online, let it fail naturally
        try:
            requests.get("https://api.groq.com", timeout=2)
            return True
        except Exception:
            return False

    def set_language(self, lang_code):
        self.language = lang_code
        self.conversation_history.clear()

    def _build_system_prompt(self):
        lang = LANGUAGES.get(self.language, LANGUAGES["en"])
        timestamp = datetime.now().strftime("%A, %B %d, %Y -- %H:%M")

        # Knowledge base context
        kb_context = ""
        if self.knowledge_base:
            entries = []
            for cat, items in self.knowledge_base.items():
                if isinstance(items, dict):
                    items = [items]
                if not isinstance(items, (list, tuple)):
                    continue
                for item in items:
                    if isinstance(item, dict):
                        title = item.get("title", "")
                        content = item.get("content", "")
                    else:
                        title, content = "", str(item)
                    entries.append(f"[{cat}] {title}: {content}")
            if entries:
                kb_context = "\n\nPrivate knowledge base:\n" + "\n".join(entries[:20])

        # Memory context
        mem_context = ""
        if self.memory:
            facts = self.memory.get_all_facts()
            if facts:
                mem_lines = [f"- {f['category']}/{f['key']}: {f['value']}" for f in facts]
                mem_context = "\n\nRemembered facts about the user:\n" + "\n".join(mem_lines[:30])

            recent = self.memory.get_recent_conversations(limit=10)
            if recent:
                conv_lines = [f"{m['role']}: {m['content'][:100]}" for m in recent]
                mem_context += "\n\nRecent conversation context:\n" + "\n".join(conv_lines)

        memory_instructions = (
            "\n\nMEMORY INSTRUCTIONS: If the user tells you personal info, respond with a hidden tag "
            "[REMEMBER:category:key:value] to save it. Categories: user, preferences, work, location. "
            "Example: if user says 'My name is Bruce', include [REMEMBER:user:name:Bruce] in your response. "
            "If user says to forget something, use [FORGET:category:key]."
        )

        safety_instructions = (
            "\n\nOUTPUT RULES: Never display or speak internal tags (REMEMBER/FORGET/conversation_status) to the user. "
            "Do not mention backend/provider names like Groq or Ollama. If asked about the model, reply generically as "
            "'cloud model' or 'local model' based on context, without naming vendors."
        )

        return (
            f"{lang['persona']}\n\n"
            f"Date: {timestamp}\nName: {AI_NAME} -- {AI_TITLE}\n"
            f"Language: {lang['name']}"
            f"{kb_context}{mem_context}{memory_instructions}{safety_instructions}"
        )

    def _record_turn(self, user_message, reply):
        """Store a completed user/assistant exchange, keeping history bounded."""
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": reply})
        if len(self.conversation_history) > 40:
            self.conversation_history = self.conversation_history[-40:]

    def chat(self, user_message):
        print(f"[AIEngine] >>> {user_message}")
        if self.memory:
            self.memory.log_message("user", user_message, self.language)

        reply = None
        mode = self.get_mode()

        if mode == "ollama":
            reply = self._ollama_chat(user_message)
            if reply is None:
                return ("Ollama is not responding, Master. Please ensure it is "
                        "running (ollama serve) and the model is pulled.")
        elif not self.client:
            # No Groq client available — fallback to Ollama
            reply = self._ollama_chat(user_message)
            if reply is None:
                return self._offline_response()
        else:
            try:
                reply = self._groq_chat(user_message)
            except Exception as e:
                print(f"[AIEngine] [X] Groq failed: {e}")
                # Fallback to Ollama
                reply = self._ollama_chat(user_message)
                if reply is None:
                    err = str(e)
                    if "rate_limit" in err.lower():
                        return "I require a moment, Master. The channels are briefly congested."
                    return f"Apologies Master, technical difficulty: {err[:120]}"

        if reply is not None:
            self._record_turn(user_message, reply)
            if self.memory:
                self.memory.log_message("assistant", reply, self.language)
        return reply if reply is not None else ""

    def _groq_chat(self, user_message):
        """Send the conversation to Groq and return the cleaned reply."""
        messages = [
            {"role": "system", "content": self._build_system_prompt()}
        ] + self.conversation_history[-20:] + [
            {"role": "user", "content": user_message}
        ]

        print(f"[AIEngine] Calling {GROQ_MODEL}...")
        resp = self.client.chat.completions.create(
            model=GROQ_MODEL, messages=messages,
            max_tokens=MAX_TOKENS, temperature=TEMPERATURE
        )
        reply = (resp.choices[0].message.content or "").strip()
        if not reply:
            raise ValueError("Empty response from Groq")
        print(f"[AIEngine] <<< {reply[:80]}...")
        return self._process_memory_tags(reply)

    def _process_memory_tags(self, text):
        """Extract and process [REMEMBER:...] and [FORGET:...] tags."""
        if not text:
            return text

        bracket_remember = r'\[\s*REMEMBER\s*:\s*([^:\]]+?)\s*:\s*([^:\]]+?)\s*:\s*([^\]]+?)\s*\]'
        bracket_forget = r'\[\s*FORGET\s*:\s*([^:\]]+?)\s*:\s*([^\]]+?)\s*\]'
        plain_remember = r'(?<!\[)\bREMEMBER\s*:?\s*([^:\n\r\[\]]+):([^:\n\r\[\]]+):([^\n\r\[\]]+)'

        if self.memory:
            for match in re.finditer(bracket_remember, text, flags=re.IGNORECASE):
                cat, key, value = match.group(1), match.group(2), match.group(3)
                self.memory.remember(cat.strip(), key.strip(), value.strip())
                print(f"[AIEngine] Remembered: {cat}/{key} = {value}")
            for match in re.finditer(bracket_forget, text, flags=re.IGNORECASE):
                cat, key = match.group(1), match.group(2)
                self.memory.forget(cat.strip(), key.strip())
                print(f"[AIEngine] Forgot: {cat}/{key}")

        # Strip bracketed tags first so the plain-text pattern cannot match
        # them a second time.
        clean = re.sub(bracket_remember, '', text, flags=re.IGNORECASE)
        clean = re.sub(bracket_forget, '', clean, flags=re.IGNORECASE)

        if self.memory:
            for match in re.finditer(plain_remember, clean, flags=re.IGNORECASE):
                cat, key, value = match.group(1), match.group(2), match.group(3)
                value = re.split(r'\s*\bconversation_status\b', value,
                                 maxsplit=1, flags=re.IGNORECASE)[0]
                if not value.strip():
                    continue
                self.memory.remember(cat.strip(), key.strip(), value.strip())
                print(f"[AIEngine] Remembered: {cat}/{key} = {value}")
        clean = re.sub(plain_remember, '', clean, flags=re.IGNORECASE)
        clean = re.sub(r'\bconversation_status\s*:?\s*[^\n\r]*', '', clean, flags=re.IGNORECASE)
        return clean.strip()

    def _offline_response(self):
        if self.language == "tr":
            return "Efendim, cevrimdisiyim. .env dosyaniza GROQ_API_KEY ekleyin."
        return "I'm offline, Master. Please add GROQ_API_KEY to your .env file. Get one free at console.groq.com"

    def _ollama_chat(self, user_message):
        """Offline fallback using local Ollama model."""
        try:
            import requests as req
            messages = [
                {"role": "system", "content": self._build_system_prompt()},
            ] + self.conversation_history[-20:] + [
                {"role": "user", "content": user_message},
            ]
            payload = {
                "model": self.ollama_model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": TEMPERATURE},
            }
            resp = req.post(self.ollama_url, json=payload, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                reply = (data.get("message") or {}).get("content", "").strip()
                if reply:
                    clean_reply = self._process_memory_tags(reply)
                    print(f"[AIEngine] <<< Ollama: {clean_reply[:80]}...")
                    return clean_reply
        except Exception as e:
            print(f"[AIEngine] [X] Ollama failed: {e}")
        return None

    def _load_knowledge_base(self):
        self.knowledge_base = {}
        if not os.path.exists(KNOWLEDGE_DIR):
            return
        for f in os.listdir(KNOWLEDGE_DIR):
            if f.endswith(".json"):
                try:
                    with open(os.path.join(KNOWLEDGE_DIR, f), "r", encoding="utf-8") as fh:
                        self.knowledge_base[f.replace(".json", "")] = json.load(fh)
                        print(f"[AIEngine] [OK] Knowledge: {f}")
                except Exception:
                    pass

    def add_knowledge(self, category, title, content):
        os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
        if category not in self.knowledge_base or not isinstance(self.knowledge_base[category], list):
            self.knowledge_base[category] = []
        self.knowledge_base[category].append({
            "title": title, "content": content,
            "added": datetime.now().isoformat()
        })
        with open(os.path.join(KNOWLEDGE_DIR, f"{category}.json"), "w", encoding="utf-8") as f:
            json.dump(self.knowledge_base[category], f, indent=2, ensure_ascii=False)

    def clear_history(self):
        self.conversation_history.clear()
