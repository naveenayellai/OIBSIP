import os
import re
import sys
import json
import time
import datetime
import threading
import webbrowser
import smtplib
import urllib.parse
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from email.mime.text import MIMEText

# ── Optional third-party imports with graceful fallback ──────────────────────
try:
    import speech_recognition as sr
    SPEECH_REC_AVAILABLE = True
except ImportError:
    SPEECH_REC_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

# ── Colour Palette ───────────────────────────────────────────────────────────
C = {
    "bg_dark":     "#0f172a",
    "bg_card":     "#1e293b",
    "bg_input":    "#334155",
    "border":      "#475569",
    "txt_primary": "#f8fafc",
    "txt_muted":   "#94a3b8",
    # Chat bubble colours
    "user_bubble": "#6366f1",   # indigo
    "bot_bubble":  "#0f766e",   # teal
    "sys_bubble":  "#92400e",   # amber-brown
    "err_bubble":  "#991b1b",   # red
    # Status badge colours
    "status_on":   "#22c55e",   # green
    "status_off":  "#ef4444",   # red
    "status_busy": "#f59e0b",   # amber
    # Tags for chat
    "tag_time":    "#64748b",
    "tag_user_fg": "#e0e7ff",
    "tag_bot_fg":  "#ccfbf1",
    "tag_sys_fg":  "#fef3c7",
    "tag_err_fg":  "#fecaca",
    # Buttons
    "btn_primary":       "#6366f1",
    "btn_primary_h":     "#4f46e5",
    "btn_danger":        "#ef4444",
    "btn_danger_h":      "#dc2626",
    "btn_secondary":     "#475569",
    "btn_secondary_h":   "#334155",
    "btn_success":       "#16a34a",
    "btn_success_h":     "#15803d",
}

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


