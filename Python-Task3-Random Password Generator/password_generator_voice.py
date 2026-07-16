"""Voice-enabled Password Generator

Usage: Run the script and speak your answers when prompted. Falls back to
text input if microphone or speech libraries are unavailable.

Features:
- Prompts via TTS for length and character types
- Uses `secrets` for cryptographically secure generation
- Enforces minimum length 8 and at least 2 character types
- Optionally excludes ambiguous characters
- Copies to clipboard when `pyperclip` is available
"""
import secrets
import string
import sys
import time

try:
    import pyperclip
    CLIP_AVAILABLE = True
except Exception:
    CLIP_AVAILABLE = False

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except Exception:
    SR_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except Exception:
    TTS_AVAILABLE = False

try:
    from colorama import init as color_init, Fore, Style
    color_init(autoreset=True)
    COLOR_AVAILABLE = True
except Exception:
    class Fore:
        MAGENTA = '\033[95m'
        WHITE = '\033[97m'
        GREEN = '\033[92m'
        YELLOW = '\033[93m'
        RED = '\033[91m'
        CYAN = '\033[96m'

    class Style:
        BRIGHT = '\033[1m'
        RESET_ALL = '\033[0m'

    COLOR_AVAILABLE = True

AMBIGUOUS = set("0Ol1I|`")


class VoiceHelper:
    def __init__(self):
        self.sr = sr.Recognizer() if SR_AVAILABLE else None
        if TTS_AVAILABLE:
            self.tts = pyttsx3.init()
            # Set a friendly voice rate
            try:
                self.tts.setProperty('rate', 160)
            except Exception:
                pass
        else:
            self.tts = None

    def speak(self, text):
        print("[TTS]", text)
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except Exception:
                pass

    def listen(self, prompt=None, timeout=6, phrase_time_limit=6):
        if prompt:
            self.speak(prompt)
        if not SR_AVAILABLE:
            return None
        try:
            with sr.Microphone() as mic:
                if prompt:
                    time.sleep(0.2)
                audio = self.sr.listen(mic, timeout=timeout, phrase_time_limit=phrase_time_limit)
            text = self.sr.recognize_google(audio)
            print("[Heard]", text)
            return text
        except Exception:
            return None


def build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambig):
    pools = []
    if use_upper:
        p = string.ascii_uppercase
        if exclude_ambig:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_lower:
        p = string.ascii_lowercase
        if exclude_ambig:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_digits:
        p = string.digits
        if exclude_ambig:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    if use_symbols:
        p = string.punctuation
        if exclude_ambig:
            p = "".join(c for c in p if c not in AMBIGUOUS)
        pools.append(p)
    return pools


