import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

print("Cargando archivos CSV...")
df_usuarios = pd.read_csv("src/data/usuarios.csv")
df_transacciones = pd.read_csv("src/data/transacciones.csv")
df_disputas = pd.read_csv("src/data/disputas.csv")

print(f"Usuarios: {len(df_usuarios)}")
print(f"Transacciones: {len(df_transacciones)}")
print(f"Disputas: {len(df_disputas)}")

HOST = os.getenv("DATABRICKS_HOST")
TOKEN = os.getenv("DATABRICKS_TOKEN")
HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")

print(f"\nConfiguracion:")
print(f"Host: {HOST}")
print(f"HTTP Path: {HTTP_PATH}")

print(
    "\n[INFO] Usa Databricks Connect o el SQL endpoint directamente para cargar datos."
)
print("Ejemplo con databricks-cli:")
print("  databricks fs cp src/data/usuarios.csv dbfs:/data/usuarios.csv")
print("  databricks sql -q \"LOAD DATA INTO usuarios FROM 'dbfs:/data/usuarios.csv'\"")
