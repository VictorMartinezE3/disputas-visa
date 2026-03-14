import random
import pandas as pd
from datetime import datetime, timedelta
import uuid

categorias = [
    "Supermercado",
    "Restaurante",
    "Gasolinera",
    "Tienda Departamental",
    "Electrónica",
    "Farmacia",
    "Transporte",
    "Entretenimiento",
    "Suscripción Streaming",
    "Viajes",
    "ATM",
    "Comercio Online",
    "Servicios Públicos",
    "Seguro",
    "Membresía Gimnasio",
]

tipos_transaccion = [
    "compra_presencial",
    "compra_online",
    "suscripcion",
    "retiro_atm",
    "cargo_recurrente",
    "transferencia",
]

estados_disputa = ["pendiente", "aprobada", "rechazada", "en_revision"]

motivos_disputa = [
    "cargo_no_reconocido",
    "producto_no_recibido",
    "cargo_duplicado",
    "fraude",
    "cancelacion_servicio",
    "cantidad_incorrecta",
    "producto_danado",
    "no_autorizado",
]

estados_transaccion = ["completada", "disputada", "revertida", "pendiente"]


def generar_usuarios(n=50):
    usuarios = []
    for i in range(n):
        usuarios.append(
            {
                "id_usuario": f"USR-{str(i + 1).zfill(6)}",
                "nombre": f"Usuario {i + 1}",
                "email": f"usuario{i + 1}@email.com",
                "tarjeta_visa": f"4{random.randint(100000000000, 999999999999)}",
                "fecha_alta": (
                    datetime.now() - timedelta(days=random.randint(30, 1000))
                ).strftime("%Y-%m-%d"),
            }
        )
    return usuarios


def generar_transacciones(usuarios, n=1000):
    transacciones = []
    for i in range(n):
        usuario = random.choice(usuarios)
        fecha = datetime.now() - timedelta(days=random.randint(1, 180))

        tipo = random.choice(tipos_transaccion)
        categoria = random.choice(categorias)

        if tipo == "retiro_atm":
            monto = round(random.uniform(500, 15000), 2)
            categoria = "ATM"
        elif tipo == "suscripcion":
            monto = round(random.uniform(99, 999), 2)
        elif tipo == "compra_online":
            monto = round(random.uniform(200, 25000), 2)
        else:
            monto = round(random.uniform(50, 15000), 2)

        estado = random.choices(
            ["completada", "disputada", "revertida"], weights=[85, 10, 5]
        )[0]

        transacciones.append(
            {
                "id_transaccion": f"TXN-{str(i + 1).zfill(8)}",
                "id_usuario": usuario["id_usuario"],
                "fecha_transaccion": fecha.strftime("%Y-%m-%d %H:%M:%S"),
                "monto": monto,
                "moneda": "MXN",
                "categoria": categoria,
                "tipo_transaccion": tipo,
                "comercio": f"Comercio {random.randint(1, 200)}",
                "ciudad": random.choice(
                    ["CDMX", "Guadalajara", "Monterrey", "Puebla", "Tijuana", "Cancún"]
                ),
                "pais": "MX",
                "estado": estado,
                "descripcion": f"{categoria} - {tipo.replace('_', ' ').title()}",
                "ultimos_4_digitos": usuario["tarjeta_visa"][-4:],
            }
        )
    return transacciones


descripciones_por_motivo = {
    "cargo_no_reconocido": [
        "No reconozco este cargo en mi estado de cuenta",
        "Nunca realicé esta compra",
        "Cargo desconocido apareció en mi tarjeta",
        "Mi tarjeta estaba en mi poder cuando se hizo este cargo",
    ],
    "producto_no_recibido": [
        "El producto no fue entregado en la fecha acordada",
        "Nunca recibí el artículo comprado",
        "El paquete dice entregado pero no lo tengo",
        "Attempted delivery pero no había nadie en casa",
    ],
    "cargo_duplicado": [
        "Me cobraron dos veces el mismo monto",
        "El mismo cargo aparece dos veces en mi estado",
        "Cobro duplicado de la misma transacción",
        "Me aplicaron el cargo dos veces por error",
    ],
    "fraude": [
        "Mi tarjeta fue clonada y usada sin mi autorización",
        "No fui yo quien realizó esta transacción",
        "Transacción fraudulenta en mi cuenta",
        "Mi tarjeta fue robada y usada ilícitamente",
    ],
    "cancelacion_servicio": [
        "Cancelé el servicio antes del cobro",
        "El servicio fue cancelado pero me siguen cobrando",
        "Ya no quiero el servicio y cancelé a tiempo",
        "Solicitud de cancelación fue ignorada",
    ],
    "cantidad_incorrecta": [
        "Me cobraron más de lo que debería",
        "El monto no corresponde al precio acordado",
        "Precio diferente al mostrado en tienda",
        "Cobro excesivo por el producto",
    ],
    "producto_danado": [
        "El producto llegó dañado",
        "El artículo está en malas condiciones",
        "El producto no funciona correctamente",
        "Empaque dañado y producto afectado",
    ],
    "no_autorizado": [
        "No autoricé este cargo",
        "Cargo hecho sin mi consentimiento",
        "Transacción no aprobada por mí",
        "Mi tarjeta fue usada sin autorización",
    ],
}


