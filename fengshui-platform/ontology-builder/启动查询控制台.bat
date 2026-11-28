@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo   ============================================
echo    HFSCO SPARQL 查询控制台
echo   ============================================
echo.
echo   服务启动后浏览器会自动打开：
echo     http://127.0.0.1:8765/sparql/console/
echo.
echo   关闭本窗口即停止服务。
echo   若提示 Fuseki 不可达，请先启动容器：
echo     docker compose -f deployment\docker\docker-compose.yml up -d fuseki
echo.

start "" cmd /c "timeout /t 2 >nul && start http://127.0.0.1:8765/sparql/console/"
python scripts\serve_console.py --port 8765

echo.
echo   服务已停止。
pause
