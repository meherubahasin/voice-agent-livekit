# Hospital Voice Assistant – LiveKit

A real-time voice AI assistant for hospitals, capable of answering queries about doctor schedules, department timings, visiting rules, emergency services, and more — without ever giving medical advice.

Built with **[LiveKit Agents](https://docs.livekit.io/agents/)**, this assistant runs as a serverless worker and joins voice rooms (phone calls, web calls, or in-app voice) to provide instant, spoken responses in natural language.

## Features

- Fully voice-first (phone call → AI assistant → voice reply)
- Looks up doctor OPD/visiting hours
- Provides department information (Emergency, Cardiology, Radiology, Lab, etc.)
- Shares ward visiting rules
- Multilingual VAD + streaming STT/TTS for low latency
- Strict guardrails: never gives medical advice or diagnoses
- Easy to extend with real database/backend

## Tech Stack

| Component            | Technology                                                                 |
|----------------------|-----------------------------------------------------------------------------|
| Framework            | LiveKit Agents (Python)                                                     |
| LLM                  | Groq + OpenAI-compatible OSS model (`openai/gpt-oss-20b`)                  |
| Speech-to-Text       | AssemblyAI Universal Streaming (English)                                    |
| Text-to-Speech       | Cartesia Sonic-3 (voice ID included)                                        |
| Voice Activity Detection | Silero VAD                                                              |
| Noise Cancellation   | Optional (plugin available)                                                 |
| Deployment           | LiveKit Cloud or self-hosted LiveKit Server                                 |

## Project Structure

```
.
├── main.py              # Complete agent code (the file you just saw)
├── .env.example         # Example environment variables
├── requirements.txt     # Python dependencies (generated below)
└── README.md            # This file
```

## Quick Start

### 1. Clone & install dependencies

```bash
git clone https://github.com/yourusername/hospital-voice-assistant.git
cd hospital-voice-assistant

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Create `.env` from the example

```bash
cp .env.example .env
```

Edit `.env` and add your keys:

```env
# LiveKit credentials (get from https://cloud.livekit.io)
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

# Groq (for fast LLM inference)
GROQ_API_KEY=your_groq_key

```

### 3. Run the worker locally

```bash
python main.py
```

### 4. Connect via phone or web

#### Option A – Phone call (using LiveKit SIP or Twilio trunk)

Create a SIP inbound trunk in LiveKit Cloud → Dispatch to an Agent job → the worker will pick it up.

#### Option B – Web demo

Use the official LiveKit Voice Assistant demo and point it to your agent worker:

https://github.com/livekit/agents/tree/main/examples/voice-assistant-web

Just change the worker URL if you're self-hosting.

## Customization

### Add real database instead of fake data

Replace the `fake_db` dictionaries in the tool functions with calls to your hospital management system:

```python
import asyncpg  # or your preferred driver

async def lookup_doctor_schedule(context, doctor_name):
    row = await db.fetchrow("SELECT name, schedule FROM doctors WHERE LOWER(name) = $1", doctor_name.lower())
    ...
```

### Change language / add more tools

Just add new `@function_tool` decorated functions and include them in the `tools=[...]` list when creating the `Agent`.

### Change voice or language

- Update `tts=` parameter in `AgentSession` (Cartesia, ElevenLabs, Azure, etc.)
- Change `stt=` to support other languages (Deepgram, AssemblyAI multilingual, etc.)

## Production Deployment

Recommended ways:

1. LiveKit Cloud Workers (serverless, auto-scale)
2. Docker container on Kubernetes/EC2 with static worker count
3. Fly.io, Render, Railway (with WebSocket support)


