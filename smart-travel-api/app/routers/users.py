from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ..db import SessionLocal
from .. import models, schemas
from ..auth import hash_pw, verify_pw, create_token
from ..utils.captcha import generate_captcha, verify_latest_captcha

router = APIRouter(prefix="/auth", tags=["auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/captcha", response_model=schemas.CaptchaOut)
def get_captcha():
    captcha_id, image_url = generate_captcha()
    return {"captcha_id": captcha_id, "image_data_url": image_url}

@router.post("/register")
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == data.username).first():
        raise HTTPException(400, "username exists")
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(400, "email exists")
    user = models.User(username=data.username, email=data.email, password_hash=hash_pw(data.password))
    db.add(user)
    db.commit()
    return {"ok": True}

@router.post("/login", response_model=schemas.TokenOut)
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    if not verify_latest_captcha(data.captcha_code):
        raise HTTPException(400, "invalid captcha")
    user = db.query(models.User).filter(models.User.username == data.username).first()
    if not user or not verify_pw(data.password, user.password_hash):
        raise HTTPException(401, "invalid credentials")
    return {"access_token": create_token(user.username)}
