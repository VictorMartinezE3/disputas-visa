import sys
import os
import pandas as pd
from dotenv import load_dotenv
from databricks import sql

BASE_DIR = "D:/ProyectoFinal"
env_path = os.path.join(BASE_DIR, ".env")
print(f"Cargando .env desde: {env_path}")
load_dotenv(env_path, override=True)

DATABASE_CONFIG = {
    "host": os.getenv("DATABRICKS_HOST"),
    "token": os.getenv("DATABRICKS_TOKEN"),
    "http_path": os.getenv("DATABRICKS_HTTP_PATH"),
}

print(f"Host: {DATABASE_CONFIG['host']}")
print(
    f"Token: {DATABASE_CONFIG['token'][:10]}..."
    if DATABASE_CONFIG["token"]
    else "Token: None"
)
print(f"HTTP Path: {DATABASE_CONFIG['http_path']}")


def conectar_databricks():
    return sql.connect(
        server_hostname=DATABASE_CONFIG["host"],
        http_path=DATABASE_CONFIG["http_path"],
        access_token=DATABASE_CONFIG["token"],
        timeout=30,
    )


def crear_tablas_databricks():
    print("Conectando a Databricks...")
    conn = conectar_databricks()
    cursor = conn.cursor()

    print("Creando base de datos disputas_visa...")
    cursor.execute("CREATE DATABASE IF NOT EXISTS disputas_visa")

    print("Creando tabla usuarios...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disputas_visa.usuarios (
            id_usuario STRING,
            nombre STRING,
            email STRING,
            tarjeta_visa STRING,
            fecha_alta STRING
        )
    """)

    print("Creando tabla transacciones...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disputas_visa.transacciones (
            id_transaccion STRING,
            id_usuario STRING,
            fecha_transaccion TIMESTAMP,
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
        )
    """)

    print("Creando tabla disputas...")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disputas_visa.disputas (
            id_disputa STRING,
            id_transaccion STRING,
            id_usuario STRING,
            fecha_disputa TIMESTAMP,
            motivo STRING,
            monto_disputado DOUBLE,
            estado STRING,
            descripcion STRING,
            evidencia_presentada BOOLEAN,
            respuesta_comercio STRING
        )
    """)

    cursor.close()
    conn.close()
    print("Tablas creadas exitosamente!")


def cargar_datos_databricks():
    data_dir = os.path.join(BASE_DIR, "src", "data")

    df_usuarios = pd.read_csv(os.path.join(data_dir, "usuarios.csv"))
    df_transacciones = pd.read_csv(os.path.join(data_dir, "transacciones.csv"))
    df_disputas = pd.read_csv(os.path.join(data_dir, "disputas.csv"))

    print(
        f"Datos cargados: {len(df_usuarios)} usuarios, {len(df_transacciones)} transacciones, {len(df_disputas)} disputas"
    )

    print("Conectando a Databricks...")
    conn = conectar_databricks()
    cursor = conn.cursor()

    print("Cargando usuarios...")
    for _, row in df_usuarios.iterrows():
        cursor.execute(
            "INSERT INTO disputas_visa.usuarios VALUES (?, ?, ?, ?, ?)",
            (
                row["id_usuario"],
                row["nombre"],
                row["email"],
                row["tarjeta_visa"],
                row["fecha_alta"],
            ),
        )

    print("Cargando transacciones...")
    for _, row in df_transacciones.iterrows():
        cursor.execute(
            "INSERT INTO disputas_visa.transacciones VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                row["id_transaccion"],
                row["id_usuario"],
                row["fecha_transaccion"],
                row["monto"],
                row["moneda"],
                row["categoria"],
                row["tipo_transaccion"],
                row["comercio"],
                row["ciudad"],
                row["pais"],
                row["estado"],
                row["descripcion"],
                row["ultimos_4_digitos"],
            ),
        )

    print("Cargando disputas...")
    for _, row in df_disputas.iterrows():
        cursor.execute(
            "INSERT INTO disputas_visa.disputas VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                row["id_disputa"],
                row["id_transaccion"],
                row["id_usuario"],
                row["fecha_disputa"],
                row["motivo"],
                row["monto_disputado"],
                row["estado"],
                row["descripcion"],
                row["evidencia_presentada"],
                row["respuesta_comercio"],
            ),
        )

    cursor.close()
    conn.close()
    print("Datos cargados exitosamente a Databricks!")


if __name__ == "__main__":
    crear_tablas_databricks()
    cargar_datos_databricks()
