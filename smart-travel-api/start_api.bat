@echo off
cd /d %~dp0
call .venv\Scripts\activate
start http://127.0.0.1:9000/docs
uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
pause
