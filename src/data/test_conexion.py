import os
import sys
from dotenv import load_dotenv
from databricks import sql

load_dotenv()


def probar_conexion():
    print("Intentando conectar a Databricks...")
    try:
        conn = sql.connect(
            server_hostname=os.getenv("DATABRICKS_HOST"),
            http_path=os.getenv("DATABRICKS_HTTP_PATH"),
            access_token=os.getenv("DATABRICKS_TOKEN"),
            timeout=30,
        )
        print("Conexion exitosa!")

        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        print("Query de prueba exitosa")

        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    probar_conexion()
