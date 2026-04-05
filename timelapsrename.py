# Importamos 'os' (no se usa directamente acá, pero es útil tenerlo por si acaso)
# y 'pathlib' que nos permite trabajar con rutas de archivos de forma cómoda y multiplataforma
import os
import pathlib
# Requiere Pillow: pip install Pillow
# (Pillow es la librería que nos permite abrir imágenes y leer sus datos EXIF)

# Obtenemos la ruta al Escritorio del usuario actual.
# pathlib.Path.home() devuelve algo como C:\Users\Hugo, y le sumamos "Desktop"
DESKTOP = pathlib.Path.home() / "Desktop"

# Nombre de la subcarpeta dentro del escritorio donde el usuario debe poner las fotos
FOLDER_NAME = "timelaps"

# Conjunto de extensiones de imagen que vamos a reconocer.
# Usamos un set (con llaves {}) porque buscar en un set es más rápido que en una lista.
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png",
                    ".bmp", ".tiff", ".tif", ".webp", ".gif"}

# Armamos la ruta completa a la carpeta: ej. C:\Users\Hugo\Desktop\timelaps
folder = DESKTOP / FOLDER_NAME

# Verificamos que la carpeta exista antes de hacer cualquier cosa.
# Si no existe, le avisamos al usuario y cortamos la ejecución con código de error 1.
if not folder.exists():
    print(
        f"La carpeta '{folder}' no existe. Creala en el escritorio y poné las fotos adentro.")
    exit(1)

# Listamos todos los archivos dentro de la carpeta y nos quedamos solo con los que
# son archivos reales (no subcarpetas) y cuya extensión está en nuestra lista de imágenes.
# f.suffix.lower() convierte la extensión a minúsculas para que ".JPG" y ".jpg" sean lo mismo.
images = [
    f for f in folder.iterdir()
    if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
]

# Si no encontramos ninguna imagen, avisamos y salimos sin error (código 0).
if not images:
    print("No se encontraron imágenes en la carpeta.")
    exit(0)


def get_exif_datetime(path: pathlib.Path):
    """Devuelve el timestamp 'Date Taken' (EXIF DateTimeOriginal) si existe, sino None."""

    try:
        # Importamos dentro de la función para que si Pillow no está instalado,
        # el error ocurra acá y lo atrape el except, en vez de romper todo el script.
        from PIL import Image
        from datetime import datetime

        # Abrimos la imagen y leemos sus datos EXIF crudos (un diccionario de tags).
        # Usamos 'with' para que la imagen se cierre automáticamente al terminar.
        with Image.open(path) as img:
            exif_raw = img._getexif()

        # Si la imagen no tiene EXIF para nada, salimos devolviendo None.
        if not exif_raw:
            return None

        # Los datos EXIF usan números (tag IDs) como claves.
        # Probamos los tres tags más comunes para fecha/hora, en orden de preferencia:
        #   36867 = DateTimeOriginal  → cuándo se tomó la foto (el más confiable)
        #   36868 = DateTimeDigitized → cuándo se digitalizó (foto escaneada, etc.)
        #     306 = DateTime          → fecha de última modificación del archivo (menos confiable)
        for tag_id in (36867, 36868, 306):
            if tag_id in exif_raw:
                # El formato EXIF es "YYYY:MM:DD HH:MM:SS", lo convertimos a timestamp Unix
                # (número de segundos desde 1970) para poder comparar fechas fácilmente.
                return datetime.strptime(exif_raw[tag_id], "%Y:%m:%d %H:%M:%S").timestamp()

    except Exception:
        # Si algo falla (imagen corrupta, formato raro, Pillow no instalado, etc.)
        # simplemente ignoramos el error y devolvemos None más abajo.
        pass

    return None


def sort_key(path: pathlib.Path):
    # Esta función le dice al ordenador cómo comparar dos imágenes para sortearlas.
    # Devuelve un número: cuanto más chico, más vieja es la foto → va primero.

    # Primero intentamos obtener la fecha real de captura desde los datos EXIF de la imagen.
    exif_ts = get_exif_datetime(path)

    if exif_ts is not None:
        # Si encontramos fecha EXIF, la usamos directamente. Es el dato más confiable.
        return exif_ts

    # Si no hay EXIF (foto sin metadatos, captura de pantalla, etc.), avisamos al usuario
    # con un símbolo de advertencia y usamos las fechas del sistema de archivos como plan B.
    print(
        f"  ⚠  Sin fecha EXIF en '{path.name}', usando fecha del archivo como fallback")

    stat = path.stat()
    # En Windows st_ctime es la fecha de creación del archivo,
    # st_mtime es la fecha de última modificación.
    # Tomamos la más antigua de las dos para acercarnos lo más posible a cuándo fue tomada.
    return min(stat.st_ctime, stat.st_mtime)


# Ordenamos la lista de imágenes de más vieja a más nueva usando la función sort_key.
# Esto determina el orden final: la foto más antigua será la número 1, etc.
images.sort(key=sort_key)

print(f"Se encontraron {len(images)} imagen(es). Renombrando...")

# ─── PASO 1: renombrar todo a nombres temporales ──────────────────────────────
# Problema: si renombramos directamente "foto.jpg" → "1.jpg", y ya existe un "1.jpg",
# lo pisamos sin querer. Para evitar eso, primero renombramos todo a nombres únicos
# que seguro no colisionan (con prefijo "__timelaps_temp_").
temp_paths = []
for i, img in enumerate(images, start=1):
    # Construimos el nombre temporal, manteniendo la extensión original en minúsculas.
    temp_path = folder / f"__timelaps_temp_{i}{img.suffix.lower()}"
    img.rename(temp_path)          # Movemos/renombramos el archivo en disco
    # Guardamos la ruta temporal para usarla en el paso 2
    temp_paths.append(temp_path)

# ─── PASO 2: renombrar los temporales a los nombres finales ───────────────────
# Ahora sí renombramos de "__timelaps_temp_1.jpg" → "1.jpg", etc.
# Como todos los nombres originales ya no existen (se reemplazaron en el paso 1),
# no hay riesgo de colisión.
for i, temp_path in enumerate(temp_paths, start=1):
    new_name = f"{i}{temp_path.suffix.lower()}"   # Ej: "1.jpg", "2.png", ...
    new_path = folder / new_name
    temp_path.rename(new_path)
    # Le mostramos al usuario cada archivo renombrado
    print(f"  →  {new_name}")

print("¡Listo!")
