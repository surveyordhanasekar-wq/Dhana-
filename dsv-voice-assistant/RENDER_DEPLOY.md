# Render-ல் deploy செய்ய (மொபைலில் பயன்படுத்த)

கூடுதல் package எதுவும் தேவையில்லை — server Python standard library மட்டுமே பயன்படுத்துகிறது.

| Field | Value |
|---|---|
| Root Directory | (காலியாக விடவும்) |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python dsv-voice-assistant/backend/server.py` |
| Instance Type | Free |

Environment Variables:
- `OPENAI_API_KEY` = உங்கள் புதிய OpenAI key
- `APP_ACCESS_CODE` = நீங்கள் தேர்ந்தெடுக்கும் passcode

Windows laptop-ல்: `backend` folder-ல் `python server.py` (அல்லது DSV_START).
