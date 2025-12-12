# main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from schemas import RewriteRequest, RewriteResponse
from services import rewrite_email

app = FastAPI(
    title="Email Tone Rewriter API",
    description="REST API + simple UI to rewrite emails into different tones using an LLM.",
    version="0.2.0",
)

# Optional CORS (kept for future frontend integrations)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


@app.post("/rewrite", response_model=RewriteResponse, tags=["rewrite"])
def rewrite(req: RewriteRequest):
    try:
        return rewrite_email(req)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Unexpected error occurred.")


@app.get("/", response_class=HTMLResponse, tags=["ui"])
def root_ui():
    """
    Simple HTML UI so users can try the email rewriter from the browser.
    """
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <title>Email Tone Rewriter</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>
            body {
                font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
                margin: 0;
                padding: 0;
                background: #f5f5f7;
                color: #111827;
            }
            .container {
                max-width: 960px;
                margin: 0 auto;
                padding: 32px 16px 48px;
            }
            h1 {
                font-size: 1.8rem;
                margin-bottom: 0.5rem;
            }
            p.subtitle {
                color: #4b5563;
                margin-bottom: 1.5rem;
            }
            .card {
                background: #ffffff;
                border-radius: 12px;
                padding: 20px 20px 24px;
                box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
                margin-bottom: 24px;
            }
            label {
                font-weight: 600;
                font-size: 0.95rem;
                display: block;
                margin-bottom: 6px;
            }
            textarea, select, input[type="text"] {
                width: 100%;
                box-sizing: border-box;
                border-radius: 8px;
                border: 1px solid #d1d5db;
                padding: 8px 10px;
                font-size: 0.95rem;
                font-family: inherit;
                resize: vertical;
                min-height: 80px;
            }
            textarea:focus, select:focus, input[type="text"]:focus {
                outline: none;
                border-color: #2563eb;
                box-shadow: 0 0 0 1px rgba(37, 99, 235, 0.35);
            }
            .row {
                display: flex;
                gap: 16px;
                flex-wrap: wrap;
            }
            .col {
                flex: 1 1 300px;
            }
            .field {
                margin-bottom: 14px;
            }
            .inline {
                display: flex;
                align-items: center;
                gap: 8px;
                margin-bottom: 10px;
            }
            button {
                border: none;
                border-radius: 999px;
                padding: 10px 20px;
                font-size: 0.95rem;
                font-weight: 600;
                cursor: pointer;
                background: #2563eb;
                color: white;
                display: inline-flex;
                align-items: center;
                gap: 8px;
                box-shadow: 0 8px 20px rgba(37, 99, 235, 0.35);
                transition: transform 0.05s ease, box-shadow 0.05s ease, background 0.1s ease;
            }
            button:hover {
                background: #1d4ed8;
                transform: translateY(-1px);
                box-shadow: 0 12px 28px rgba(37, 99, 235, 0.4);
            }
            button:active {
                transform: translateY(0);
                box-shadow: 0 6px 16px rgba(37, 99, 235, 0.3);
            }
            .badge {
                display: inline-block;
                font-size: 0.75rem;
                padding: 2px 8px;
                border-radius: 999px;
                background: #e5e7eb;
                color: #374151;
                margin-left: 6px;
            }
            .status {
                font-size: 0.85rem;
                margin-top: 8px;
                color: #4b5563;
            }
            .status.error {
                color: #b91c1c;
            }
            .status.success {
                color: #15803d;
            }
            pre {
                background: #0f172a;
                color: #e5e7eb;
                padding: 12px;
                border-radius: 8px;
                overflow-x: auto;
                font-size: 0.85rem;
            }
            .output-block {
                margin-bottom: 12px;
            }
            .output-label {
                font-size: 0.9rem;
                font-weight: 600;
                margin-bottom: 4px;
            }
            .output-box {
                background: #f9fafb;
                border-radius: 8px;
                padding: 10px;
                border: 1px solid #e5e7eb;
                white-space: pre-wrap;
                font-size: 0.93rem;
            }
            .footer {
                margin-top: 20px;
                font-size: 0.8rem;
                color: #6b7280;
            }
            @media (max-width: 640px) {
                .container {
                    padding: 20px 12px 32px;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✉️ Email Tone Rewriter</h1>
            <p class="subtitle">
                Paste an email, choose a tone, and get a rewritten version that keeps the meaning but fits the style.
            </p>

            <div class="card">
                <div class="row">
                    <div class="col">
                        <div class="field">
                            <label for="emailInput">Original email</label>
                            <textarea id="emailInput" placeholder="Type or paste your email here..."></textarea>
                        </div>
                    </div>
                    <div class="col">
                        <div class="field">
                            <label for="toneSelect">
                                Tone
                            </label>
                            <select id="toneSelect">
                                <option value="neutral">Neutral (default)</option>
                                <option value="formal">Formal</option>
                                <option value="casual">Casual</option>
                                <option value="concise">Concise</option>
                                <option value="friendly">Friendly</option>
                                <option value="assertive">Assertive</option>
                            </select>
                        </div>
                        <div class="field">
                            <label for="languageInput">
                                Language <span class="badge">optional</span>
                            </label>
                            <input
                                id="languageInput"
                                type="text"
                                placeholder="e.g., en, de, hi (leave empty to keep original language)"
                            />
                        </div>
                        <div class="inline">
                            <input type="checkbox" id="includeExplanation" checked />
                            <label for="includeExplanation" style="margin: 0; font-weight: 500;">
                                Include short explanation of changes
                            </label>
                        </div>
                        <button id="rewriteButton">
                            🔁 Rewrite email
                        </button>
                        <div id="status" class="status"></div>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2 style="font-size: 1.1rem; margin-bottom: 0.75rem;">Result</h2>

                <div class="output-block">
                    <div class="output-label">Rewritten email</div>
                    <div id="outputText" class="output-box">
                        Nothing yet. Rewrite an email to see the result.
                    </div>
                </div>

                <div class="output-block">
                    <div class="output-label">Explanation</div>
                    <div id="outputExplanation" class="output-box">
                        —
                    </div>
                </div>
            </div>

            <div class="footer">
                This is a local demo running on FastAPI. Use the <code>/docs</code> endpoint for the raw API.
            </div>
        </div>

        <script>
            const rewriteButton = document.getElementById("rewriteButton");
            const emailInput = document.getElementById("emailInput");
            const toneSelect = document.getElementById("toneSelect");
            const languageInput = document.getElementById("languageInput");
            const includeExplanation = document.getElementById("includeExplanation");
            const statusEl = document.getElementById("status");
            const outputTextEl = document.getElementById("outputText");
            const outputExplanationEl = document.getElementById("outputExplanation");

            async function callRewrite() {
                const text = emailInput.value.trim();
                const tone = toneSelect.value;
                const language = languageInput.value.trim() || null;
                const includeExp = includeExplanation.checked;

                if (!text) {
                    statusEl.textContent = "Please enter an email to rewrite.";
                    statusEl.className = "status error";
                    return;
                }

                statusEl.textContent = "Sending request...";
                statusEl.className = "status";

                const payload = {
                    text,
                    tone,
                    include_explanation: includeExp,
                    language: language
                };

                try {
                    const response = await fetch("/rewrite", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(payload)
                    });

                    if (!response.ok) {
                        const errData = await response.json().catch(() => ({}));
                        const msg = errData.detail || "Error from server.";
                        statusEl.textContent = "Error: " + msg;
                        statusEl.className = "status error";
                        return;
                    }

                    const data = await response.json();
                    outputTextEl.textContent = data.rewritten_text || "(no text returned)";
                    outputExplanationEl.textContent = data.explanation || "Explanation not requested or not provided.";

                    statusEl.textContent = "Rewritten successfully.";
                    statusEl.className = "status success";
                } catch (err) {
                    console.error(err);
                    statusEl.textContent = "Network or server error.";
                    statusEl.className = "status error";
                }
            }

            rewriteButton.addEventListener("click", function (e) {
                e.preventDefault();
                callRewrite();
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
