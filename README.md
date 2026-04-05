# Photo Sorter by Date

Tenia un montón de fotos de un timelapse todas mezcladas y con nombres al azar (IMG_4821.jpg, foto_final2.jpg, etc). Ningún software de timelapse las levantaba en orden porque leía el nombre, no la fecha real.

Así que hice este script: lee la fecha en que fue tomada cada foto directamente desde los metadatos EXIF, las ordena cronológicamente y las renombra como 1.jpg, 2.jpg, 3.jpg... para que cualquier programa las importe en el orden correcto.

---

## Lo que hace

- Abre cada imagen y lee el tag EXIF `DateTimeOriginal` (la fecha real de captura)
- Si la foto no tiene EXIF (por ejemplo capturas de pantalla o imágenes editadas), usa la fecha de modificación del archivo como plan B y te avisa con un ⚠
- Ordena todo de más vieja a más nueva
- Renombra en dos pasadas para evitar que se pisen los nombres durante el proceso (ej: que el archivo 2.jpg se llame igual que el original mientras se renombra)

## Requisitos

Python 3.7 o superior y Pillow para leer los EXIF:

```bash
pip install -r requirements.txt
```

## Cómo usarlo

1. Creá una carpeta llamada `timelaps` en tu Escritorio
2. Tirale adentro todas las fotos que quieras ordenar
3. Corré el script:

```bash
python timelapsrename.py
```

Listo. Las fotos van a quedar como `1.jpg`, `2.jpg`, `3.jpg`, etc.

## Formatos que reconoce

jpg, jpeg, png, bmp, tiff, tif, webp, gif

## Cosas a tener en cuenta

- No borra nada, solo renombra
- Si una foto no tiene EXIF te avisa pero igual la procesa usando la fecha del archivo
- Fue hecho y probado en Windows, pero debería andar en Mac y Linux también
