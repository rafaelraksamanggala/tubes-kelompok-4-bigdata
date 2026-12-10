@echo off
setlocal
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\tubes_gic_venv"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% --version >nul 2>nul || goto nopython
if not exist "%VENV%\Scripts\python.exe" %PY% -m venv "%VENV%" || goto failed
echo Menyiapkan paket. Pertama kali bisa beberapa menit...
"%VENV%\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto failed
echo Demo dibuka di browser. Tutup jendela ini untuk menghentikan.
"%VENV%\Scripts\python.exe" -m streamlit run app.py
pause
exit /b 0
:nopython
echo Python belum terpasang. Pasang dari python.org lalu centang "Add python.exe to PATH".
pause
exit /b 1
:failed
echo Gagal menyiapkan paket. Cek koneksi internet, lalu jalankan lagi.
pause
exit /b 1
