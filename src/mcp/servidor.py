from fastmcp import FastMCP
from src.data.conexion import cargar_datos_locales, ejecutar_consulta_databricks
import pandas as pd
from datetime import datetime, timedelta
import uuid

mcp = FastMCP("SimuladorDisputasVISA")


@mcp.tool()
def listar_transacciones(usuario_id: str = None, estado: str = None, limite: int = 100):
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    resultado = df_transacciones.copy()

    if usuario_id:
        resultado = resultado[resultado["id_usuario"] == usuario_id]
    if estado:
        resultado = resultado[resultado["estado"] == estado]

    return resultado.head(limite).to_dict("records")


@mcp.tool()
def obtener_transaccion(id_transaccion: str):
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    txn = df_transacciones[df_transacciones["id_transaccion"] == id_transaccion]

    if txn.empty:
        return {"error": "Transaccion no encontrada"}

    txn_data = txn.iloc[0].to_dict()

    disputa = df_disputas[df_disputas["id_transaccion"] == id_transaccion]
    if not disputa.empty:
        txn_data["disputa"] = disputa.iloc[0].to_dict()

    return txn_data


@mcp.tool()
def crear_disputa(id_transaccion: str, motivo: str, descripcion: str = None):
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    txn = df_transacciones[df_transacciones["id_transaccion"] == id_transaccion]

    if txn.empty:
        return {"error": "Transaccion no encontrada"}

    if txn.iloc[0]["estado"] == "disputada":
        return {"error": "La transaccion ya tiene una disputa activa"}

    id_disputa = f"DSP-{str(uuid.uuid4())[:8].upper()}"

    nuevo_id = len(df_disputas) + 1
    nueva_disputa = {
        "id_disputa": f"DSP-{str(nuevo_id).zfill(6)}",
        "id_transaccion": id_transaccion,
        "id_usuario": txn.iloc[0]["id_usuario"],
        "fecha_disputa": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "motivo": motivo,
        "monto_disputado": txn.iloc[0]["monto"],
        "estado": "pendiente",
        "descripcion": descripcion or f"Disputa por {motivo}",
        "evidencia_presentada": False,
        "respuesta_comercio": "Sin respuesta",
    }

    return {
        "mensaje": "Disputa creada exitosamente",
        "disputa": nueva_disputa,
        "requisitos": _obtener_requisitos(motivo),
    }


@mcp.tool()
def consultar_estado_disputa(id_disputa: str):
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    disputa = df_disputas[df_disputas["id_disputa"] == id_disputa]

    if disputa.empty:
        return {"error": "Disputa no encontrada"}

    return disputa.iloc[0].to_dict()


@mcp.tool()
def listar_disputas(estado: str = None, motivo: str = None, limite: int = 100):
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    resultado = df_disputas.copy()

    if estado:
        resultado = resultado[resultado["estado"] == estado]
    if motivo:
        resultado = resultado[resultado["motivo"] == motivo]

    return resultado.head(limite).to_dict("records")


@mcp.tool()
def obtener_estadisticas():
    df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()

    stats = {
        "total_transacciones": len(df_transacciones),
        "transacciones_por_estado": df_transacciones["estado"].value_counts().to_dict(),
        "total_disputas": len(df_disputas),
        "disputas_por_estado": df_disputas["estado"].value_counts().to_dict(),
        "disputas_por_motivo": df_disputas["motivo"].value_counts().to_dict(),
        "monto_total_disputado": float(df_disputas["monto_disputado"].sum()),
        "tasa_aprobacion": float(
            len(df_disputas[df_disputas["estado"] == "aprobada"])
            / len(df_disputas)
            * 100
        )
        if len(df_disputas) > 0
        else 0,
    }

    return stats


def _obtener_requisitos(motivo):
    requisitos = {
        "cargo_no_reconocido": [
            "Declaracion por escrito explicando que no reconoce el cargo",
            "Fecha desde la cual no reconoce los cargos",
            "Cualquier informacion adicional relevante",
        ],
        "producto_no_recibido": [
            "Comprobante de compra",
            "Fecha esperada de entrega",
            "Intentos de contacto con el comerciante",
        ],
        "cargo_duplicado": [
            "Comprobante de compra original",
            "Evidencia de los dos cargos",
        ],
        "fraude": [
            "Reporte policial (opcional)",
            "Declaracion de cargo no autorizado",
            "Ultima fecha de uso de la tarjeta",
        ],
        "cancelacion_servicio": [
            "Comprobante de cancelacion",
            "Fecha de cancelacion",
            "Comprobante de ultimo pago",
        ],
    }
    return requisitos.get(motivo, ["Documentacion de soporte"])


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