def generar_descripcion(motivo):
    opciones = descripciones_por_motivo.get(motivo, ["Disputa por motivo"])
    return random.choice(opciones)


def generar_disputas(transacciones, n=150):
    disputas = []
    transacciones_disputadas = [
        t for t in transacciones if t["estado"] in ["disputada", "revertida"]
    ]

    if len(transacciones_disputadas) < n:
        n = len(transacciones_disputadas)

    for i, txn in enumerate(random.sample(transacciones_disputadas, n)):
        motivo = random.choice(motivos_disputa)

        if motivo == "fraude":
            estado = random.choices(["aprobada", "pendiente"], weights=[60, 40])[0]
        elif motivo == "cargo_no_reconocido":
            estado = random.choices(
                ["aprobada", "rechazada", "pendiente"], weights=[40, 30, 30]
            )[0]
        elif motivo == "cargo_duplicado":
            estado = random.choices(["aprobada", "rechazada"], weights=[70, 30])[0]
        elif motivo == "producto_no_recibido":
            estado = random.choices(
                ["pendiente", "aprobada", "rechazada"], weights=[50, 30, 20]
            )[0]
        else:
            estado = random.choices(estados_disputa, weights=[30, 30, 20, 20])[0]

        fecha_disputa = datetime.strptime(
            txn["fecha_transaccion"], "%Y-%m-%d %H:%M:%S"
        ) + timedelta(days=random.randint(1, 10))

        disputas.append(
            {
                "id_disputa": f"DSP-{str(i + 1).zfill(6)}",
                "id_transaccion": txn["id_transaccion"],
                "id_usuario": txn["id_usuario"],
                "fecha_disputa": fecha_disputa.strftime("%Y-%m-%d %H:%M:%S"),
                "motivo": motivo,
                "monto_disputado": txn["monto"],
                "estado": estado,
                "descripcion": generar_descripcion(motivo),
                "evidencia_presentada": random.choice([True, False]),
                "respuesta_comercio": random.choice(
                    ["Sin respuesta", "Aceptado", "Rechazado - Válido", "En revisión"]
                )
                if random.random() > 0.3
                else "Sin respuesta",
            }
        )
    return disputas


def generar_datos():
    print("Generando datos sintéticos...")

    print("- Generando usuarios...")
    usuarios = generar_usuarios(50)

    print("- Generando transacciones...")
    transacciones = generar_transacciones(usuarios, 1200)

    print("- Generando disputas...")
    disputas = generar_disputas(transacciones, 180)

    df_usuarios = pd.DataFrame(usuarios)
    df_transacciones = pd.DataFrame(transacciones)
    df_disputas = pd.DataFrame(disputas)

    df_usuarios.to_csv("src/data/usuarios.csv", index=False)
    df_transacciones.to_csv("src/data/transacciones.csv", index=False)
    df_disputas.to_csv("src/data/disputas.csv", index=False)

    print(f"\n[DATOS GENERADOS]")
    print(f"   - Usuarios: {len(df_usuarios)}")
    print(f"   - Transacciones: {len(df_transacciones)}")
    print(f"   - Disputas: {len(df_disputas)}")

    print(f"\n[RESUMEN]")
    print(f"   - Transacciones por estado:")
    print(df_transacciones["estado"].value_counts().to_string())
    print(f"\n   - Disputas por estado:")
    print(df_disputas["estado"].value_counts().to_string())
    print(f"\n   - Disputas por motivo:")
    print(df_disputas["motivo"].value_counts().to_string())

    return df_usuarios, df_transacciones, df_disputas


if __name__ == "__main__":
    generar_datos()
