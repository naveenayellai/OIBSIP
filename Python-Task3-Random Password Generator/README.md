# SecureGen — Random Password Generator

SecureGen is a small collection of password generator entry points with three interfaces:

- `main.py` — GUI (Tkinter) password generator.
- `password_generator_cli.py` — Command-line interactive generator.
- `password_generator_voice.py` — Voice-enabled generator (uses TTS/STT when available).

**Features**

- Generate cryptographically secure passwords using the `secrets` module.
- Choose length and character types (uppercase, lowercase, digits, symbols).
- Optionally exclude ambiguous characters (0, O, l, 1, |).
- Guarantees at least one character from each selected type.
- Optional clipboard copy when `pyperclip` is installed.
- Voice feedback / input when TTS/STT libs are present (falls back to text).

**Requirements**

- Python 3.8+ recommended.
- Optional dependencies (for voice, clipboard, colored output):

```
pip install -r requirements.txt
```

If you don't need voice or clipboard features you can still run the CLI and GUI without installing extras.

**Quick start (recommended)**

1. From the project folder create/activate a virtual environment (optional):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1   # PowerShell (Windows)
# or
.\venv\Scripts\activate.bat   # CMD (Windows)
# or
source venv/bin/activate        # macOS / Linux
```

2. (Optional) Install extras:

```bash
pip install -r requirements.txt
```

**Usage**

- Run the CLI (interactive):

```bash
python password_generator_cli.py
```

Note: The CLI offers two modes — `simple` (default) produces shorter, human-friendly passwords (e.g., consonant-vowel patterns with optional digits), and `advanced` lets you choose character sets and longer lengths.

- Run the GUI:

```bash
python main.py
```

- Run the voice-enabled script:

```bash
python password_generator_voice.py
```

**Automated / Non-interactive example (CLI)**

You can pipe answers into the CLI to automate one run. Example (Windows PowerShell):

```powershell
$input = @"
12  # length
y   # include uppercase
y   # include lowercase
y   # include digits
n   # include symbols
n   # exclude ambiguous
"@; $input | python password_generator_cli.py
```

The script will print the generated password and (if `pyperclip` is available) copy it to the clipboard.

**Notes & Troubleshooting**

- If the voice script cannot access the microphone or the speech libraries are missing, it will fall back to text prompts.
- If `pyperclip.copy()` fails despite the package being installed, ensure your OS clipboard support (and Python installation) are functioning.
- The GUI requires a working Tkinter installation (usually included with standard Python installers).

**Project files**

- `main.py` — Tkinter GUI entry point.
- `password_generator_cli.py` — CLI entry point.
- `password_generator_voice.py` — Voice-enabled entry point.
- `requirements.txt` — optional dependencies for voice/clipboard/color support.

If you'd like, I can also:

- Add examples showing how to call `generate_password()` from other scripts.
- Create a single wrapper script to select interface at runtime.

---

Licensed for personal use.

---

## 🌟 Key Features

- **Cryptographically secure** passwords using Python's `secrets` module.
- **Flexible character selection**: uppercase, lowercase, digits, symbols (choose at least two types).
- **Ambiguity filter**: option to exclude confusing characters (0, O, l, 1, |).
- **Guaranteed-type inclusion**: ensures at least one character from each selected category.
- **Multiple interfaces**: GUI (`main.py`), CLI (`password_generator_cli.py`), and Voice (`password_generator_voice.py`).
- **Clipboard support**: copies password to clipboard when `pyperclip` is available.

---

## 🛠️ Technologies Used

- **Language:** Python 3.8+
- **CLI:** Standard library (`secrets`, `string`)
- **GUI:** Tkinter (in `main.py`)
- **Optional:** `pyttsx3`, `SpeechRecognition`, `pyperclip`, `requests` (voice/clipboard/extra features)

---

## 📂 Project Structure

```
OBISIP/Python-Task3-Random Password Generator/
│
├── main.py                      # Tkinter GUI entry point
├── password_generator_cli.py    # Interactive CLI entry point
├── password_generator_voice.py  # Voice-enabled entry point (TTS/STT fallbacks)
├── requirements.txt             # Optional dependencies for voice/clipboard
└── README.md                    # This documentation
```

---

## 🚀 Installation & Setup

1. Ensure Python 3.8+ is installed. Verify with:

```bash
python --version
```

2. (Optional) Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1   # PowerShell (Windows)
# or
.\venv\Scripts\activate.bat   # CMD (Windows)
# or
source venv/bin/activate        # macOS / Linux
```

3. (Optional) Install extras for voice/clipboard features:

```bash
pip install -r requirements.txt
```

Notes: The core CLI and GUI work without the optional packages; voice features require `SpeechRecognition` and a working microphone driver (e.g., `PyAudio`).

---

## 📖 How to Run

From the project folder run the desired interface.

### CLI (Interactive)

```bash
python password_generator_cli.py
```

### GUI

```bash
python main.py
```

### Voice-enabled

```bash
python password_generator_voice.py
```

### Run non-interactively (example – PowerShell)

```powershell
$input = @"
12
y
y
y
n
n
"@; $input | python password_generator_cli.py
```

This pipes answers for: length=12, include upper/lower/digits, exclude symbols, exclude ambiguous.

---

## ✅ Usage Guidelines

- Choose a password length (minimum enforced in CLI: 8).
- Select at least two character types to ensure strong entropy.
- If you need human-readable passwords, consider lowering symbol usage and excluding ambiguous characters.
- The generator ensures at least one character from each selected type is present in the result.

---

## 🛠️ Troubleshooting

- **GUI fails to start:** Ensure Tkinter is installed for your Python build (Linux users may need `python3-tk`).
- **Voice features not working:** Confirm `SpeechRecognition` and a microphone driver (e.g., `PyAudio`) are installed and accessible. The voice script falls back to text prompts when unavailable.
- **Clipboard copy not working:** Install `pyperclip` and ensure your OS clipboard is functioning.

---

If you'd like, I can add a short example module showing how to call the `generate_password()` function from other code.


