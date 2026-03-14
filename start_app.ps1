$env:PYTHONPATH="."
Start-Process -FilePath "D:\ProyectoFinal\.venv\Scripts\streamlit.exe" -ArgumentList "run","D:\ProyectoFinal\src\ui\app.py" -WorkingDirectory "D:\ProyectoFinal"
