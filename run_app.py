import subprocess
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FASTAPI_APP = os.path.join(BASE_DIR, "app", "main.py")
STREAMLIT_APP = os.path.join(BASE_DIR, "app", "dashboard.py")

# Check files exist
for file in [FASTAPI_APP, STREAMLIT_APP]:
    if not os.path.isfile(file):
        print(f"❌ File not found: {file}")
        sys.exit(1)

# Launch FastAPI
subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--reload"])
print("🚀 FastAPI → http://127.0.0.1:8000")

# Launch Streamlit
subprocess.Popen([sys.executable, "-m", "streamlit", "run", STREAMLIT_APP])
print("🚀 Streamlit → http://localhost:8501")
