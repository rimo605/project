@echo off
chcp 65001 >nul
REM ============================================================
REM  动漫数据分析与可视化系统 — 一键启动脚本
REM  作用：启动本地 MySQL(用户态实例, 无需管理员) + 导入数据 + 启动 Flask
REM  适用：MySQL 8.0 安装在 D:\MySQL\MySQL Server 8.0
REM ============================================================

set "MYSQL_HOME=D:\MySQL\MySQL Server 8.0"
set "MYSQL_DATA=D:\anime_mysql_data"
set "PROJECT=C:\Users\汪旭阳\Desktop\233020322-汪旭阳-答辩"
set "PYTHON=D:\Anaconda\python.exe"

echo ============================================================
echo  动漫数据分析与可视化系统 启动中...
echo ============================================================

REM 1) 首次运行：初始化 MySQL 数据目录（含 root 空密码）
if not exist "%MYSQL_DATA%\mysql.ibd" (
    echo [1/4] 初始化 MySQL 数据目录(首次)...
    "%MYSQL_HOME%\bin\mysqld.exe" --basedir="%MYSQL_HOME%" --datadir="%MYSQL_DATA%" --initialize-insecure
) else (
    echo [1/4] MySQL 数据目录已存在，跳过初始化。
)

REM 2) 若 3306 未占用，则后台启动 MySQL（用户态，免管理员）
netstat -ano | findstr ":3306 " >nul
if %errorlevel%==0 (
    echo [2/4] MySQL 已在运行(端口3306)，跳过启动。
) else (
    echo [2/4] 启动 MySQL 服务(用户态)...
    start "MySQL-Server" /min "%MYSQL_HOME%\bin\mysqld.exe" --basedir="%MYSQL_HOME%" --datadir="%MYSQL_DATA%" --port=3306 --console
)

REM 3) 等待 MySQL 就绪，并放行 root@'%%' 空密码(供 load_db.py 初次连接)
echo [3/4] 等待 MySQL 就绪...
set /a tries=0
:wait
set /a tries+=1
"%MYSQL_HOME%\bin\mysql.exe" -uroot --connect-timeout=1 -e "SELECT 1" >nul 2>&1
if %errorlevel%==0 goto ready
if %tries% geq 30 (
    echo MySQL 启动失败，请检查 D:\MySQL 路径是否正确。
    pause
    exit /b 1
)
timeout /t 1 /nobreak >nul
goto wait
:ready
"%MYSQL_HOME%\bin\mysql.exe" -uroot -e "CREATE USER IF NOT EXISTS 'root'@'%%' IDENTIFIED BY ''; GRANT ALL PRIVILEGES ON *.* TO 'root'@'%%' WITH GRANT OPTION; FLUSH PRIVILEGES;" >nul 2>&1
echo        MySQL 就绪。

REM 4) 导入/刷新数据库，并启动 Flask
echo [4/4] 导入数据库并启动 Flask 应用...
cd /d "%PROJECT%"
"%PYTHON%" load_db.py
echo ------------------------------------------------------------
echo  Flask 启动中，浏览器访问:  http://127.0.0.1:5000
echo  按 Ctrl+C 停止本窗口即可关闭应用(MySQL 窗口可手动关闭)
echo ------------------------------------------------------------
"%PYTHON%" app.py