def generate_password(length, pools):
    if not pools:
        raise ValueError("Select at least one character type.")
    if length < len(pools):
        raise ValueError(f"Length must be at least {len(pools)} for the selected types.")

    full_pool = "".join(pools)
    pw_chars = [secrets.choice(p) for p in pools]
    pw_chars += [secrets.choice(full_pool) for _ in range(length - len(pools))]
    # Secure shuffle
    for i in range(len(pw_chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        pw_chars[i], pw_chars[j] = pw_chars[j], pw_chars[i]
    return "".join(pw_chars)


def ask_numeric(vh, prompt, min_value=None):
    # Try voice first, then fallback to text
    if vh:
        resp = vh.listen(prompt)
        if resp:
            # extract first number
            for token in resp.split():
                if token.isdigit():
                    try:
                        v = int(token)
                        if min_value and v < min_value:
                            vh.speak(f"Please say a number at least {min_value}.")
                        else:
                            return v
                    except Exception:
                        pass
    while True:
        try:
            v = int(input(prompt))
            if min_value and v < min_value:
                print(f"Enter a number >= {min_value}.")
                continue
            return v
        except ValueError:
            print("Please enter a valid integer.")


def ask_yes_no(vh, prompt, default=True):
    if vh:
        resp = vh.listen(prompt)
        if resp:
            r = resp.strip().lower()
            if r.startswith('y') or r in ('yes', 'yeah', 'sure'):
                return True
            if r.startswith('n') or r in ('no', 'nah'):
                return False
    # fallback to text
    yes = "Y/n" if default else "y/N"
    while True:
        ans = input(f"{prompt} ({yes}): ").strip().lower()
        if not ans:
            return default
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False


def main():
    vh = VoiceHelper() if (SR_AVAILABLE or TTS_AVAILABLE) else None
    if vh:
        vh.speak("Welcome to the voice password generator.")
    else:
        print("Voice libraries not available — using text I/O fallback.")

    while True:
        length = ask_numeric(vh, "How many characters? Say a number (minimum eight).", min_value=8)

        if vh:
            vh.speak("Which character types should I include? Say yes or no.")
        use_upper = ask_yes_no(vh, "Include uppercase letters?", default=True)
        use_lower = ask_yes_no(vh, "Include lowercase letters?", default=True)
        use_digits = ask_yes_no(vh, "Include digits?", default=True)
        use_symbols = ask_yes_no(vh, "Include symbols?", default=False)

        selected = sum([use_upper, use_lower, use_digits, use_symbols])
        if selected < 2:
            if vh:
                vh.speak("Please select at least two character types. Let's try again.")
            else:
                print("Select at least two character types.")
            continue

        exclude_ambig = ask_yes_no(vh, "Exclude ambiguous characters like zero and capital O?", default=False)

        pools = build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambig)
        try:
            pw = generate_password(length, pools)
        except ValueError as e:
            if vh:
                vh.speak(str(e))
            else:
                print("Error:", e)
            continue

        # Announce and display
        if vh:
            vh.speak("Generated password. I will display it on screen.")
        # Styled console output
        accent = Fore.MAGENTA if COLOR_AVAILABLE else ""
        primary = Fore.WHITE if COLOR_AVAILABLE else ""
        success = Fore.GREEN if COLOR_AVAILABLE else ""
        warn = Fore.YELLOW if COLOR_AVAILABLE else ""
        danger = Fore.RED if COLOR_AVAILABLE else ""

        score, label, col = (0, "", "")
        try:
            # reuse the same scoring heuristic as CLI if present
            from password_generator_cli import score_password
            score, label, col = score_password(pw, build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambig))
        except Exception:
            # fallback simple estimate
            score = min(100, len(set(pw)) * 5 + len(pw))
            label = "Strong" if score >= 70 else ("Medium" if score >= 40 else "Weak")

        color_map = {"RED": danger, "YELLOW": warn, "GREEN": success, "CYAN": Fore.CYAN}
        col_code = color_map.get(col, primary)

        print()
        print(Style.BRIGHT + primary + "Selected: " + Style.RESET_ALL, end="")
        types = []
        if use_upper: types.append("UPPER")
        if use_lower: types.append("lower")
        if use_digits: types.append("digits")
        if use_symbols: types.append("symbols")
        print(", ".join(types) + f" | length={length} | exclude_ambig={exclude_ambig}")

        # Boxed password
        pw_box = f" {pw} "
        box_width = max(len(pw_box), 20)
        print(primary + Style.BRIGHT + "╔" + "═" * box_width + "╗")
        print(primary + Style.BRIGHT + "║" + pw_box.center(box_width) + "║")
        print(primary + Style.BRIGHT + "╚" + "═" * box_width + "╝" + Style.RESET_ALL)

        def render_strength_bar(score):
            total = 20
            filled = int((score / 100) * total)
            return "".join(["█" for _ in range(filled)]) + "".join(["░" for _ in range(total - filled)])

        print()
        print(f"Strength: {col_code}{label}{Style.RESET_ALL}  ({score}/100)")
        print(col_code + render_strength_bar(score) + Style.RESET_ALL)


        if CLIP_AVAILABLE:
            try:
                pyperclip.copy(pw)
                if vh:
                    vh.speak("Copied to clipboard.")
                else:
                    print("Password copied to clipboard.")
            except Exception:
                if vh:
                    vh.speak("Copy to clipboard failed.")

        again = ask_yes_no(vh, "Generate another password?", default=False)
        if not again:
            if vh:
                vh.speak("Goodbye.")
            else:
                print("Goodbye.")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled by user.")
        sys.exit(0)
