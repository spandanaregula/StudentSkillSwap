STUDENT SKILLSWAP - QUICK START

1. Extract the StudentSkillSwap.zip file.
2. Open the extracted StudentSkillSwap folder in VS Code.
3. Open Terminal > New Terminal.
4. Run:
   py -m venv venv
5. Activate the environment in Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   If activation is blocked, run:
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   Then activate again.
6. Install Flask:
   py -m pip install -r requirements.txt
7. Start the project:
   py app.py
8. Open this address in your browser:
   http://127.0.0.1:5000

Create an account using Register, then login.
The SQLite database file skillswap.db is created automatically.

Features:
- Student registration and login
- Add skills as Teach or Learn
- Browse and search skills
- Send learning requests
- Accept or reject incoming requests
- Dashboard with counts and request status

For a classroom demo, register two accounts in two separate browser sessions
(or log out and log in as the second student) to test requests.
