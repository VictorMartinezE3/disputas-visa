import os
import pandas as pd
from dotenv import load_dotenv
from databricks import sql

BASE_DIR = "D:/ProyectoFinal"
env_path = os.path.join(BASE_DIR, ".env")
load_dotenv(env_path, override=True)

DATABASE_CONFIG = {
    "host": os.getenv("DATABRICKS_HOST"),
    "token": os.getenv("DATABRICKS_TOKEN"),
    "http_path": os.getenv("DATABRICKS_HTTP_PATH"),
}

print(f"Conectando a {DATABASE_CONFIG['host']}...")


def conectar_databricks():
    return sql.connect(
        server_hostname=DATABASE_CONFIG["host"],
        http_path=DATABASE_CONFIG["http_path"],
        access_token=DATABASE_CONFIG["token"],
        timeout=60,
    )


conn = conectar_databricks()
cursor = conn.cursor()

data_dir = os.path.join(BASE_DIR, "src", "data")

df_usuarios = pd.read_csv(os.path.join(data_dir, "usuarios.csv"))
df_transacciones = pd.read_csv(os.path.join(data_dir, "transacciones.csv"))
df_disputas = pd.read_csv(os.path.join(data_dir, "disputas.csv"))

print(
    f"Datos cargados: {len(df_usuarios)} usuarios, {len(df_transacciones)} transacciones, {len(df_disputas)} disputas"
)

print("Cargando usuarios...")
usuarios_values = [str(tuple(row)) for _, row in df_usuarios.iterrows()]
cursor.execute(f"INSERT INTO disputas_visa.usuarios VALUES {','.join(usuarios_values)}")

print("Cargando transacciones...")
transacciones_values = [str(tuple(row)) for _, row in df_transacciones.iterrows()]
cursor.execute(
    f"INSERT INTO disputas_visa.transacciones VALUES {','.join(transacciones_values)}"
)

print("Cargando disputas...")
disputas_values = [str(tuple(row)) for _, row in df_disputas.iterrows()]
cursor.execute(f"INSERT INTO disputas_visa.disputas VALUES {','.join(disputas_values)}")

cursor.close()
conn.close()
print("Datos cargados exitosamente a Databricks!")
