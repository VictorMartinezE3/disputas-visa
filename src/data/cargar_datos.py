import os
import pandas as pd
from dotenv import load_dotenv
from databricks import sql

load_dotenv()


def cargar_datos():
    print("Cargando archivos CSV...")
    df_usuarios = pd.read_csv("src/data/usuarios.csv")
    df_transacciones = pd.read_csv("src/data/transacciones.csv")
    df_disputas = pd.read_csv("src/data/disputas.csv")

    print(f"Usuarios: {len(df_usuarios)}")
    print(f"Transacciones: {len(df_transacciones)}")
    print(f"Disputas: {len(df_disputas)}")

    print("\nConectando a Databricks...")
    conn = sql.connect(
        server_hostname=os.getenv("DATABRICKS_HOST"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN"),
        timeout=60,
    )
    cursor = conn.cursor()

    print("Creando base de datos...")
    cursor.execute("CREATE DATABASE IF NOT EXISTS disputas_visa")
    cursor.execute("USE disputas_visa")

    print("Creando tablas...")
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
        )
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
        )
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
        )
    """)

    print("\nInsertando usuarios...")
    for _, row in df_usuarios.iterrows():
        cursor.execute(
            "INSERT INTO usuarios VALUES (?, ?, ?, ?, ?)",
            [
                row["id_usuario"],
                row["nombre"],
                row["email"],
                row["tarjeta_visa"],
                row["fecha_alta"],
            ],
        )

    print("Insertando transacciones...")
    for _, row in df_transacciones.iterrows():
        cursor.execute(
            """INSERT INTO transacciones VALUES 
               (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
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
            ],
        )

    print("Insertando disputas...")
    for _, row in df_disputas.iterrows():
        cursor.execute(
            """INSERT INTO disputas VALUES 
               (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                row["id_disputa"],
                row["id_transaccion"],
                row["id_usuario"],
                row["fecha_disputa"],
                row["motivo"],
                row["monto_disputado"],
                row["estado"],
                row["descripcion"],
                bool(row["evidencia_presentada"]),
                row["respuesta_comercio"],
            ],
        )

    conn.commit()

    print("\nVerificando datos...")
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    print(f"Usuarios: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM transacciones")
    print(f"Transacciones: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM disputas")
    print(f"Disputas: {cursor.fetchone()[0]}")

    cursor.close()
    conn.close()

    print("\n[OK] Datos cargados exitosamente!")


if __name__ == "__main__":
    cargar_datos()
