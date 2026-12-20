// DSV AI Voice Assistant V1 - browser client (WebRTC + OpenAI Realtime)
// API key never reaches the browser: backend /api/session gives a short-lived client secret.

const API_BASE = import.meta.env.VITE_API_BASE || "";
const REALTIME_CALLS_URL = "https://api.openai.com/v1/realtime/calls";

const $ = (id) => document.getElementById(id);
const startBtn = $("startBtn");
const stopBtn = $("stopBtn");
const muteBtn = $("muteBtn");
const statusEl = $("status");
const dot = $("dot");
const transcriptEl = $("transcript");
const remoteAudio = $("remoteAudio");
const modeBtns = [...document.querySelectorAll(".mode")];
const codeRow = $("codeRow");
const accessCode = $("accessCode");

let mode = "personal";
let pc = null;
let dc = null;
let micStream = null;
let muted = false;
const aiBubbles = new Map(); // response item id -> element
const userBubbles = new Map(); // input item id -> element

// ---------- UI helpers ----------
function setStatus(text, state = "") {
  statusEl.textContent = text;
  dot.className = "dot" + (state ? " " + state : "");
}

function clearEmpty() {
  const e = transcriptEl.querySelector(".empty");
  if (e) e.remove();
}

function addBubble(kind, text = "") {
  clearEmpty();
  const el = document.createElement("div");
  el.className = "msg " + kind;
  if (kind !== "sys") {
    const who = document.createElement("span");
    who.className = "who";
    who.textContent = kind === "user" ? "நீங்கள்" : "DSV உதவியாளர்";
    el.appendChild(who);
  }
  const body = document.createElement("span");
  body.className = "body";
  body.textContent = text;
  el.appendChild(body);
  transcriptEl.appendChild(el);
  transcriptEl.scrollTop = transcriptEl.scrollHeight;
  return el;
}

function setBubbleText(el, text) {
  el.querySelector(".body").textContent = text;
  transcriptEl.scrollTop = transcriptEl.scrollHeight;
}

function setRunning(running) {
  startBtn.disabled = running;
  stopBtn.disabled = !running;
  muteBtn.disabled = !running;
  modeBtns.forEach((b) => (b.disabled = running));
}

// ---------- Mode selection ----------
modeBtns.forEach((btn) =>
  btn.addEventListener("click", () => {
    mode = btn.dataset.mode;
    modeBtns.forEach((b) => {
      const on = b === btn;
      b.classList.toggle("active", on);
      b.setAttribute("aria-checked", String(on));
    });
  })
);

// ---------- Realtime events ----------
function handleEvent(ev) {
  switch (ev.type) {
    case "input_audio_buffer.speech_started":
      setStatus("கேட்கிறது…", "live");
      break;
    case "input_audio_buffer.speech_stopped":
      setStatus("யோசிக்கிறது…", "busy");
      break;

    // User speech transcript
    case "conversation.item.input_audio_transcription.delta": {
      let el = userBubbles.get(ev.item_id);
      if (!el) { el = addBubble("user"); userBubbles.set(ev.item_id, el); el.dataset.t = ""; }
      el.dataset.t += ev.delta || "";
      setBubbleText(el, el.dataset.t);
      break;
    }
    case "conversation.item.input_audio_transcription.completed": {
      let el = userBubbles.get(ev.item_id);
      if (!el) { el = addBubble("user"); userBubbles.set(ev.item_id, el); }
      setBubbleText(el, (ev.transcript || "").trim() || "(குரல்)");
      break;
    }

    // Assistant speech transcript (GA + beta event names)
    case "response.output_audio_transcript.delta":
    case "response.audio_transcript.delta": {
      let el = aiBubbles.get(ev.item_id);
      if (!el) { el = addBubble("ai"); aiBubbles.set(ev.item_id, el); el.dataset.t = ""; }
      el.dataset.t += ev.delta || "";
      setBubbleText(el, el.dataset.t);
      setStatus("பேசுகிறது…", "live");
      break;
    }
    case "response.output_audio_transcript.done":
    case "response.audio_transcript.done": {
      const el = aiBubbles.get(ev.item_id);
      if (el && ev.transcript) setBubbleText(el, ev.transcript);
      break;
    }
    case "response.done":
      setStatus(muted ? "Mute செய்யப்பட்டுள்ளது" : "கேட்கத் தயார்", "live");
      break;

    case "error":
      console.error("Realtime error", ev);
      addBubble("sys", "பிழை: " + (ev.error?.message || "தெரியவில்லை"));
      break;
  }
}

