@echo off
REM Start Ollama (loopback), the Shield AI gateway (:8000) and the chatbot UI (:5500) for the demo.
cd /d "%~dp0\.."
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set OUT=logs\p6
if not exist %OUT% mkdir %OUT%
for /f "usebackq eol=# tokens=1,* delims==" %%a in (".env") do set "%%a=%%b"
if not defined LLM_PROVIDER_TIMEOUT_SECONDS set LLM_PROVIDER_TIMEOUT_SECONDS=180
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "127.0.0.1:8000 " ^| findstr LISTENING') do taskkill /PID %%p /T /F > nul 2>&1
for /f "tokens=5" %%p in ('netstat -ano ^| findstr "127.0.0.1:5500 " ^| findstr LISTENING') do taskkill /PID %%p /T /F > nul 2>&1
timeout /t 2 /nobreak > nul
set OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe
echo start %date% %time% > %OUT%\demo_status.txt
curl -s -m 5 http://127.0.0.1:11434/api/version > nul 2>&1
if errorlevel 1 (
  start "ollama-loopback" /min cmd /c "set OLLAMA_HOST=127.0.0.1:11434&& "%OLLAMA%" serve"
  timeout /t 12 /nobreak > nul
)
set OLLAMA_HOST=127.0.0.1:11434
"%OLLAMA%" list > %OUT%\demo_ollama_list.txt 2>&1
findstr /c:"gemma4:e4b-it-qat" %OUT%\demo_ollama_list.txt > nul || echo MISSING gemma4:e4b-it-qat >> %OUT%\demo_status.txt
findstr /c:"gemma4:e2b-it-q4_K_M" %OUT%\demo_ollama_list.txt > nul || echo MISSING gemma4:e2b-it-q4_K_M >> %OUT%\demo_status.txt
if not exist data\furniture.db .venv\Scripts\python.exe scripts\build_furniture_db.py >> %OUT%\demo_status.txt 2>&1
start "Shield AI Gateway :8000" cmd /k ".venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 2> logs\p6\demo_gateway.log"
start "Shield AI Chatbot :5500" /d chatbot cmd /k "..\.venv\Scripts\python.exe server.py"
timeout /t 15 /nobreak > nul
echo warming models >> %OUT%\demo_status.txt
curl -s -m 300 http://127.0.0.1:11434/api/generate -d "{\"model\":\"gemma4:e4b-it-qat\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_predict\":1}}" > nul
curl -s -m 300 http://127.0.0.1:11434/api/generate -d "{\"model\":\"gemma4:e2b-it-q4_K_M\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_predict\":1}}" > nul
curl -s -m 10 http://127.0.0.1:8000/health >> %OUT%\demo_status.txt 2>&1
echo. >> %OUT%\demo_status.txt
curl -s -m 5 -o nul -w "chatbot %%{http_code}" http://127.0.0.1:5500/ >> %OUT%\demo_status.txt 2>&1
echo. >> %OUT%\demo_status.txt
echo done %date% %time% >> %OUT%\demo_status.txt
