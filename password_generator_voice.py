from pathlib import Path
import runpy
import sys

project_dir = Path(__file__).resolve().parent / "Python-Task3-PasswordGenerator"
script_path = project_dir / "password_generator_voice.py"

if not script_path.exists():
    raise FileNotFoundError(f"Could not find script: {script_path}")

sys.path.insert(0, str(project_dir))
runpy.run_path(str(script_path), run_name="__main__")
