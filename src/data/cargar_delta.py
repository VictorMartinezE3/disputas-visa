import os
from dotenv import load_dotenv
from databricks import sql
import time

load_dotenv()


def cargar_datos_rapido():
    print("Conectando a Databricks...")
    conn = sql.connect(
        server_hostname=os.getenv("DATABRICKS_HOST"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN"),
        timeout=120,
    )
    cursor = conn.cursor()

    print("Creando base de datos y tablas...")
    cursor.execute("CREATE DATABASE IF NOT EXISTS disputas_visa")
    cursor.execute("USE disputas_visa")

    cursor.execute("DROP TABLE IF EXISTS disputas")
    cursor.execute("DROP TABLE IF EXISTS transacciones")
    cursor.execute("DROP TABLE IF EXISTS usuarios")

    cursor.execute("""
        CREATE TABLE usuarios (
            id_usuario STRING,
            nombre STRING,
            email STRING,
            tarjeta_visa STRING,
            fecha_alta STRING
        ) USING DELTA
    """)

    cursor.execute("""
        CREATE TABLE transacciones (
            id_transaccion STRING,
            id_usuario STRING,
            fecha_transaccion STRING,
            monto DOUBLE,
            moneda STRING,
            categoria STRING,
            tipo_transaccion STRING,
            comercio STRING,
            ciudad STRING,
            pais STRING,
            estado STRING,
            descripcion STRING,
            ultimos_4_digitos STRING
        ) USING DELTA
    """)

    cursor.execute("""
        CREATE TABLE disputas (
            id_disputa STRING,
            id_transaccion STRING,
            id_usuario STRING,
            fecha_disputa STRING,
            motivo STRING,
            monto_disputado DOUBLE,
            estado STRING,
            descripcion STRING,
            evidencia_presentada BOOLEAN,
            respuesta_comercio STRING
        ) USING DELTA
    """)

    print("Subiendo archivos CSV a DBFS...")

    print("\nCargando usuarios...")
    cursor.execute("""
        COPY INTO usuarios
        FROM '/tmp/usuarios.csv'
        FILEFORMAT = CSV
        FORMAT_OPTIONS ('header' = 'true')
    """)

    print("Listo!")
    cursor.close()
    conn.close()


if __name__ == "__main__":
    try:
        cargar_datos_rapido()
    except Exception as e:
        print(f"Error: {e}")
