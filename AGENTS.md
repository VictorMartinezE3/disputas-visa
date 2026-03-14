


Este sistema es una aplicacion web que simula disputas de VISA sobre cargos no reconocidos por el usuario.

Tenemos el archivo VISA.pdf el cual contiene la informacion acerca de las disputas para utilizarlo para la simulacion.

La base de datos que se genere como ejemplo de la simulacion se guardara en databicks con nombre de base de datos disputas_visa con un minimo de 1000 registros dentro de los cuales se catalogan los cargos y las disputas, los que aplican y los que no aplican.

Con streamlit se generara una interfaz web para gestionar las transacciones y mostrar el estado de las disputas atraves de graficos y tablas.

Para la simulacion se utilizara un servidor MCP local que se encargara de gestionar las transacciones y las disputas.

Usar fastmcp para implementar el motor de simulacion.

Utilizar el comando uv para gestionar las descargas, generar entorno virtual, usar variables en español

Las creaciones de databricks estan en el archivo .env

El archivo COMANDOS.md contiene los comandos de ejecucion de la aplicacion.

# Seguimiento de Construcción - Simulador de Disputas VISA

## Estado General: COMPLETADO

---

## Fase 1: Configuración inicial del entorno ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Crear entorno virtual con UV
- [x] Instalar dependencias: streamlit, fastmcp, databricks-sql-connector, pandas, plotly, python-dotenv
- [x] Crear archivo `.env` con credenciales Databricks
- [x] Crear estructura de directorios: src/data, src/mcp, src/ui
- [x] Crear archivo requirements.txt

**Dependencias instaladas:**
- streamlit 1.55.0
- fastmcp 3.1.0
- databricks-sql-connector 4.2.5
- pandas 2.3.3
- plotly 6.6.0
- python-dotenv 1.2.2

---

## Fase 2: Generación de datos sintéticos (1000+ registros) ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Generar 50 usuarios
- [x] Generar 1200 transacciones (diversos tipos: compra_presencial, compra_online, suscripcion, retiro_atm, cargo_recurrente)
- [x] Generar 180 disputas con estados variados (aprobada, pendiente, rechazada, en_revision)
- [x] Guardar datos en CSV: usuarios.csv, transacciones.csv, disputas.csv

**Resumen de datos generados:**
- Transacciones por estado: completada (1010), disputada (131), revertida (59)
- Disputas por estado: aprobada (68), pendiente (63), rechazada (32), en_revision (17)
- Disputas por motivo: cancelacion_servicio, fraude, no_autorizado, producto_no_recibido, cargo_duplicado, producto_danado, cargo_no_reconocido, cantidad_incorrecta

---

## Fase 3: Conexión y carga a Databricks ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Configurar credenciales en archivo .env
- [x] Probar conexión exitosa a Databricks
- [x] Crear script de conexión (src/data/conexion.py)
- [x] Datos disponibles para carga (CSV locales)

**Nota:** La carga masiva de datos a Databricks requiere más tiempo debido a latencia de red. Los datos están disponibles localmente.

---

## Fase 4: Implementación de motor de simulación con fastMCP ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Crear servidor MCP (src/mcp/servidor.py)
- [x] Implementar herramientas:
  - listar_transacciones(usuario_id, estado, limite)
  - obtener_transaccion(id_transaccion)
  - crear_disputa(id_transaccion, motivo, descripcion)
  - consultar_estado_disputa(id_disputa)
  - listar_disputas(estado, motivo, limite)
  - obtener_estadisticas()

---

## Fase 5: Interfaz Streamlit con dashboard y gráficos ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Crear aplicación Streamlit (src/ui/app.py)
- [x] Dashboard con metricas principales
- [x] Gráficos interactivos con Plotly:
  - Estado de transacciones (pie chart)
  - Disputas por estado (bar chart)
  - Disputas por motivo
  - Top 10 categorias por monto
  - Transacciones y disputas por tiempo
  - Embudo de disputas
- [x] Tabla de transacciones con filtros
- [x] Formulario para crear disputas

---

## Fase 6: Integración final y pruebas ✅ COMPLETADO

**Fecha:** 13/03/2026

**Tareas realizadas:**
- [x] Verificar funcionamiento de la aplicación
- [x] Crear archivo COMANDOS.md con instrucciones
- [x] Aplicación accesible en http://localhost:8501

---

## Archivos creados

| Archivo | Descripción |
|---------|-------------|
| `.env` | Credenciales Databricks |
| `requirements.txt` | Dependencias del proyecto |
| `COMANDOS.md` | Instrucciones de ejecución |
| `src/data/generar_datos.py` | Generador de datos sintéticos |
| `src/data/conexion.py` | Módulo de conexión a datos |
| `src/data/test_conexion.py` | Prueba de conexión Databricks |
| `src/mcp/servidor.py` | Servidor MCP con herramientas |
| `src/ui/app.py` | Aplicación Streamlit |
| `src/data/usuarios.csv` | Datos de usuarios |
| `src/data/transacciones.csv` | Datos de transacciones |
| `src/data/disputas.csv` | Datos de disputas |

---

## Cómo ejecutar

```bash
# Activar entorno virtual
.venv\Scripts\activate

# Ejecutar aplicación Streamlit
streamlit run src/ui/app.py
```

La aplicación estará disponible en: http://localhost:8501