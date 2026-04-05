# timelaps-photo-sorter

Script de Python que renombra automáticamente las fotos de una carpeta numerándolas en orden cronológico (`1.jpg`, `2.jpg`, `3.jpg`, ...) para poder importarlas directamente en cualquier software de timelapse.

## ¿Cómo funciona?

1. Lee los metadatos EXIF de cada imagen para obtener **la fecha y hora exacta en que fue tomada**.
2. Si una foto no tiene EXIF (capturas de pantalla, etc.), usa la fecha de última modificación del archivo como alternativa.
3. Ordena todas las imágenes de más antigua a más reciente.
4. Las renombra en dos pasos (primero a nombres temporales) para evitar colisiones accidentales.

## Requisitos

- Python 3.7 o superior
- [Pillow](https://python-pillow.org/) — para leer los datos EXIF:

```bash
pip install -r requirements.txt
```

## Uso

1. Creá una carpeta llamada **`timelaps`** en tu Escritorio.
2. Poné ahí dentro todas las fotos que querés ordenar.
3. Ejecutá el script:

```bash
python timelapsrename.py
```

Las imágenes quedarán renombradas como `1.jpg`, `2.jpg`, `3.jpg`, etc. en orden cronológico.

## Extensiones soportadas

`.jpg` · `.jpeg` · `.png` · `.bmp` · `.tiff` · `.tif` · `.webp` · `.gif`

## Notas

- El script **no borra** ninguna imagen; solo las renombra.
- Si una foto no tiene datos EXIF, se muestra una advertencia `⚠` y se usa la fecha del archivo.
- En Windows, `st_ctime` es la fecha de **creación** del archivo (distinto a Linux donde es el último cambio de metadatos).

## Licencia

MIT