# ════════════════════════════════════════════════════════════════════════════
#  BACKEND – Voice Assistant logic (runs on background threads)
# ════════════════════════════════════════════════════════════════════════════
class AssistantCore:
    def __init__(self, gui_callback):
        self.post = gui_callback          # Callable to push messages to the GUI
        self.config = self.load_config()
        self.user_name = self.config.get("user_name", "User")
        self.default_city = self.config.get("default_city", "New York")
        self.tts_engine = None
        self._init_tts()
        self.recognizer = None
        self.mic = None
        self.voice_mode = False
        self._init_mic()

    # ── Initialisation ───────────────────────────────────────────────────────
    def _init_tts(self):
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty("rate", 170)
                self.tts_engine.setProperty("volume", 1.0)
            except Exception as e:
                self.post("sys", f"TTS init failed: {e}")

    def _init_mic(self):
        if SPEECH_REC_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.mic = sr.Microphone()
                with self.mic as src:
                    self.recognizer.adjust_for_ambient_noise(src, duration=0.6)
                self.voice_mode = True
                self.post("sys", "🎤 Microphone ready – voice input enabled.")
            except Exception as e:
                self.post("sys", f"Microphone unavailable ({e}). Using text input.")
        else:
            self.post("sys", "SpeechRecognition not found. Using text input.")

    # ── Config helpers ───────────────────────────────────────────────────────
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "user_name": "User",
            "default_city": "New York",
            "openweathermap_api_key": "",
            "smtp_settings": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "your_test_email@gmail.com",
                "sender_password": "your_app_password"
            },
            "custom_commands": {
                "sing a song": "La la la, Python is great, coding makes us celebrate!",
                "introduce yourself": "I am Nova, a smart voice assistant built for Oasis Infobyte."
            }
        }

    def save_config(self):
        self.config["user_name"] = self.user_name
        self.config["default_city"] = self.default_city
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.post("err", f"Failed to save config: {e}")

    # ── Speak ────────────────────────────────────────────────────────────────
    def speak(self, text):
        """Push to GUI and optionally speak aloud."""
        self.post("bot", text)
        if self.tts_engine:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception:
                pass

    # ── Voice listen ─────────────────────────────────────────────────────────
    def listen_voice(self, callback):
        """Runs in a thread; returns transcribed text via callback."""
        self.post("sys", "🎤 Listening…")
        try:
            with self.mic as src:
                audio = self.recognizer.listen(src, timeout=6, phrase_time_limit=8)
            text = self.recognizer.recognize_google(audio)
            callback(text)
        except sr.WaitTimeoutError:
            self.post("sys", "No speech detected. Try again.")
            callback(None)
        except sr.UnknownValueError:
            self.post("sys", "Could not understand audio. Please try again.")
            callback(None)
        except sr.RequestError as e:
            self.post("err", f"Speech API error: {e}")
            callback(None)
        except Exception as e:
            self.post("err", f"Listen error: {e}")
            callback(None)

    # ── Command dispatcher ───────────────────────────────────────────────────
    def process(self, raw):
        if not raw or not raw.strip():
            return
        cmd = raw.lower().strip()

        # Exit
        if any(w in cmd for w in ["exit","quit","goodbye","bye","stop"]):
            self.speak(f"Goodbye, {self.user_name}! Have a wonderful day! 👋")
            return

        # Greeting
        if any(w in cmd for w in ["hello","hi","hey","greetings","wake up"]):
            h = datetime.datetime.now().hour
            g = "Good morning" if h < 12 else ("Good afternoon" if h < 18 else "Good evening")
            self.speak(f"{g}, {self.user_name}! How can I assist you today? 😊")
            return

        # Time / Date
        if any(w in cmd for w in ["time","date","clock","today","day"]):
            now = datetime.datetime.now()
            self.speak(f"🕐 It is {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}.")
            return

        # Reminder / Timer
        if any(w in cmd for w in ["remind","reminder","timer","alarm","alert"]):
            self._handle_reminder(cmd)
            return

        # Weather
        if "weather" in cmd:
            self._handle_weather(cmd)
            return

        # Email
        if "email" in cmd or "mail" in cmd:
            self.speak("Email feature requires interactive input. Please use the quick-send panel on the right, or type: email <recipient> | <subject> | <body>")
            return

        # Custom commands
        for trigger, resp in self.config.get("custom_commands", {}).items():
            if trigger.lower() in cmd:
                self.speak(resp)
                return

        # General knowledge
        if any(p in cmd for p in ["what is","who is","tell me","define","explain","who was","what was"]):
            self._handle_knowledge(cmd)
            return

        # Web search
        if any(p in cmd for p in ["search","google","look up","find"]):
            self._handle_search(cmd)
            return

        # Fallback
        self.speak(f"🤔 I'm not sure about that. Should I search the web for '{raw}'?")
        self.post("ask_search", raw)   # GUI will show Yes/No buttons

    # ── Intent handlers ──────────────────────────────────────────────────────
    def _handle_reminder(self, cmd):
        m = re.search(r"(\d+)\s*(second|sec|minute|min|hour|hr)", cmd, re.I)
        if not m:
            self.speak("Please specify the time, e.g., 'remind me in 30 seconds to drink water'.")
            return
        amt = int(m.group(1))
        unit = m.group(2).lower()
        secs = amt * (60 if "min" in unit else 3600 if "hour" in unit or "hr" in unit else 1)

        # Extract message
        msg = re.sub(rf"\b{re.escape(m.group(0))}\b", "", cmd, flags=re.I)
        for stop in ["set a reminder","set reminder","remind me to","remind me","for","in","to","timer","alarm","alert","reminder"]:
            msg = re.sub(rf"\b{stop}\b", "", msg, flags=re.I)
        msg = re.sub(r"\s+", " ", msg).strip() or "Time's up!"

        self.speak(f"⏰ Reminder set for {amt} {'second' if 'sec' in unit else ('minute' if 'min' in unit else 'hour')}(s): '{msg}'")
        t = threading.Thread(target=self._reminder_worker, args=(secs, msg), daemon=True)
        t.start()

    def _reminder_worker(self, secs, msg):
        time.sleep(secs)
        if sys.platform == "win32":
            try:
                import winsound
                for _ in range(3):
                    winsound.Beep(1000, 400)
                    time.sleep(0.15)
            except Exception:
                pass
        self.speak(f"🔔 REMINDER: {msg}")

    def _handle_weather(self, cmd):
        # Extract city
        m = re.search(r"weather\s+(?:in|for|at)\s+([a-zA-Z\s]+)", cmd, re.I)
        city = m.group(1).strip() if m else self.default_city

        api_key = self.config.get("openweathermap_api_key", "").strip()
        if api_key and REQUESTS_AVAILABLE:
            try:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={urllib.parse.quote(city)}&appid={api_key}&units=metric"
                r = requests.get(url, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    self.speak(f"🌤️ {city.title()}: {d['main']['temp']:.1f}°C, {d['weather'][0]['description']}.")
                    return
            except Exception:
                pass

        # Free wttr.in fallback
        if REQUESTS_AVAILABLE:
            try:
                r = requests.get(f"https://wttr.in/{urllib.parse.quote(city)}?format=j1", timeout=6)
                if r.status_code == 200:
                    cur = r.json()["current_condition"][0]
                    self.speak(f"🌤️ {city.title()}: {cur['temp_C']}°C, {cur['weatherDesc'][0]['value']}.")
                    return
            except Exception:
                pass
        self.speak("❌ Could not fetch weather. Check your internet connection.")

    def _handle_knowledge(self, cmd):
        query = cmd
        for term in ["who was","who is","what is","tell me about","define","explain","what was"]:
            query = re.sub(rf"\b{term}\b", "", query, flags=re.I)
        query = query.strip()
        if not query:
            self.speak("What would you like to know about?")
            return
        self.speak(f"🔍 Searching for '{query}'…")
        if REQUESTS_AVAILABLE:
            # Wikipedia REST
            try:
                r = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(query.title())}", timeout=5)
                if r.status_code == 200:
                    extract = r.json().get("extract", "")
                    if extract:
                        sentences = re.split(r"(?<=[.!?])\s+", extract)
                        self.speak(" ".join(sentences[:3]))
                        return
            except Exception:
                pass
            # DDG fallback
            try:
                r = requests.get(f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1", timeout=5)
                if r.status_code == 200:
                    abstract = r.json().get("AbstractText", "")
                    if abstract:
                        self.speak(abstract)
                        return
            except Exception:
                pass
        self.speak(f"I couldn't find an answer. Shall I search Google for '{query}'?")

    def _handle_search(self, cmd):
        query = cmd
        for term in ["search for","search on google","web search","google search","search","look up","find","google"]:
            query = re.sub(rf"\b{term}\b", "", query, flags=re.I)
        query = query.strip()
        if not query:
            self.speak("What would you like me to search for?")
            return
        self.speak(f"🌐 Opening Google for '{query}'…")
        webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(query)}")


