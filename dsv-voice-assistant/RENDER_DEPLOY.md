# Render-ல் deploy செய்ய (மொபைலில் பயன்படுத்த)

Render → **Deploy a Web Service** → GitHub repository: `surveyordhanasekar-wq/Dhana-`

| Field | Value |
|---|---|
| Root Directory | `dsv-voice-assistant` |
| Language | Python 3 |
| Build Command | `pip install -r backend/requirements.txt` |
| Start Command | `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | Free (அல்லது Starter) |

Environment Variables:
- `OPENAI_API_KEY` = உங்கள் புதிய OpenAI key
- `APP_ACCESS_CODE` = நீங்கள் தேர்ந்தெடுக்கும் passcode
- `PYTHON_VERSION` = `3.12.7`

Deploy முடிந்ததும் `https://<பெயர்>.onrender.com`-ஐ மொபைலில் திறந்து, passcode கொடுத்து பேசலாம்.
Windows laptop-ல் இயக்க: `backend/server.py` (கூடுதல் package தேவையில்லை).
