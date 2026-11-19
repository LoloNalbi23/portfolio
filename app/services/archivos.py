"""Validación, optimización y almacenamiento de archivos en MySQL."""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.datastructures import FileStorage

from app.models.archivo import Archivo

TAMANO_MAXIMO = 2 * 1024 * 1024
FORMATOS_IMAGEN = {"JPEG", "PNG", "WEBP"}


def _leer_archivo(origen):
    if isinstance(origen, (str, Path)):
        ruta = Path(origen)
        datos = ruta.read_bytes()
        nombre = ruta.name
    elif isinstance(origen, FileStorage):
        nombre = Path(origen.filename or "archivo").name
        datos = origen.read()
    else:
        nombre = getattr(origen, "name", "archivo")
        nombre = Path(nombre).name
        datos = origen.read()
    if not datos:
        raise ValueError("El archivo está vacío.")
    if len(datos) > TAMANO_MAXIMO:
        raise ValueError("Cada archivo debe pesar como máximo 2 MB.")
    return nombre, datos


def crear_archivo_imagen(origen, ancho_maximo=1200):
    """Verifica el contenido, reduce el ancho y convierte una imagen a WebP."""
    nombre, datos = _leer_archivo(origen)
    try:
        imagen = Image.open(BytesIO(datos))
        formato_original = imagen.format
        imagen.verify()
        imagen = ImageOps.exif_transpose(Image.open(BytesIO(datos)))
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
        raise ValueError("El archivo no contiene una imagen válida.") from error
    if formato_original not in FORMATOS_IMAGEN:
        raise ValueError("Solo se aceptan imágenes JPG, PNG o WebP.")
    if imagen.width > ancho_maximo:
        alto = round(imagen.height * ancho_maximo / imagen.width)
        imagen = imagen.resize((ancho_maximo, alto), Image.Resampling.LANCZOS)
    if "A" in imagen.getbands():
        imagen = imagen.convert("RGBA")
    else:
        imagen = imagen.convert("RGB")
    salida = BytesIO()
    imagen.save(salida, format="WEBP", quality=82, method=6)
    contenido = salida.getvalue()
    if len(contenido) > TAMANO_MAXIMO:
        raise ValueError("La imagen optimizada supera el límite de 2 MB.")
    return Archivo(
        nombre_original=nombre,
        mime_type="image/webp",
        tamano=len(contenido),
        contenido=contenido,
    )


def crear_archivo_cv(origen):
    """Acepta únicamente un PDF válido de hasta 2 MB."""
    nombre, datos = _leer_archivo(origen)
    if Path(nombre).suffix.lower() != ".pdf" or not datos.startswith(b"%PDF-"):
        raise ValueError("El currículum debe ser un archivo PDF válido.")
    return Archivo(
        nombre_original=nombre,
        mime_type="application/pdf",
        tamano=len(datos),
        contenido=datos,
    )


def eliminar_archivo_si_no_referenciado(archivo):
    """Borra un binario reemplazado solo después de soltar todas sus referencias."""
    if archivo is None:
        return
    from app.models.educacion import Educacion
    from app.models.perfil import Perfil
    from app.models.proyecto import Proyecto

    id_archivo = archivo.id
    db = Archivo.query.session
    db.flush()
    referencias = (
        Perfil.query.filter((Perfil.foto_id == id_archivo) | (Perfil.cv_id == id_archivo)).first()
        or Educacion.query.filter_by(logo_id=id_archivo).first()
        or Proyecto.query.filter_by(imagen_id=id_archivo).first()
    )
    if referencias is None:
        db.delete(archivo)