// ---------- Start / stop ----------
async function start() {
  setRunning(true);
  setStatus("இணைக்கிறது…", "busy");
  try {
    // 1. Short-lived client secret from our backend
    const headers = { "Content-Type": "application/json" };
    if (accessCode.value) headers["X-Access-Code"] = accessCode.value;
    const r = await fetch(`${API_BASE}/api/session`, {
      method: "POST",
      headers,
      body: JSON.stringify({ mode }),
    });
    if (r.status === 401) {
      codeRow.hidden = false;
      throw new Error("அணுகல் குறியீடு தேவை / தவறு");
    }
    const s = await r.json();
    if (!r.ok) throw new Error(s.detail || "Session உருவாக்க முடியவில்லை");

    // 2. Microphone
    micStream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });

    // 3. WebRTC peer connection
    pc = new RTCPeerConnection();
    pc.ontrack = (e) => { remoteAudio.srcObject = e.streams[0]; };
    pc.onconnectionstatechange = () => {
      if (["failed", "disconnected", "closed"].includes(pc?.connectionState)) {
        if (pc) { addBubble("sys", "இணைப்பு துண்டிக்கப்பட்டது"); stop(); }
      }
    };
    micStream.getTracks().forEach((t) => pc.addTrack(t, micStream));

    dc = pc.createDataChannel("oai-events");
    dc.onmessage = (m) => { try { handleEvent(JSON.parse(m.data)); } catch {} };
    dc.onopen = () => {
      setStatus("கேட்கத் தயார் — பேசுங்கள்", "live");
      addBubble("sys", mode === "personal" ? "தனிப்பட்ட உதவியாளர் இணைந்தது" : "அழைப்பு முகவர் இணைந்தது");
      // Ask the assistant to greet first
      dc.send(JSON.stringify({ type: "response.create" }));
    };

    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);

    const sdpRes = await fetch(REALTIME_CALLS_URL, {
      method: "POST",
      body: offer.sdp,
      headers: {
        Authorization: `Bearer ${s.client_secret}`,
        "Content-Type": "application/sdp",
      },
    });
    if (!sdpRes.ok) throw new Error("OpenAI இணைப்பு தோல்வி (" + sdpRes.status + ")");
    await pc.setRemoteDescription({ type: "answer", sdp: await sdpRes.text() });
  } catch (err) {
    console.error(err);
    const msg = err.name === "NotAllowedError" ? "Microphone அனுமதி மறுக்கப்பட்டது" : err.message;
    addBubble("sys", "பிழை: " + msg);
    stop(true);
    setStatus(msg, "err");
  }
}

function stop(keepStatus = false) {
  try { dc?.close(); } catch {}
  try { pc?.getSenders().forEach((s) => s.track?.stop()); pc?.close(); } catch {}
  micStream?.getTracks().forEach((t) => t.stop());
  pc = null; dc = null; micStream = null;
  muted = false;
  muteBtn.classList.remove("on");
  muteBtn.textContent = "🔇 Mute";
  remoteAudio.srcObject = null;
  aiBubbles.clear(); userBubbles.clear();
  setRunning(false);
  if (keepStatus !== true) setStatus("நிறுத்தப்பட்டது");
}

function toggleMute() {
  if (!micStream) return;
  muted = !muted;
  micStream.getAudioTracks().forEach((t) => (t.enabled = !muted));
  muteBtn.classList.toggle("on", muted);
  muteBtn.textContent = muted ? "🎙️ Unmute" : "🔇 Mute";
  setStatus(muted ? "Mute செய்யப்பட்டுள்ளது" : "கேட்கத் தயார்", muted ? "busy" : "live");
}

startBtn.addEventListener("click", start);
stopBtn.addEventListener("click", () => stop());
muteBtn.addEventListener("click", toggleMute);

$("clearBtn").addEventListener("click", () => {
  transcriptEl.innerHTML = '<p class="empty">உரையாடல் அழிக்கப்பட்டது.</p>';
});
$("copyBtn").addEventListener("click", async () => {
  const lines = [...transcriptEl.querySelectorAll(".msg")].map((m) => {
    const who = m.querySelector(".who")?.textContent;
    const body = m.querySelector(".body")?.textContent || "";
    return who ? `${who}: ${body}` : `[${body}]`;
  });
  try { await navigator.clipboard.writeText(lines.join("\n")); setStatus("உரையாடல் நகலெடுக்கப்பட்டது"); }
  catch { setStatus("நகலெடுக்க முடியவில்லை", "err"); }
});

// Check backend + whether an access code is needed
fetch(`${API_BASE}/api/health`)
  .then((r) => r.json())
  .then((h) => {
    if (h.access_code_required) codeRow.hidden = false;
    if (!h.key_configured) setStatus("Backend-ல் OPENAI_API_KEY இல்லை", "err");
  })
  .catch(() => setStatus("Backend இயங்கவில்லை (port 8000)", "err"));
