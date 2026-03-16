import pandas as pd
import os
import unicodedata
import re

# =============================
# CONFIGURACIÓN
# =============================

archivo = "dataset_farmacia_v2.xlsx"

hojas = {
    "categoria": "CATEGORIA",
    "producto": "PRODUCTO",
    "usuario": "USUARIO",
    "sede": "SEDE",
    "tiempo": "TIEMPO",
    "hora": "HORA",
    "ventas": "VENTAS"
}

# =============================
# FUNCION LIMPIAR TEXTO
# =============================

def limpiar_texto(texto):

    if pd.isnull(texto):
        return texto

    texto = unicodedata.normalize('NFKD', str(texto)).encode('ASCII', 'ignore').decode('ASCII')

    texto = re.sub(r'[^a-zA-Z0-9\s@._-]', '', texto)

    return texto.title().strip()


# =============================
# VALIDAR EMAIL
# =============================

def validar_email(email):

    if pd.isnull(email):
        return False

    patron = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

    return bool(re.match(patron, str(email)))


# =============================
# VERIFICAR DATASET
# =============================

if not os.path.exists(archivo):

    print("No se encontro el dataset")
    exit()

print("Dataset encontrado")

# =============================
# EXTRACT
# =============================

excel = pd.ExcelFile(archivo)

dataframes = {}

for nombre, hoja in hojas.items():

    df = pd.read_excel(excel, hoja)

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    dataframes[nombre] = df

print("Datos cargados")

# =============================
# LIMPIEZA TEXTO
# =============================

for nombre, df in dataframes.items():

    df = df.dropna(how="all")

    columnas_texto = df.select_dtypes(include=['object','string']).columns

    for col in columnas_texto:

        df[col] = df[col].apply(limpiar_texto)

    dataframes[nombre] = df

print("Texto limpio")

# =============================
# VALIDACION CORREO
# =============================

errores = {}

if "usuario" in dataframes:

    df = dataframes["usuario"]

    if "correo" in df.columns:

        df["correo_valido"] = df["correo"].apply(validar_email)

        errores_email = df[df["correo_valido"] == False]

        if len(errores_email) > 0:

            errores["usuario_correo_error"] = errores_email

        df = df[df["correo_valido"] == True]

        dataframes["usuario"] = df

print("Correos validados")

# =============================
# LIMPIEZA NUMERICA
# =============================

if "ventas" in dataframes:

    df = dataframes["ventas"]

    if "cantidad" in df.columns:
        df["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce")

    if "precio_unitario" in df.columns:
        df["precio_unitario"] = pd.to_numeric(df["precio_unitario"], errors="coerce")

    if "cantidad" in df.columns and "precio_unitario" in df.columns:
        df["total_venta"] = df["cantidad"] * df["precio_unitario"]

    dataframes["ventas"] = df

print("Datos numericos corregidos")

# =============================
# FORMATO FECHAS YYYYMMDD
# =============================

if "tiempo" in dataframes:

    df = dataframes["tiempo"]

    if "fecha" in df.columns:

        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

        df["fecha"] = df["fecha"].dt.strftime("%Y%m%d")

    dataframes["tiempo"] = df


if "ventas" in dataframes:

    df = dataframes["ventas"]

    if "fecha" in df.columns:

        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

        df["fecha"] = df["fecha"].dt.strftime("%Y%m%d")

    dataframes["ventas"] = df

print("Fechas normalizadas")

# =============================
# ELIMINAR DUPLICADOS
# =============================

for nombre, df in dataframes.items():

    df = df.drop_duplicates()

    dataframes[nombre] = df

print("Duplicados eliminados")

# =============================
# EXPORTAR DATOS LIMPIOS
# =============================

salida = "datos_limpios"

if not os.path.exists(salida):

    os.makedirs(salida)

for nombre, df in dataframes.items():

    ruta = f"{salida}/{nombre}_limpio.csv"

    if os.path.exists(ruta):
        os.remove(ruta)

    df.to_csv(ruta, index=False)

    print("Archivo generado:", ruta)

# =============================
# EXPORTAR ERRORES
# =============================

if len(errores) > 0:

    carpeta_error = "datos_error"

    if not os.path.exists(carpeta_error):

        os.makedirs(carpeta_error)

    for nombre, df in errores.items():

        ruta = f"{carpeta_error}/{nombre}.csv"

        if os.path.exists(ruta):
            os.remove(ruta)

        df.to_csv(ruta, index=False)

        print("Errores guardados:", ruta)

print("ETL COMPLETADO")