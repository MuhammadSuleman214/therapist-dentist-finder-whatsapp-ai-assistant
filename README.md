# Therapist & Dentist Finder — WhatsApp AI Assistant

A WhatsApp-based AI assistant that supports mental health conversations and finds nearby **therapists** and **dentists** using location-based search.

![WhatsApp demo](docs/demo-screenshot.png)

## Overview

Users send a message on WhatsApp and the AI agent decides which tool to use:

- **Mental health guidance** via Ollama (MedGemma)
- **Nearby therapists** via Google Maps
- **Nearby dentists** via Google Maps
- **Emergency call** via Twilio Voice (crisis scenarios)

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI, Uvicorn |
| AI Agent | LangChain, LangGraph, Groq LLM |
| WhatsApp | Twilio WhatsApp API + TwiML webhook |
| Location search | Google **Geocoding API** + Google **Places API** |
| Local LLM | Ollama (MedGemma) |
| Tunneling | ngrok |

## APIs Used

- **Google Geocoding API** — converts area names (e.g. Bahria Town Phase 8, Rawalpindi) into coordinates
- **Google Places API** — finds nearby clinics and fetches name, address, and phone number
- **Groq API** — powers the ReAct agent orchestration
- **Twilio API** — WhatsApp messaging and optional emergency voice calls

## Project Structure

```text
backend/
├── main.py           # FastAPI + POST /whatsapp_ask
├── ai_agent.py       # LangGraph agent + tools
├── tools.py          # MedGemma, Twilio call helpers
├── config.example.py # Copy to config.py and add keys
└── test_location_tool.py
requirements.txt
docs/demo-screenshot.png
```

## Setup

### 1. Install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
copy backend\config.example.py backend\config.py
```

Fill in:

- `GROQ_API_KEY`
- `GOOGLE_MAPS_API_KEY` (Geocoding + Places enabled, billing active)
- Twilio credentials

### 3. Run the backend

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Expose with ngrok (for WhatsApp)

```bash
ngrok http 8000
```

Set Twilio WhatsApp webhook to:

```text
https://YOUR-NGROK-URL/whatsapp_ask
```

Method: **POST**

### 5. Test locally (without WhatsApp)

Open `http://localhost:8000/docs` → **POST /whatsapp_ask**

## Example Queries

- `I need therapists in Bahria Town Phase 8, Rawalpindi, Pakistan`
- `Find dentists near Bahria Town Phase 8, Rawalpindi`
- `Hello, I'm feeling anxious today`

## Disclaimer

This project is for educational and demonstration purposes only. It is **not** a substitute for licensed mental health professionals or emergency services.