# ════════════════════════════════════════════════════════════════════════════
#  GUI
# ════════════════════════════════════════════════════════════════════════════
class VoiceAssistantGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Nova – Advanced Voice Assistant  ✦  Oasis Infobyte")
        self.root.configure(bg=C["bg_dark"])
        self.root.resizable(True, True)
        self._center(900, 660)

        # Fonts
        self.f_title   = ("Segoe UI", 16, "bold")
        self.f_sub     = ("Segoe UI", 10, "bold")
        self.f_body    = ("Segoe UI", 10)
        self.f_chat    = ("Segoe UI", 10)
        self.f_btn     = ("Segoe UI", 10, "bold")
        self.f_mono    = ("Consolas", 9)

        # State
        self._pending_search = None
        self._voice_listening = False

        # Build UI
        self._build_titlebar()
        self._build_main()

        # Boot backend (on thread so GUI stays responsive)
        self.core = None
        threading.Thread(target=self._boot_core, daemon=True).start()

    # ── Window helpers ───────────────────────────────────────────────────────
    def _center(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _btn(self, parent, text, cmd, bg, hbg):
        """Create a styled button — geometry kwargs (ipadx/ipady) go in .pack()/.grid() at call site."""
        b = tk.Button(parent, text=text, command=cmd, font=self.f_btn,
                      bg=bg, fg=C["txt_primary"],
                      activebackground=hbg, activeforeground=C["txt_primary"],
                      bd=0, relief="flat", cursor="hand2")
        b.bind("<Enter>", lambda e: b.config(bg=hbg))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    # ── Title bar ────────────────────────────────────────────────────────────
    def _build_titlebar(self):
        bar = tk.Frame(self.root, bg=C["bg_card"], height=54)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        tk.Label(bar, text="✦  NOVA", font=("Segoe UI", 15, "bold"),
                 bg=C["bg_card"], fg=C["btn_primary"]).pack(side="left", padx=18, pady=12)
        tk.Label(bar, text="Advanced Voice Assistant  —  Oasis Infobyte",
                 font=self.f_body, bg=C["bg_card"], fg=C["txt_muted"]).pack(side="left")

        # Status indicator (right side)
        self.status_dot = tk.Label(bar, text="●", font=("Segoe UI", 14),
                                   bg=C["bg_card"], fg=C["status_busy"])
        self.status_dot.pack(side="right", padx=6)
        self.status_lbl = tk.Label(bar, text="Initialising…",
                                   font=self.f_body, bg=C["bg_card"], fg=C["txt_muted"])
        self.status_lbl.pack(side="right", padx=(0, 4))

    # ── Main layout ──────────────────────────────────────────────────────────
    def _build_main(self):
        container = tk.Frame(self.root, bg=C["bg_dark"])
        container.pack(fill="both", expand=True, padx=14, pady=12)
        container.columnconfigure(0, weight=3)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        self._build_chat_pane(container)
        self._build_side_pane(container)

    # ── Chat pane (left) ─────────────────────────────────────────────────────
    def _build_chat_pane(self, parent):
        frame = tk.Frame(parent, bg=C["bg_dark"])
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        # Chat display
        chat_card = tk.Frame(frame, bg=C["bg_card"],
                             highlightbackground=C["border"], highlightthickness=1)
        chat_card.grid(row=0, column=0, sticky="nsew")

        self.chat = scrolledtext.ScrolledText(
            chat_card, bg=C["bg_card"], fg=C["txt_primary"],
            font=self.f_chat, wrap="word", state="disabled",
            bd=0, relief="flat", padx=10, pady=8,
            insertbackground=C["txt_primary"]
        )
        self.chat.pack(fill="both", expand=True)

        # Colour tags for chat bubbles
        self.chat.tag_configure("user_name",  foreground=C["user_bubble"], font=("Segoe UI", 9, "bold"))
        self.chat.tag_configure("user_text",  foreground=C["tag_user_fg"])
        self.chat.tag_configure("bot_name",   foreground="#2dd4bf", font=("Segoe UI", 9, "bold"))
        self.chat.tag_configure("bot_text",   foreground=C["tag_bot_fg"])
        self.chat.tag_configure("sys_text",   foreground=C["tag_sys_fg"], font=("Segoe UI", 9, "italic"))
        self.chat.tag_configure("err_text",   foreground=C["tag_err_fg"])
        self.chat.tag_configure("ts",         foreground=C["tag_time"],   font=("Segoe UI", 8))
        self.chat.tag_configure("divider",    foreground=C["border"])

        # ── Input row ────────────────────────────────────────────────────────
        input_row = tk.Frame(frame, bg=C["bg_dark"])
        input_row.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        input_row.columnconfigure(0, weight=1)

        self.entry = tk.Entry(
            input_row, bg=C["bg_input"], fg=C["txt_primary"],
            insertbackground=C["txt_primary"], font=("Segoe UI", 11),
            relief="flat", bd=0,
            highlightthickness=1, highlightbackground=C["border"],
            highlightcolor=C["btn_primary"]
        )
        self.entry.grid(row=0, column=0, sticky="ew", ipady=9, padx=(0, 6))
        self.entry.bind("<Return>", self._on_enter)

        self.btn_send = self._btn(input_row, "Send ➤", self._on_send,
                                  C["btn_primary"], C["btn_primary_h"])
        self.btn_send.grid(row=0, column=1, ipadx=10, ipady=4, padx=(0, 5))

        self.btn_voice = self._btn(input_row, "🎤 Speak", self._on_voice,
                                   C["btn_secondary"], C["btn_secondary_h"])
        self.btn_voice.grid(row=0, column=2, ipadx=8, ipady=4)

    # ── Side pane (right) ────────────────────────────────────────────────────
    def _build_side_pane(self, parent):
        side = tk.Frame(parent, bg=C["bg_dark"])
        side.grid(row=0, column=1, sticky="nsew")

        # ── Commands quick-list ───────────────────────────────────────────────
        cmd_card = tk.Frame(side, bg=C["bg_card"],
                            highlightbackground=C["border"], highlightthickness=1)
        cmd_card.pack(fill="x", pady=(0, 10))
        tk.Label(cmd_card, text="  QUICK COMMANDS", font=self.f_sub,
                 bg=C["bg_card"], fg=C["txt_muted"]).pack(anchor="w", pady=(8, 4))

        cmds = [
            ("👋  Hello",                "hello"),
            ("🕐  What time is it?",     "what time is it"),
            ("🌤  Weather in Mumbai",    "weather in Mumbai"),
            ("🔍  Search Python news",  "search for Python news"),
            ("📖  Who is Turing?",       "who is Alan Turing"),
            ("⏰  Set 10s reminder",     "remind me in 10 seconds to check"),
            ("🎵  Sing a song",          "sing a song"),
            ("🤖  Introduce yourself",  "introduce yourself"),
        ]
        for label, cmd_text in cmds:
            btn = tk.Button(
                cmd_card, text=label, anchor="w",
                font=self.f_body, bg=C["bg_card"], fg=C["txt_primary"],
                activebackground=C["bg_input"], activeforeground=C["txt_primary"],
                bd=0, relief="flat", cursor="hand2",
                command=lambda t=cmd_text: self._run_command(t)
            )
            btn.pack(fill="x", ipady=4, padx=8, pady=1)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=C["bg_input"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=C["bg_card"]))

        # ── Quick Email Form ──────────────────────────────────────────────────
        email_card = tk.Frame(side, bg=C["bg_card"],
                              highlightbackground=C["border"], highlightthickness=1)
        email_card.pack(fill="x", pady=(0, 10))
        tk.Label(email_card, text="  QUICK EMAIL", font=self.f_sub,
                 bg=C["bg_card"], fg=C["txt_muted"]).pack(anchor="w", pady=(8, 4))

        inner = tk.Frame(email_card, bg=C["bg_card"])
        inner.pack(fill="x", padx=8, pady=(0, 8))

        def _field(lbl_txt):
            tk.Label(inner, text=lbl_txt, font=self.f_body,
                     bg=C["bg_card"], fg=C["txt_muted"]).pack(anchor="w")
            e = tk.Entry(inner, bg=C["bg_input"], fg=C["txt_primary"],
                         insertbackground=C["txt_primary"], font=self.f_body,
                         relief="flat", bd=0,
                         highlightthickness=1, highlightbackground=C["border"])
            e.pack(fill="x", ipady=4, pady=(0, 6))
            return e

        self.em_to      = _field("To:")
        self.em_subject = _field("Subject:")
        self.em_body    = _field("Body:")

        send_btn = self._btn(inner, "Send Email 📧", self._send_email_quick,
                             C["btn_success"], C["btn_success_h"])
        send_btn.pack(fill="x", ipadx=6, ipady=4)

        # ── Clear chat ────────────────────────────────────────────────────────
        self._btn(side, "🗑  Clear Chat", self._clear_chat,
                  C["btn_danger"], C["btn_danger_h"]).pack(fill="x", ipadx=8, ipady=6)

    # ── Chat display helpers ─────────────────────────────────────────────────
    def _append_chat(self, role, text):
        """Thread-safe write to the chat widget."""
        self.root.after(0, self._append_chat_main, role, text)

    def _append_chat_main(self, role, text):
        self.chat.config(state="normal")
        ts = datetime.datetime.now().strftime("%H:%M")

        if role == "user":
            self.chat.insert("end", f"\n{'─'*52}\n", "divider")
            self.chat.insert("end", f"  You  ", "user_name")
            self.chat.insert("end", f"[{ts}]\n", "ts")
            self.chat.insert("end", f"  {text}\n", "user_text")
        elif role == "bot":
            self.chat.insert("end", f"  Nova ✦  ", "bot_name")
            self.chat.insert("end", f"[{ts}]\n", "ts")
            self.chat.insert("end", f"  {text}\n", "bot_text")
        elif role == "sys":
            self.chat.insert("end", f"  ⚙ {text}\n", "sys_text")
        elif role == "err":
            self.chat.insert("end", f"  ✖ {text}\n", "err_text")
        elif role == "ask_search":
            # Already handled in process()
            pass

        self.chat.config(state="disabled")
        self.chat.see("end")

    def _set_status(self, label, colour):
        self.root.after(0, lambda: (
            self.status_lbl.config(text=label),
            self.status_dot.config(fg=colour)
        ))

    def _clear_chat(self):
        self.chat.config(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.config(state="disabled")
        self._append_chat("sys", "Chat cleared.")

    # ── Boot ─────────────────────────────────────────────────────────────────
    def _boot_core(self):
        self._set_status("Initialising…", C["status_busy"])
        self.core = AssistantCore(gui_callback=self._append_chat)
        self._set_status("Ready", C["status_on"])
        self._append_chat("bot",
            f"Hello, {self.core.user_name}! 👋  I'm Nova, your advanced voice assistant. "
            "Try one of the quick commands on the right, or just type anything!")

    # ── Input handling ────────────────────────────────────────────────────────
    def _on_enter(self, event=None):
        self._on_send()

    def _on_send(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self._run_command(text)

    def _run_command(self, text):
        self._append_chat("user", text)
        if self.core is None:
            self._append_chat("sys", "Still initialising, please wait…")
            return
        self._set_status("Processing…", C["status_busy"])
        threading.Thread(target=self._exec, args=(text,), daemon=True).start()

    def _exec(self, text):
        try:
            self.core.process(text)
        except Exception as e:
            self._append_chat("err", f"Internal error: {e}")
        self._set_status("Ready", C["status_on"])

    def _on_voice(self):
        if self.core is None:
            return
        if not self.core.voice_mode:
            self._append_chat("sys", "Voice not available. Please type your command.")
            return
        if self._voice_listening:
            return
        self._voice_listening = True
        self.btn_voice.config(text="⏹ Listening…", bg="#b45309")
        self._set_status("Listening…", C["status_busy"])
        threading.Thread(target=self.core.listen_voice,
                         args=(self._voice_done,), daemon=True).start()

    def _voice_done(self, text):
        self._voice_listening = False
        self.root.after(0, lambda: self.btn_voice.config(text="🎤 Speak", bg=C["btn_secondary"]))
        if text:
            self._run_command(text)
        else:
            self._set_status("Ready", C["status_on"])

    # ── Quick email ───────────────────────────────────────────────────────────
    def _send_email_quick(self):
        to      = self.em_to.get().strip()
        subject = self.em_subject.get().strip() or "No Subject"
        body    = self.em_body.get().strip()

        if not to or not body:
            self._append_chat("err", "Email To and Body fields are required.")
            return
        if not re.match(r"[^@]+@[^@]+\.[^@]+", to):
            self._append_chat("err", "Invalid recipient email address.")
            return

        self._append_chat("user", f"Send email to {to}: {subject}")
        threading.Thread(target=self._do_send_email,
                         args=(to, subject, body), daemon=True).start()

    def _do_send_email(self, to, subject, body):
        if self.core is None:
            return
        cfg = self.core.config.get("smtp_settings", {})
        sender = cfg.get("sender_email", "")
        pwd    = cfg.get("sender_password", "")
        host   = cfg.get("smtp_server", "smtp.gmail.com")
        port   = cfg.get("smtp_port", 587)

        mock = "your_test_email" in sender or "your_app_password" in pwd or not sender
        if mock:
            self._append_chat("sys",
                f"[SIMULATION] Email → {to} | Subject: {subject} | Body: {body}")
            self.core.speak("Email simulated! Add real credentials in config.json for live delivery.")
        else:
            try:
                msg = MIMEText(body)
                msg["Subject"] = subject
                msg["From"] = sender
                msg["To"] = to
                srv = smtplib.SMTP(host, port)
                srv.starttls()
                srv.login(sender, pwd)
                srv.sendmail(sender, [to], msg.as_string())
                srv.close()
                self.core.speak("✅ Email sent successfully!")
            except Exception as e:
                self._append_chat("err", f"Email failed: {e}")

    # ── Run ───────────────────────────────────────────────────────────────────
    def run(self):
        self.root.mainloop()


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = VoiceAssistantGUI()
    app.run()
