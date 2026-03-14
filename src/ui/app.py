import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data.conexion import cargar_datos_locales, DATABASE_CONFIG
from datetime import datetime

st.set_page_config(
    page_title="Simulador de Disputas VISA", page_icon="VISA", layout="wide"
)


def cargar_datos():
    try:
        df_usuarios, df_transacciones, df_disputas = cargar_datos_locales()
        return df_usuarios, df_transacciones, df_disputas
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return None, None, None


def metricas_principales(df_transacciones, df_disputas):
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Transacciones", f"{len(df_transacciones):,}")
    with col2:
        st.metric("Monto Total", f"${df_transacciones['monto'].sum():,.2f}")
    with col3:
        st.metric("Total Disputas", f"{len(df_disputas):,}")
    with col4:
        monto_disputado = df_disputas["monto_disputado"].sum()
        st.metric("Monto Disputado", f"${monto_disputado:,.2f}")


def grafico_estado_transacciones(df_transacciones):
    fig = px.pie(
        df_transacciones,
        names="estado",
        title="Estado de Transacciones",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig


def grafico_estado_disputas(df_disputas):
    fig = px.bar(
        df_disputas["estado"].value_counts().reset_index(),
        x="estado",
        y="count",
        title="Disputas por Estado",
        color="estado",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_xaxes(title="Estado")
    fig.update_yaxes(title="Cantidad")
    return fig


def grafico_motivos_disputa(df_disputas):
    fig = px.bar(
        df_disputas["motivo"].value_counts().reset_index(),
        x="motivo",
        y="count",
        title="Disputas por Motivo",
        color="motivo",
        color_discrete_sequence=px.colors.qualitative.Prism,
    )
    fig.update_xaxes(title="Motivo")
    fig.update_yaxes(title="Cantidad")
    fig.update_layout(showlegend=False)
    return fig


def grafico_categorias(df_transacciones):
    top_categorias = df_transacciones.groupby("categoria")["monto"].sum().reset_index()
    top_categorias = top_categorias.sort_values("monto", ascending=True).tail(10)

    fig = px.bar(
        top_categorias,
        x="monto",
        y="categoria",
        title="Top 10 Categorias por Monto",
        orientation="h",
        color="monto",
        color_continuous_scale="Blues",
    )
    fig.update_xaxes(title="Monto Total (MXN)")
    fig.update_yaxes(title="Categoria")
    return fig


def grafico_tiempo(df_transacciones, df_disputas):
    df_transacciones["mes"] = (
        pd.to_datetime(df_transacciones["fecha_transaccion"])
        .dt.to_period("M")
        .astype(str)
    )
    df_disputas["mes"] = (
        pd.to_datetime(df_disputas["fecha_disputa"]).dt.to_period("M").astype(str)
    )

    txns_por_mes = (
        df_transacciones.groupby("mes").size().reset_index(name="transacciones")
    )
    disputas_por_mes = df_disputas.groupby("mes").size().reset_index(name="disputas")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=txns_por_mes["mes"],
            y=txns_por_mes["transacciones"],
            name="Transacciones",
            line=dict(color="#2E86AB"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=disputas_por_mes["mes"],
            y=disputas_por_mes["disputas"],
            name="Disputas",
            line=dict(color="#E94F37"),
            yaxis="y2",
        )
    )

    fig.update_layout(
        title="Transacciones y Disputas por Mes",
        xaxis=dict(title="Mes"),
        yaxis=dict(title="Transacciones"),
        yaxis2=dict(title="Disputas", overlaying="y", side="right"),
        legend=dict(x=0, y=1.1, orientation="h"),
    )
    return fig


def grafico_tasa_aprobacion(df_disputas):
    estados = df_disputas["estado"].value_counts()
    fig = go.Figure(
        go.Funnel(
            y=[
                "Total Disputas",
                "Pendientes",
                "En Revision",
                "Aprobadas",
                "Rechazadas",
            ],
            x=[
                len(df_disputas),
                estados.get("pendiente", 0),
                estados.get("en_revision", 0),
                estados.get("aprobada", 0),
                estados.get("rechazada", 0),
            ],
            textinfo="value+percent initial",
            marker=dict(color=["#3498db", "#f39c12", "#9b59b6", "#27ae60", "#e74c3c"]),
        )
    )
    fig.update_layout(title="Embudo de Disputas")
    return fig


def tabla_transacciones(df_transacciones):
    st.subheader("Transacciones Recientes")

    filtros = st.columns(3)
    with filtros[0]:
        estado_filter = st.selectbox(
            "Filtrar por Estado", ["Todos"] + list(df_transacciones["estado"].unique())
        )
    with filtros[1]:
        categoria_filter = st.selectbox(
            "Filtrar por Categoria",
            ["Todos"] + list(df_transacciones["categoria"].unique()),
        )
    with filtros[2]:
        tipo_filter = st.selectbox(
            "Filtrar por Tipo",
            ["Todos"] + list(df_transacciones["tipo_transaccion"].unique()),
        )

    df_filtrado = df_transacciones.copy()
    if estado_filter != "Todos":
        df_filtrado = df_filtrado[df_filtrado["estado"] == estado_filter]
    if categoria_filter != "Todos":
        df_filtrado = df_filtrado[df_filtrado["categoria"] == categoria_filter]
    if tipo_filter != "Todos":
        df_filtrado = df_filtrado[df_filtrado["tipo_transaccion"] == tipo_filter]

    st.dataframe(
        df_filtrado[
            [
                "id_transaccion",
                "fecha_transaccion",
                "monto",
                "categoria",
                "comercio",
                "estado",
            ]
        ].head(50),
        use_container_width=True,
    )


def formulario_disputa(df_transacciones):
    st.subheader("Crear Nueva Disputa")

    with st.form("crear_disputa"):
        col1, col2 = st.columns(2)

        with col1:
            id_transaccion = st.selectbox(
                "Seleccionar Transaccion",
                df_transacciones[df_transacciones["estado"] == "completada"][
                    "id_transaccion"
                ].head(100),
            )

        with col2:
            motivo = st.selectbox(
                "Motivo de Disputa",
                [
                    "cargo_no_reconocido",
                    "producto_no_recibido",
                    "cargo_duplicado",
                    "fraude",
                    "cancelacion_servicio",
                    "cantidad_incorrecta",
                    "producto_danado",
                    "no_autorizado",
                ],
            )

        descripcion = st.text_area("Descripcion adicional")

        submitted = st.form_submit_button("Crear Disputa")

        if submitted:
            st.success(
                f"Disputa creada para transaccion {id_transaccion} por motivo: {motivo}"
            )


def main():
    st.title("Simulador de Disputas VISA")
    st.markdown("Dashboard de gestion de transacciones y disputas")

    df_usuarios, df_transacciones, df_disputas = cargar_datos()

    if df_transacciones is not None:
        metricas_principales(df_transacciones, df_disputas)

        st.markdown("---")

        tab1, tab2, tab3, tab4 = st.tabs(
            ["Dashboard", "Graficos", "Transacciones", "Disputas"]
        )

        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(
                    grafico_estado_transacciones(df_transacciones),
                    use_container_width=True,
                )
            with col2:
                st.plotly_chart(
                    grafico_estado_disputas(df_disputas), use_container_width=True
                )

            st.plotly_chart(
                grafico_tasa_aprobacion(df_disputas), use_container_width=True
            )

        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(
                    grafico_motivos_disputa(df_disputas), use_container_width=True
                )
            with col2:
                st.plotly_chart(
                    grafico_categorias(df_transacciones), use_container_width=True
                )

            st.plotly_chart(
                grafico_tiempo(df_transacciones, df_disputas), use_container_width=True
            )

        with tab3:
            tabla_transacciones(df_transacciones)

        with tab4:
            formulario_disputa(df_transacciones)

            st.subheader("Disputas Existentes")
            st.dataframe(
                df_disputas[
                    [
                        "id_disputa",
                        "id_transaccion",
                        "motivo",
                        "descripcion",
                        "estado",
                        "monto_disputado",
                        "fecha_disputa",
                    ]
                ],
                use_container_width=True,
            )

        with st.sidebar:
            st.header("Configuracion")
            st.info(f"Host: {DATABASE_CONFIG['host']}")
            st.info(f"HTTP Path: {DATABASE_CONFIG['http_path']}")

            st.header("Estadisticas Rapidas")
            tasa_aprobacion = (
                len(df_disputas[df_disputas["estado"] == "aprobada"])
                / len(df_disputas)
                * 100
            )
            st.metric("Tasa de Aprobacion", f"{tasa_aprobacion:.1f}%")

            tasa_rechazo = (
                len(df_disputas[df_disputas["estado"] == "rechazada"])
                / len(df_disputas)
                * 100
            )
            st.metric("Tasa de Rechazo", f"{tasa_rechazo:.1f}%")


if __name__ == "__main__":
    main()
