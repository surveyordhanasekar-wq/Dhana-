# DSV AI Voice Assistant V1 – தமிழ் Prototype

Browser / மொபைல் browser-ல் microphone மூலம் தமிழில் பேசும் AI குரல் உதவியாளர்.
இது இன்னும் தொலைபேசி எண் அழைப்பு (live phone call) அமைப்பு அல்ல. அதற்கு கடைசி பகுதியைப் பார்க்கவும்.

## ⚡ எளிய வழி (Windows) — ஒரே double-click
1. இந்த zip-ஐ விரிக்கவும் (Extract All).
2. Python இல்லையென்றால் python.org-லிருந்து install செய்யவும் — **"Add Python to PATH"** tick செய்யவும்.
3. **START.bat**-ஐ double-click செய்யவும். முதல் முறை Notepad திறக்கும்: `OPENAI_API_KEY=` பின்னால் உங்கள் key-ஐ paste செய்து Save செய்யவும்.
4. 1–2 நிமிடத்தில் browser-ல் http://localhost:8000 தானாகத் திறக்கும் → **பேசத் தொடங்கு**.
Node.js தேவையில்லை — frontend ஏற்கனவே build செய்யப்பட்டுள்ளது.

## இதில் உள்ளவை
- **இரண்டு பயன்முறைகள்:** தனிப்பட்ட உதவியாளர் (உங்களுக்கான வேலைக் குறிப்புகள், desk-check நினைவூட்டல்) / அழைப்பு முகவர் (வாடிக்கையாளர், workshop, insurer உடன் பேசி விவரங்கள் குறித்தல்)
- தமிழ்-முதன்மை வழிமுறைகள் (`backend/prompts.py`) — OTP/வங்கி விவரம் கேட்காது, claim தொகையை உறுதியளிக்காது, தேவைப்பட்டால் "தனசேகர் சார் தொடர்பு கொள்வார்"
- OpenAI Realtime (WebRTC) மூலம் microphone + speaker உரையாடல்
- இருபுறமும் எழுத்து வடிவ உரையாடல் (transcript), நகலெடு / அழி வசதி
- Mute / நிறுத்து பொத்தான்கள், மொபைலுக்கு ஏற்ற வடிவமைப்பு
- API key backend-ல் மட்டும்; browser-க்கு 10 நிமிடம் மட்டுமே செல்லும் client secret
- விருப்பத்தேர்வு: `APP_ACCESS_CODE` மூலம் எளிய அணுகல் குறியீடு

## கோப்பு அமைப்பு
```
dsv-voice-assistant/
├── backend/
│   ├── main.py          # FastAPI: /api/health, /api/session
│   ├── prompts.py       # தமிழ் வழிமுறைகள் (இங்கே மாற்றலாம்)
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── src/main.js      # WebRTC + Realtime events
│   ├── src/style.css
│   ├── package.json
│   └── vite.config.js   # /api → localhost:8000 proxy
└── README_TAMIL.md
```

## தேவைகள்
- Python 3.10+
- Node.js 20+
- Realtime API அணுகலும் billing-உம் உள்ள OpenAI API project
- Microphone-க்கு HTTPS (local development-க்கு `localhost` போதும்)

## 1. Backend அமைத்தல்
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```
`.env.example`-ஐ `.env` என நகலெடுத்து `OPENAI_API_KEY` சேர்க்கவும்.
```bash
uvicorn main:app --reload --port 8000
```
சரிபார்க்க: http://localhost:8000/api/health → `"key_configured": true` வர வேண்டும்.

## 2. Frontend அமைத்தல்
புதிய terminal:
```bash
cd frontend
npm install
npm run dev
```
Vite காட்டும் local URL-ஐ (பொதுவாக http://localhost:5173) browser-ல் திறந்து, பயன்முறையைத் தேர்ந்தெடுத்து, **பேசத் தொடங்கு** அழுத்தி microphone அனுமதி கொடுக்கவும்.

## 3. ஒரே server-ல் இயக்குதல் (production)
```bash
cd frontend && npm run build      # frontend/dist உருவாகும்
cd ../backend && uvicorn main:app --host 0.0.0.0 --port 8000
```
Backend தானாகவே `frontend/dist`-ஐ வழங்கும். மொபைலில் microphone வேலை செய்ய HTTPS domain (எ.கா. reverse proxy + SSL) அவசியம். `ALLOWED_ORIGINS`-ல் உங்கள் domain-ஐச் சேர்க்கவும்.

## 4. மாற்றங்கள் செய்ய
- **பேசும் முறை / விதிகள்:** `backend/prompts.py`
- **Model / குரல்:** `.env`-ல் `REALTIME_MODEL`, `REALTIME_VOICE` (OpenAI ஆவணத்தில் உள்ள தற்போதைய பெயர்களைச் சரிபார்க்கவும்)
- **அமைதி நேரம் (பேசி முடித்ததாகக் கருதும் இடைவெளி):** `main.py`-ல் `silence_duration_ms`

## 5. பாதுகாப்பு
- `OPENAI_API_KEY`-ஐ frontend-ல் ஒருபோதும் வைக்க வேண்டாம்; `.env`-ஐ Git-ல் commit செய்ய வேண்டாம் (`.gitignore` ஏற்கனவே உள்ளது).
- Production-ல் சரியான login, rate limit, HTTPS, audit log, தரவு வைத்திருக்கும் கொள்கை சேர்க்கவும் — `APP_ACCESS_CODE` ஒரு எளிய தடை மட்டுமே.
- உண்மையான வாடிக்கையாளர் தகவல்களை prototype-ல் பயன்படுத்த வேண்டாம்.
- பதிவு/transcription இருந்தால் பேசுபவருக்கு முன்கூட்டியே தெளிவாக அறிவித்து ஒப்புதல் பெறவும்.
- Outbound அழைப்புகளுக்கு DND/ஒப்புதல்/நேர வரம்பு விதிகள் மற்றும் opt-out வசதி அவசியம்.

## 6. தொலைபேசி அழைப்புகள் – அடுத்த கட்டம்
இந்த V1 browser குரல் prototype மட்டுமே. தொலைபேசி அழைப்புகளுக்கு:
1. இந்தியாவில் ஆதரிக்கப்படும் SIP trunk / telephony provider மற்றும் business number தேர்வு.
2. Provider-ல் inbound webhook மற்றும் outbound calling அனுமதி அமைத்தல்.
3. OpenAI Realtime SIP call flow-ஐ backend-ல் இணைத்தல் (`prompts.py`-ஐ அப்படியே மீண்டும் பயன்படுத்தலாம்).
4. அழைப்பவர் அடையாளம்/claim அணுகல் சோதனை, மனிதரிடம் மாற்றுதல், அழைப்பு வரம்பு, ஒப்புதல், audit log.
5. சோதனை எண்ணில் pilot செய்த பிறகே production.

OpenAI Realtime: https://developers.openai.com/api/docs/guides/realtime
OpenAI SIP: https://developers.openai.com/api/docs/guides/voice-sip
