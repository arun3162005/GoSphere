import uuid
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from backend.auth import create_access_token, get_current_user, hash_password, verify_password
from backend.config import UPLOAD_DIR
from backend.database import get_db
from backend.schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest):
    if req.role not in ("customer", "operator"):
        raise HTTPException(status_code=400, detail="Role must be customer or operator")
    pw_hash = hash_password(req.password)
    with get_db() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT user_id FROM users WHERE email = %s", (req.email,))
        if cur.fetchone():
            cur.close()
            raise HTTPException(status_code=409, detail="Email already registered")
        cur.execute(
            "INSERT INTO users (full_name, email, password_hash, role, phone) VALUES (%s, %s, %s, %s, %s)",
            (req.full_name, req.email, pw_hash, req.role, req.phone),
        )
        conn.commit()
        user_id = cur.lastrowid
        cur.close()
    token = create_access_token(user_id, req.email, req.role)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "user_id": user_id,
            "full_name": req.full_name,
            "email": req.email,
            "role": req.role,
            "kyc_status": "unsubmitted",
        },
    }


@router.post("/login")
def login(req: LoginRequest):
    with get_db() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT user_id, full_name, email, password_hash, role, phone, kyc_doc_type, kyc_doc_url, kyc_status, driving_license_status, govt_id_doc_type, govt_id_status, permit_status, driving_license_url, govt_id_url, operator_permit_url "
            "FROM users WHERE email = %s",
            (req.email,),
        )
        user = cur.fetchone()
        cur.close()
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user["user_id"], user["email"], user["role"])
    user.pop("password_hash", None)
    return {"access_token": token, "token_type": "bearer", "user": user}


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return current_user


@router.post("/kyc")
async def submit_kyc(
    kyc_doc_type: str = Form(...),
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    allowed = {"Driving_License", "Aadhaar", "Passport", "GST_Certificate"}
    if kyc_doc_type not in allowed:
        raise HTTPException(status_code=422, detail="Choose a supported identity or operator permit document")
    if kyc_doc_type == "GST_Certificate" and current_user["role"] != "operator":
        raise HTTPException(status_code=403, detail="Operator permits can only be submitted by operator accounts")
    if kyc_doc_type != "GST_Certificate" and current_user["role"] == "operator":
        raise HTTPException(status_code=403, detail="Submit the operator permit for this account")
    content = await file.read()
    if not content or len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Upload a document smaller than 10 MB")
    if file.content_type not in ("application/pdf", "image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=415, detail="Upload a PDF, JPG, PNG, or WebP document")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "document.pdf").suffix.lower()
    filename = f"doc_{current_user['user_id']}_{uuid.uuid4().hex[:12]}{ext}"
    (UPLOAD_DIR / filename).write_bytes(content)
    url = f"/uploads/kyc/{filename}"
    with get_db() as conn:
        cur = conn.cursor()
        if kyc_doc_type == "Driving_License":
            cur.execute("UPDATE users SET driving_license_url=%s,driving_license_status='pending',kyc_doc_type=%s,kyc_doc_url=%s,kyc_status='pending' WHERE user_id=%s", (url,kyc_doc_type,url,current_user["user_id"]))
        elif kyc_doc_type in ("Aadhaar", "Passport"):
            cur.execute("UPDATE users SET govt_id_doc_type=%s,govt_id_url=%s,govt_id_status='pending',kyc_doc_type=%s,kyc_doc_url=%s,kyc_status='pending' WHERE user_id=%s", (kyc_doc_type,url,kyc_doc_type,url,current_user["user_id"]))
        else:
            cur.execute("UPDATE users SET operator_permit_url=%s,permit_status='pending',kyc_doc_type=%s,kyc_doc_url=%s,kyc_status='pending' WHERE user_id=%s", (url,kyc_doc_type,url,current_user["user_id"]))
        conn.commit();cur.close()
    return {"message":"Document submitted for GoSphere review","document_type":kyc_doc_type,"document_status":"pending","document_url":url}


@router.get("/kyc/{user_id}")
def read_kyc_document(user_id: int, doc_type: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin" and current_user["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="You cannot view this identity document")
    columns = {
        "Driving_License": "driving_license_url",
        "Aadhaar": "govt_id_url",
        "Passport": "govt_id_url",
        "GST_Certificate": "operator_permit_url",
    }
    if doc_type not in columns:
        raise HTTPException(status_code=422, detail="Unsupported document type")
    with get_db() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT {columns[doc_type]} AS document_url FROM users WHERE user_id=%s", (user_id,))
        row = cur.fetchone()
        cur.close()
    if not row or not row["document_url"]:
        raise HTTPException(status_code=404, detail="Identity document not found")
    path = (UPLOAD_DIR / Path(row["document_url"]).name).resolve()
    if not path.is_relative_to(UPLOAD_DIR.resolve()) or not path.is_file():
        raise HTTPException(status_code=404, detail="Identity document not found")
    return FileResponse(path, filename=path.name, content_disposition_type="inline")
