@echo off
where python >nul 2>&1 || (
  echo Python not found in PATH. Activate your venv or install Python.
  exit /b 1
)

echo Running Voice Assistant (Python-Task1-VoiceAssistant)...
cd "Python-Task1-VoiceAssistant"
python main.py
cd ..
pause

echo Running BMI Calculator (Python-Task2-BMICalculator)...
cd "Python-Task2-BMICalculator"
python main.py
cd ..
pause

echo Running Password Generator (Python-Task3-Random Password Generator)...
cd "Python-Task3-Random Password Generator"
python "password_generator_cli.py"
cd ..

echo All done.
pause
