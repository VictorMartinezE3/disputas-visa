# Simulador de Disputas VISA - Comandos de Ejecucion

## Ejecutar la aplicacion (Dashboard Streamlit)

```bash
# En Windows (PowerShell)
$env:PYTHONPATH="."
.venv\Scripts\python.exe -m streamlit run src/ui/app.py

# O usar el ejecutable directo
.venv\Scripts\streamlit.exe run src/ui/app.py
```

## Ejecutar servidor MCP

```bash
# En Windows (PowerShell)
$env:PYTHONPATH="."
.venv\Scripts\python.exe run_mcp.py
```

## Generar nuevos datos

```bash
.venv\Scripts\python.exe src/data/generar_datos.py
```

## Probar conexion a Databricks

```bash
.venv\Scripts\python.exe src/data/test_conexion.py
```

## Acceso

- **Dashboard:** http://localhost:8501
- **Servidor MCP:** http://localhost:8000 (por defecto)
