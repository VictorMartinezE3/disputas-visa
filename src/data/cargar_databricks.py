import os
import pandas as pd
from dotenv import load_dotenv
from databricks import sql
from datetime import datetime

load_dotenv()


def conectar_databricks():
    return sql.connect(
        server_hostname=os.getenv("DATABRICKS_HOST"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN"),
    )


def crear_base_datos_y_tablas(cursor):
    print("Creando base de datos disputas_visa...")
    cursor.execute("CREATE DATABASE IF NOT EXISTS disputas_visa")
    cursor.execute("USE disputas_visa")

    print("Creando tablas...")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario STRING,
            nombre STRING,
            email STRING,
            tarjeta_visa STRING,
            fecha_alta STRING
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacciones (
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
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS disputas (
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
        )
    """)
    print("Tablas creadas correctamente")


def cargar_datos_csv_a_databricks(cursor, csv_path, table_name):
    df = pd.read_csv(csv_path)

    if table_name == "disputas":
        df["evidencia_presentada"] = df["evidencia_presentada"].astype(bool)

    columns = ", ".join(df.columns)
    placeholders = ", ".join(["?"] * len(df.columns))

    insert_sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"

    for _, row in df.iterrows():
        values = [None if pd.isna(v) else v for v in row.values]
        cursor.execute(insert_sql, values)

    print(f"   - {table_name}: {len(df)} registros cargados")


def cargar_todos_los_datos():
    conn = None
    try:
        print("Conectando a Databricks...")
        conn = conectar_databricks()
        cursor = conn.cursor()

        crear_base_datos_y_tablas(cursor)

        print("\nCargando datos desde CSV...")
        cargar_datos_csv_a_databricks(cursor, "src/data/usuarios.csv", "usuarios")
        cargar_datos_csv_a_databricks(
            cursor, "src/data/transacciones.csv", "transacciones"
        )
        cargar_datos_csv_a_databricks(cursor, "src/data/disputas.csv", "disputas")

        conn.commit()

        print("\nVerificando datos cargados...")
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        print(f"   Usuarios: {cursor.fetchone()[0]}")

        cursor.execute("SELECT COUNT(*) FROM transacciones")
        print(f"   Transacciones: {cursor.fetchone()[0]}")

        cursor.execute("SELECT COUNT(*) FROM disputas")
        print(f"   Disputas: {cursor.fetchone()[0]}")

        print("\n[OK] Datos cargados exitosamente en Databricks")

    except Exception as e:
        print(f"[ERROR] {str(e)}")
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    cargar_todos_los_datos()
