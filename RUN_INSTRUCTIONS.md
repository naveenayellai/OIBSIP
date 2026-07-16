Run all three projects from the workspace root

PowerShell (recommended):

1. Open PowerShell in the workspace root `C:\Users\navee\Downloads\OBISIP`.
2. Run:

```
./run_all.ps1
```

Command prompt (cmd.exe):

```
run_all.bat
```

Notes:
- Each script runs the project's `main.py` (or `password_generator_cli.py`) from its folder.
- The PowerShell script pauses between runs so you can finish interacting with each app.
- If a virtual environment is required, activate it before running these scripts:

PowerShell example:

```
.\venv\Scripts\Activate.ps1
./run_all.ps1
```
