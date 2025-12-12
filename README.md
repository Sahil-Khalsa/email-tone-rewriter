# Email Tone Rewriter API ✉️

Email Tone Rewriter is a FastAPI-based service that rewrites emails into different tones
while preserving their original meaning and key details.

It provides:

- A **REST API** for programmatic use (`/rewrite`)
- A simple **web UI** served at the root path (`/`) so non-technical users can try it easily

---

## 🔍 Overview

The service is designed to:

- Help you quickly adjust email tone:
  - formal, neutral, casual, concise, friendly, assertive
- Keep important details intact:
  - names, dates, times, key information
- Optionally explain the main changes in plain language

Typical use cases:

- Making informal emails more professional
- Softening overly direct messages
- Making long emails more concise
- Turning vague messages into clearer, more assertive ones

---

## 🧰 Tech Stack

- **Language:** Python 3.9+
- **Web framework:** FastAPI
- **Server:** Uvicorn
- **LLM integration:** OpenAI Chat Completions API (`openai` Python SDK)
- **Config:** `python-dotenv` for environment management

---

## 📁 Project Structure

```text
email-tone-rewriter-api/
├── main.py         # FastAPI app: API endpoints + HTML UI at "/"
├── schemas.py      # Pydantic models for request/response
├── services.py     # OpenAI client wrapper and rewrite logic
├── requirements.txt
├── .env            # environment variables 
└── README.md
```

**main.py**

- Defines:
  - `GET /health` – basic health check
  - `POST /rewrite` – main email tone rewriting endpoint
  - `GET /` – HTML UI for interactive use in the browser

**schemas.py**

- Contains:
  - `RewriteRequest` – request payload for `/rewrite`
  - `RewriteResponse` – response model for `/rewrite`

**services.py**

- Handles:
  - OpenAI client initialization
  - Prompt building
  - Parsing and formatting of model output

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/email-tone-rewriter.git
cd email-tone-rewriter
```

Replace `<your-username>` with your GitHub username or organization.

---

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv .venv
.\.venv\Scripts\Activate
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

`requirements.txt` includes:

```text
fastapi
uvicorn[standard]
python-dotenv
openai
pydantic
```

---

### 4. Configure environment variables

Create a `.env` file based on the example:

```bash
cp .env.example .env
```

Then edit `.env` and set your OpenAI API key:

```text
OPENAI_API_KEY=sk-xxxxxx_your_real_key_here
```

Make sure `.env` is listed in `.gitignore` and is **not** committed to version control.

---

### 5. Run the application

Start the development server:

```bash
uvicorn main:app --reload
```

You should see output similar to:

```text
Uvicorn running on http://127.0.0.1:8000
```

---

## ▶️ Using the Web UI (Root `/`)

The updated `main.py` serves a simple HTML UI at the root path.

1. Open your browser and go to:

   ```text
   http://127.0.0.1:8000
   ```

2. You’ll see:
   - A text area for **Original email**
   - A **Tone** dropdown:
     - neutral, formal, casual, concise, friendly, assertive
   - Optional **Language** input (e.g., `en`, `de`, `hi`; empty = keep original)
   - Checkbox: **Include short explanation of changes**
   - Button: **“🔁 Rewrite email”**
   - Result section with:
     - Rewritten email
     - Explanation of changes

3. Flow:
   - Paste your email text
   - Choose desired tone
   - Adjust options if needed
   - Click **Rewrite email**
   - Read/Copy the rewritten result and explanation

This UI calls the `/rewrite` endpoint behind the scenes using `fetch()`.

---

## 🧪 Using the API Directly

### 1. Health Check – `GET /health`

Quick way to confirm the service is running:

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{
  "status": "ok"
}
```

---

### 2. Rewrite Endpoint – `POST /rewrite`

**Endpoint:**

```text
POST /rewrite
Content-Type: application/json
```

**Request body (`RewriteRequest`):**

```json
{
  "text": "hey, can you send me the report asap? I kind of need it soon.",
  "tone": "formal",
  "include_explanation": true,
  "language": "en"
}
```

- `text` (string, required): original email text
- `tone` (string, required): one of  
  `["formal", "neutral", "casual", "concise", "friendly", "assertive"]`
- `include_explanation` (bool, required): whether to return a short explanation
- `language` (string, optional): language code; if omitted, keep original language

**Example with `curl`:**

```bash
curl -X POST "http://127.0.0.1:8000/rewrite"   -H "Content-Type: application/json"   -d '{
    "text": "hey, can you send me the report asap? I kind of need it soon.",
    "tone": "formal",
    "include_explanation": true,
    "language": "en"
  }'
```

**Response (`RewriteResponse`):**

```json
{
  "rewritten_text": "Hello, could you please send me the report at your earliest convenience? I need it to proceed with the next steps.",
  "tone": "formal",
  "language": "en",
  "explanation": "Made the message more polite and professional while keeping the urgency clear."
}
```

---

### 3. Example Python client

```python
import requests

url = "http://127.0.0.1:8000/rewrite"

payload = {
    "text": "Hey, just checking if you finished the presentation. Let me know when it's ready.",
    "tone": "formal",
    "include_explanation": True,
    "language": "en"
}

response = requests.post(url, json=payload)
print(response.status_code)
print(response.json())
```

---

## 🧠 Internal Design

### Request/Response Models (`schemas.py`)

```python
ToneType = Literal["formal", "neutral", "casual", "concise", "friendly", "assertive"]

class RewriteRequest(BaseModel):
    text: str
    tone: ToneType = "neutral"
    include_explanation: bool = True
    language: Optional[str] = None

class RewriteResponse(BaseModel):
    rewritten_text: str
    tone: ToneType
    language: Optional[str] = None
    explanation: Optional[str] = None
```

### Service Logic (`services.py`)

- Builds a structured prompt for the LLM
- Asks the model to return JSON with:
  - `rewritten_text`
  - `explanation`
- Attempts to parse JSON; falls back gracefully if the model doesn’t obey exactly
- Returns a `RewriteResponse` object to the FastAPI route

### UI (`GET /` in `main.py`)

- Returns a complete HTML page via `HTMLResponse`
- Uses plain JavaScript `fetch("/rewrite", { ... })` to call the API
- Shows status messages and results in nicely styled boxes

---

## ⚠️ Limitations

- Relies entirely on the OpenAI API:
  - Network failures or API key issues will break functionality
- Does not:
  - Authenticate users
  - Store any messages or history
  - Validate factual correctness in emails
- The tone and style depend on:
  - Model behavior
  - Prompt instructions
  - Future model updates

---

## 🔧 Possible Extensions

Potential future improvements:

- Add authentication (API keys or OAuth) for multi-user scenarios
- Log requests/responses (minus sensitive content) for monitoring
- Add more tone presets (e.g., empathetic, direct-but-polite)
- Add a dedicated frontend (React/Next.js) consuming the `/rewrite` API
- Provide presets for:
  - Follow-ups
  - First outreach
  - Status updates
  - Escalation emails

---

## 📄 License

```text
MIT License

Copyright (c) 2025 <Your Name>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights  
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell  
copies of the Software, and to permit persons to whom the Software is  
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in  
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR  
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,  
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE  
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER  
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,  
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN  
THE SOFTWARE.
```