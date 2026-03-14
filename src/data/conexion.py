import os
import pandas as pd
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

load_dotenv(os.path.join(BASE_DIR, ".env"))

DATABASE_CONFIG = {
    "host": os.getenv("DATABRICKS_HOST"),
    "token": os.getenv("DATABRICKS_TOKEN"),
    "http_path": os.getenv("DATABRICKS_HTTP_PATH"),
}


def cargar_datos_locales():
    data_dir = os.path.join(BASE_DIR, "data")
    df_usuarios = pd.read_csv(os.path.join(data_dir, "usuarios.csv"))
    df_transacciones = pd.read_csv(os.path.join(data_dir, "transacciones.csv"))
    df_disputas = pd.read_csv(os.path.join(data_dir, "disputas.csv"))

    df_transacciones["fecha_transaccion"] = pd.to_datetime(
        df_transacciones["fecha_transaccion"]
    )
    df_disputas["fecha_disputa"] = pd.to_datetime(df_disputas["fecha_disputa"])

    return df_usuarios, df_transacciones, df_disputas


def conectar_databricks():
    from databricks import sql

    return sql.connect(
        server_hostname=DATABASE_CONFIG["host"],
        http_path=DATABASE_CONFIG["http_path"],
        access_token=DATABASE_CONFIG["token"],
        timeout=30,
    )


def ejecutar_consulta_databricks(query):
    try:
        conn = conectar_databricks()
        cursor = conn.cursor()
        cursor.execute(query)

        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        results = cursor.fetchall()

        cursor.close()
        conn.close()

        return (
            pd.DataFrame(results, columns=columns) if columns else pd.DataFrame(results)
        )
    except Exception as e:
        print(f"Error en consulta Databricks: {e}")
        return None
