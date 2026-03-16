import pandas as pd
from sqlalchemy import create_engine
import os

# =============================
# CONFIGURACION MYSQL
# =============================

usuario = "root"
password = ""
host = "localhost"
database = "farmacia_dw"

engine = create_engine(
    f"mysql+pymysql://{usuario}:{password}@{host}/{database}"
)

print("Conexion a MySQL exitosa")


# =============================
# CARPETA DATOS LIMPIOS
# =============================

carpeta = "datos_limpios"


# =============================
# ORDEN DE CARGA (IMPORTANTE)
# =============================

archivos = [
    ("categoria", "categoria_limpio.csv"),
    ("producto", "producto_limpio.csv"),
    ("usuario", "usuario_limpio.csv"),
    ("sede", "sede_limpio.csv"),
    ("tiempo", "tiempo_limpio.csv"),
    ("hora", "hora_limpio.csv"),
    ("ventas", "ventas_limpio.csv")
]


# =============================
# FUNCION CARGAR TABLA
# =============================

def cargar_tabla(tabla, archivo):

    ruta = os.path.join(carpeta, archivo)

    if not os.path.exists(ruta):
        print(f"Archivo no encontrado: {ruta}")
        return

    df = pd.read_csv(ruta)

    print(f"Cargando {tabla}...")

    df.to_sql(
        tabla,
        engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print(f"Tabla cargada: {tabla}")


# =============================
# EJECUCION
# =============================

for tabla, archivo in archivos:

    try:
        cargar_tabla(tabla, archivo)

    except Exception as e:

        print(f"Error cargando {tabla}: {e}")

print("CARGA COMPLETADA")