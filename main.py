import os
import base64
import uuid
from datetime import datetime
from fastapi import FastAPI, Body, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI(title="Signature API", version="1.0")

# Secure CORS
raw = os.getenv("FRONTEND_ORIGINS", "")
if raw.strip():
    allowed_origins = [o.strip() for o in raw.split(",") if o.strip()]
else:
    allowed_origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

SAVE_DIR = "signatures"
os.makedirs(SAVE_DIR, exist_ok=True)

@app.post("/upload_signature/")
async def upload_signature(signature: str = Body(..., embed=True), request: Request = None):
    try:
        if not signature.startswith("data:image/png;base64,"):
            return JSONResponse({"error": "Invalid image format"}, status_code=400)

        header, data = signature.split(",", 1)
        img_data = base64.b64decode(data)

        filename = f"signature_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.png"
        filepath = os.path.join(SAVE_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(img_data)

        return {
            "message": "Signature saved successfully",
            "filename": filename,
            "filepath": filepath,
            "client_ip": request.client.host if request else "unknown",
        }
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.get("/")
def root():
    return {"message": "Signature API is running"}
