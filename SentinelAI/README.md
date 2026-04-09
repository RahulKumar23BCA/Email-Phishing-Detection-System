# SentinelAI — Email Phishing Detection (Heuristic)

Simple college project demonstrating a heuristic email phishing detector.

Structure
```
SentinelAI/
├── app.py
├── templates/index.html
└── static/style.css
```

Run locally

1. (Optional) create a virtual environment and activate it.

PowerShell:
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. Run the app:
```
python app.py
```

4. Open a browser and visit `http://127.0.0.1:5000`.

Quick one-click demo (recommended for viva)

- Start the app and open the browser in one command:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_demo.ps1
```

- Stop the app (reads PID written by the runner):

```powershell
powershell -ExecutionPolicy Bypass -File .\stop_demo.ps1
```

Notes:
- If your PowerShell execution policy blocks scripts, using the `-ExecutionPolicy Bypass` argument (shown above) runs the script for the current process only.
- `run_demo.ps1` creates a `.venv` (if missing), installs deps, launches `app.py` and opens your default browser to the app.
- `stop_demo.ps1` stops the process started by `run_demo.ps1` and removes the `run_demo.pid` file.

Usage
- Paste full email text into the main input area.
- Click **Run Security Analysis**.
- The right-side result box will turn red for `PHISHING EMAIL` or green for `LEGITIMATE EMAIL`.

Notes
- Detection is heuristic-based (keyword scoring) for demonstration only.
