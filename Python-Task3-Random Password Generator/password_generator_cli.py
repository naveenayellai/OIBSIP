"""Simple CLI Password Generator

Beginner tier CLI that:
- Prompts for length (minimum 8)
- Prompts for character types (at least 2 required)
- Optionally excludes ambiguous characters
- Guarantees at least one char from each selected type
- Optionally copies to clipboard if `pyperclip` is installed
"""
import secrets
import string
import sys

try:
    import pyperclip
    CLIP_AVAILABLE = True
except Exception:
    CLIP_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except Exception:
    TTS_AVAILABLE = False

try:
    from colorama import init as color_init, Fore, Back, Style
    color_init(autoreset=True)
    COLOR_AVAILABLE = True
except Exception:
    # Fallback: define minimal ANSI color codes so output remains coloured
    class Fore:
        MAGENTA = '\033[95m'
        WHITE = '\033[97m'
        GREEN = '\033[92m'
        YELLOW = '\033[93m'
        RED = '\033[91m'
        CYAN = '\033[96m'

    class Back:
        pass

    class Style:
        BRIGHT = '\033[1m'
        RESET_ALL = '\033[0m'

    COLOR_AVAILABLE = True

AMBIGUOUS = set("0Ol1I|`")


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
    for i in range(len(pw_chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        pw_chars[i], pw_chars[j] = pw_chars[j], pw_chars[i]
    return "".join(pw_chars)


def score_password(pw, pools):
    length = len(pw)
    diversity = len(pools)
    # simple heuristic
    score = min(100, int((length - 8) * 4 + diversity * 15 + (len(set(pw)) / length) * 20)) if length >= 8 else 0
    if score < 35:
        label, col = "Weak", "RED"
    elif score < 60:
        label, col = "Medium", "YELLOW"
    elif score < 80:
        label, col = "Strong", "GREEN"
    else:
        label, col = "Very Strong", "CYAN"
    return score, label, col


def ask_yes_no(prompt, default=True):
    yes = "Y/n" if default else "y/N"
    while True:
        ans = input(f"{prompt} ({yes}): ").strip().lower()
        if not ans:
            return default
        if ans in ("y", "yes"):
            return True
        if ans in ("n", "no"):
            return False


def get_int(prompt, min_value=None):
    while True:
        try:
            v = int(input(prompt).strip())
            if min_value is not None and v < min_value:
                print(f"Please enter a number >= {min_value}.")
                continue
            return v
        except ValueError:
            print("Please enter a valid integer.")


def get_int_default(prompt, default, min_value=None):
    """Read an integer but accept empty input to return default."""
    while True:
        s = input(f"{prompt} [{default}]: ").strip()
        if not s:
            return default
        try:
            v = int(s)
            if min_value is not None and v < min_value:
                print(f"Please enter a number >= {min_value}.")
                continue
            return v
        except ValueError:
            print("Please enter a valid integer.")


def ask_mode():
    while True:
        ans = input("Choose mode — simple (s) / advanced (a) [s]: ").strip().lower()
        if not ans or ans.startswith('s'):
            return 'simple'
        if ans.startswith('a'):
            return 'advanced'
        print("Enter 's' for simple or 'a' for advanced.")


def generate_simple(length):
    """Generate a short, human-friendly password (consonant-vowel pattern).
    Uses lowercase letters and a couple of digits if length > 6."""
    consonants = "bcdfghjklmnpqrstvwxyz"
    vowels = "aeiou"
    pw = []
    for i in range(length):
        if i % 2 == 0:
            pw.append(secrets.choice(consonants))
        else:
            pw.append(secrets.choice(vowels))
    # If length allows, append 1-2 digits at end for extra entropy
    if length >= 6:
        digits_to_add = min(2, max(0, length - 4))
        for i in range(digits_to_add):
            pw[-(i+1)] = secrets.choice(string.digits)
    return "".join(pw)


def main():
    tts = pyttsx3.init() if TTS_AVAILABLE else None
    accent = Fore.MAGENTA if COLOR_AVAILABLE else ""
    primary = Fore.WHITE if COLOR_AVAILABLE else ""
    success = Fore.GREEN if COLOR_AVAILABLE else ""
    warn = Fore.YELLOW if COLOR_AVAILABLE else ""
    danger = Fore.RED if COLOR_AVAILABLE else ""

    header = f"{accent}🔐 SecureGen — CLI Password Generator{Style.RESET_ALL}" if COLOR_AVAILABLE else "SecureGen — CLI Password Generator"
    print("""
{hdr}
""".format(hdr=header))
    if tts:
        try:
            tts.say("Welcome to Secure Gen. Command line password generator.")
            tts.runAndWait()
        except Exception:
            pass
    while True:
        mode = ask_mode()
        if mode == 'simple':
            length = get_int_default("Enter desired password length (minimum 6)", 8, min_value=6)
        else:
            length = get_int("Enter desired password length (minimum 8): ", min_value=8)
        if mode == 'simple':
            # simple defaults: lowercase + digits, no symbols, exclude ambiguous
            use_upper = False
            use_lower = True
            use_digits = True
            use_symbols = False
            exclude_ambig = True
            try:
                pw = generate_simple(length)
            except Exception as e:
                print("Error generating password:", e)
                continue
            pools = build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambig)
        else:
            print("Select character types to include (choose at least 2):")
            use_upper = ask_yes_no("Include uppercase letters (A-Z)?", default=True)
            use_lower = ask_yes_no("Include lowercase letters (a-z)?", default=True)
            use_digits = ask_yes_no("Include digits (0-9)?", default=True)
            use_symbols = ask_yes_no("Include symbols (e.g. !@#)?", default=False)

            selected = sum([use_upper, use_lower, use_digits, use_symbols])
            if selected < 2:
                print("Please select at least two character types.")
                continue

            exclude_ambig = ask_yes_no("Exclude ambiguous characters (0, O, l, 1, |)?", default=False)

            pools = build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambig)
            try:
                pw = generate_password(length, pools)
            except ValueError as e:
                print("Error:", e)
                continue
        score, label, col = score_password(pw, pools)
        color_map = {
            "RED": danger,
            "YELLOW": warn,
            "GREEN": success,
            "CYAN": Fore.CYAN if COLOR_AVAILABLE else ""
        }
        col_code = color_map.get(col, primary)

        # Print a neat selection summary
        print()
        print(Style.BRIGHT + primary + "Selected: " + Style.RESET_ALL, end="")
        types = []
        if use_upper: types.append("UPPER")
        if use_lower: types.append("lower")
        if use_digits: types.append("digits")
        if use_symbols: types.append("symbols")
        print(", ".join(types) + f" | length={length} | exclude_ambig={exclude_ambig}")

        # Boxed password output
        print()
        pw_box = f" {pw} "
        box_width = max(len(pw_box), 20)
        print(primary + Style.BRIGHT + "╔" + "═" * box_width + "╗")
        print(primary + Style.BRIGHT + "║" + pw_box.center(box_width) + "║")
        print(primary + Style.BRIGHT + "╚" + "═" * box_width + "╝" + Style.RESET_ALL)

        # Strength bar
        def render_strength_bar(score):
            total = 20
            filled = int((score / 100) * total)
            bar = "".join(["█" for _ in range(filled)]) + "".join(["░" for _ in range(total - filled)])
            return bar

        bar = render_strength_bar(score)
        print()
        print(f"Strength: {col_code}{label}{Style.RESET_ALL}  ({score}/100)")
        print(col_code + render_strength_bar(score) + Style.RESET_ALL)

        if TTS_AVAILABLE and tts:
            try:
                tts.say(f"Generated password. Strength {label}.")
                tts.runAndWait()
            except Exception:
                pass

        if CLIP_AVAILABLE:
            try:
                pyperclip.copy(pw)
                print("Password copied to clipboard.")
            except Exception:
                print("pyperclip installed but copy failed.")

        again = ask_yes_no("Generate another password?", default=False)
        if not again:
            print("Goodbye.")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled by user.")
        sys.exit(0)
