# Runs the three projects sequentially (Windows PowerShell)
$python = "python"
if (-not (Get-Command $python -ErrorAction SilentlyContinue)) {
    Write-Error "Python not found in PATH. Activate your venv or install Python."
    exit 1
}

Write-Host "Running Voice Assistant (Python-Task1-VoiceAssistant)..."
Push-Location "./Python-Task1-VoiceAssistant"
& $python "main.py"
Pop-Location
Read-Host "Press Enter to continue to BMI Calculator..."

Write-Host "Running BMI Calculator (Python-Task2-BMICalculator)..."
Push-Location "./Python-Task2-BMICalculator"
& $python "main.py"
Pop-Location
Read-Host "Press Enter to continue to Password Generator..."

Write-Host "Running Password Generator (Python-Task3-Random Password Generator)..."
Push-Location "./Python-Task3-Random Password Generator"
& $python "password_generator_cli.py"
Pop-Location

Write-Host "All done."
