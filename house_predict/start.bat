@echo off
echo Starting Beijing Housing Price Analysis System...
echo.
echo Starting Backend Server...
start cmd /k "cd /d E:\房价爬虫预测\backend && pip install -r requirements.txt && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 5
echo Starting Frontend Server...
start cmd /k "cd /d E:\房价爬虫预测\frontend && npm install && npm run dev"
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
pause
