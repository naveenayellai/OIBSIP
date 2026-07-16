# Premium Voice Assistant (Advanced)

An advanced, feature-rich, and modular Python-based Voice Assistant developed as part of the Oasis Infobyte Internship Task.

This application captures speech commands, processes them using a smart rule-based Natural Language Processing (NLP) intent analyzer, and speaks back via Text-to-Speech. It supports a dual **Voice/Typing interface**, background-threaded custom timers, live weather fetches, emails, custom trigger additions, and general knowledge lookups.

---

## 🌟 Key Features

### 🟢 Beginner Tier Checklist
- [x] **Capture Voice Input**: Capture clear spoken command audio via microphone with the `speech_recognition` module.
- [x] **Predefined Welcome Greetings**: Recognize keywords like "Hello" or "Wake up" and return dynamic time-based greetings.
- [x] **Date & Time Queries**: Read out the current timestamp, weekday, month, and year correctly.
- [x] **Web Searches**: Parse queries to launch default browser tabs running Google Search queries automatically.
- [x] **Graceful Error Handling**: If voice recognizer cannot process speech, prompts the user to repeat or fall back.
- [x] **Text-to-Speech feedback**: Delivers all spoken responses clearly using `pyttsx3` voice engines.

### 🔵 Advanced Tier Checklist
- [x] **Natural Language Intent Parsing**: Scans user commands using semantic keyword mappings and regex configurations to extract queries and parameters.
- [x] **Interactive Email Dispatcher**: Send emails via `smtplib`. Falls back to clean CLI Simulation outputs containing raw payloads if mock data is used, keeping code error-proof.
- [x] **Audible Reminders / Alarms**: Spawns independent background threads executing timers with countdown sleeps, flashing alarms, and playing audible alerts without blocking core execution.
- [x] **Dual Weather Feeds**: Integrates OpenWeatherMap APIs but features a keyless fallback connecting to **wttr.in** so live weather works out-of-the-box with zero configuration!
- [x] **General Knowledge QA**: Scans DuckDuckGo Instant Answer API and Wikipedia REST endpoints to deliver summary sentences for general enquiries (e.g., *"who was Albert Einstein"*).
- [x] **Dynamic Personalization**: Users can configure custom commands, change default cities, and customize their voice names via config files or commands directly.

---

## 🛡️ Privacy & Data Processing Statement

We value user data privacy. Here is how this application handles input data:
1. **Audio Capturing**: Voice commands recorded via your system microphone are parsed locally using python modules and sent to Google’s Speech Recognition API strictly for transcription. No raw audios are logged, stored, or sold.
2. **Local Storage**: Configuration parameters, user names, default cities, and custom commands are saved locally in the `config.json` text file. No databases or cloud trackers are connected.
3. **Third-party Lookup**: Weather queries and general knowledge questions are processed by querying public endpoints (`wttr.in`, `api.duckduckgo.com`, `wikipedia.org`). These lookups do not transmit any personal identifiers or location tracker payloads.
4. **Email Credentials**: Live email dispatches require your login details. If configured in `config.json`, they are kept locally on your machine and are only used to authenticate your SMTP connection.

---

## 🛠️ Technologies Used

- **Language**: Python 3.8+
- **Voice Recognition**: `speech_recognition`
- **Text-to-Speech**: `pyttsx3`
- **Web Integrations**: `requests`, `webbrowser`, `urllib`
- **Utility Engines**: `json`, `os`, `re`, `threading`, `time`, `datetime`, `smtplib`

---

## 📂 Project Structure

```text
OIBSIP/Python-Task1-VoiceAssistant/
│
├── main.py            # Primary assistant core controlling NLP loops, listening routines, thread timers, and API responses
├── config.json        # Main settings ledger containing customizable triggers, default city profiles, and user details
├── requirements.txt   # File declaring package dependencies for easy setup
└── README.md          # Comprehensive project documentation
```

---

## 🚀 Installation & Build Steps

### Prerequisites
1. Make sure Python 3.8+ is installed on your computer.
2. If your operating system is **Windows**, PyAudio is required to capture microphone input. Run:
   ```bash
   pip install pyaudio
   ```
   *(On macOS, install it using `brew install portaudio && pip install pyaudio`. On Ubuntu/Debian, apply `sudo apt-get install python3-pyaudio`).*

### Hybrid Typing Fallback
> 💡 **Notice**: If `pyaudio` fails to compile or install on your system, **do not worry!** The Voice Assistant automatically detects this and gracefully drops back into a typing mode where you can input commands via standard keyboard entries, while still listening to the Text-to-Speech responses!

---

## 📖 How to Run the App

1. Navigate to the task directory:
   ```bash
   cd path/to/OIBSIP/Python-Task1-VoiceAssistant
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

---

## 📋 Commands Cheatsheet

Here are a few voice/text commands you can try with your assistant:
* `"Hello"` or `"Hey there"` (Launches dynamic time-sensitive greets)
* `"What time is it?"` or `"Tell date"`
* `"Set a reminder in 10 seconds to check default parameters"`
* `"Weather in Tokyo"` or `"How is the weather"` (defaults to city in config)
* `"Who was Nikola Tesla"` or `"What is gravity"` (General Knowledge)
* `"Search google for Python voice assistant tutorials"`
* `"Send an email"` (Initiates interactive email sender script)
* `"Set my name"` or `"Change default city"`
* `"Add custom command"` (Allows establishing custom voice triggers!)
* `"Exit"` or `"Good bye"` (Gracefully turns off the system)
