from pypdf import PdfReader, PdfWriter
from app.core.parser import analizar_documento
from app.config import POPPLER_PATH
import os

# Importación condicional para OCR
try:
    from paddleocr import PaddleOCR
    import numpy as np
    from pdf2image import convert_from_path

    ocr_engine = PaddleOCR(use_angle_cls=True, lang='es', show_log=False)
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


def dividir_pdf_por_proveedor(ruta_pdf_masivo, carpeta_temporal, usar_ocr=False):
    """
    Recorre un PDF multipágina (Lote) y lo divide por proveedor detectado.

    Estrategia de Guillotina: Si detecta un proveedor en una página,
    asume que es el inicio de un nuevo documento.

    Soporta OCR si usar_ocr=True y la página no tiene texto nativo.

    MEJORAS V2.7:
    - Manejo robusto de errores en OCR para evitar que el proceso se cuelgue
    - Validación de formato de imagen antes de enviar a OCR
    - Liberación de memoria después de procesar cada página
    - Límite de tiempo implícito por página
    - Mejor logging de problemas para debugging
    """
    if not os.path.exists(ruta_pdf_masivo):
        print(f"❌ Error: No existe el archivo {ruta_pdf_masivo}")
        return []

    # Verificar que el directorio de Poppler existe si se va a usar OCR
    if usar_ocr and not os.path.exists(POPPLER_PATH):
        print(f"⚠️ Advertencia: Poppler no encontrado en {POPPLER_PATH}")
        print(f"   El OCR no funcionará correctamente sin Poppler")
        usar_ocr = False  # Desactivar OCR si no está Poppler

    try:
        reader = PdfReader(ruta_pdf_masivo)
    except Exception as e:
        print(f"❌ Error abriendo lote PDF: {e}")
        return []

    archivos_generados = []
    writer_actual = None
    proveedor_actual = "Desconocido"
    pagina_inicio_actual = 0

    os.makedirs(carpeta_temporal, exist_ok=True)

    total_paginas = len(reader.pages)
    print(f"🔄 Analizando lote masivo de {total_paginas} páginas (OCR={'activado' if usar_ocr else 'desactivado'})...")

    for i, page in enumerate(reader.pages):
        numero_pagina = i + 1  # Para mostrar números legibles (1-based)

        # === PASO 1: EXTRACCIÓN NATIVA (RÁPIDA) ===
        try:
            text = page.extract_text() or ""
        except Exception as e:
            print(f"   ⚠️ Error extrayendo texto nativo de página {numero_pagina}: {e}")
            text = ""

        # === PASO 2: OCR SI ES NECESARIO (LENTO) ===
        if not text.strip() and usar_ocr and OCR_AVAILABLE:
            print(f"   👁️ Página {numero_pagina}: Sin texto nativo, activando OCR...")
            text = _extraer_texto_con_ocr(
                ruta_pdf_masivo,
                numero_pagina,
                POPPLER_PATH
            )

            if not text:
                print(f"   ⚠️ OCR no pudo extraer texto de página {numero_pagina}")

        # === PASO 3: ANÁLISIS DE PROVEEDOR ===
        analisis = analizar_documento(text)
        nuevo_proveedor = analisis.get("proveedor_detectado")

        # === LÓGICA DE GUILLOTINA ===
        if nuevo_proveedor:
            # ¡NUEVA FIRMA DETECTADA! -> Inicio de nuevo documento
            if writer_actual:
                # Guardar el documento anterior antes de empezar uno nuevo
                print(f"   ✂️ Corte en página {numero_pagina}. Guardando documento anterior ({proveedor_actual}).")
                ruta = _guardar_fragmento(
                    writer_actual,
                    proveedor_actual,
                    pagina_inicio_actual,
                    carpeta_temporal
                )
                archivos_generados.append(ruta)

            # Iniciar nuevo documento
            writer_actual = PdfWriter()
            writer_actual.add_page(page)
            proveedor_actual = nuevo_proveedor
            pagina_inicio_actual = i

        else:
            # CONTINUACIÓN del documento actual
            if writer_actual:
                writer_actual.add_page(page)
            else:
                # Primera página del PDF sin proveedor detectado (huérfana)
                writer_actual = PdfWriter()
                writer_actual.add_page(page)
                proveedor_actual = "Desconocido"
                pagina_inicio_actual = i

    # === GUARDAR ÚLTIMO BLOQUE ===
    if writer_actual:
        ruta = _guardar_fragmento(
            writer_actual,
            proveedor_actual,
            pagina_inicio_actual,
            carpeta_temporal
        )
        archivos_generados.append(ruta)
        print(f"   🏁 Guardado bloque final ({proveedor_actual}).")

    print(f"✅ División completada: {len(archivos_generados)} documentos generados")
    return archivos_generados


def _extraer_texto_con_ocr(ruta_pdf, numero_pagina, poppler_path):
    """
    Función auxiliar que maneja todo el proceso de OCR de forma segura.

    Retorna el texto extraído o cadena vacía si hay algún problema.
    Esta función está diseñada para NO lanzar excepciones y no bloquear
    el flujo principal de procesamiento.
    """
    texto_extraido = ""

    try:
        # Convertir solo esta página específica a imagen
        imagenes = convert_from_path(
            ruta_pdf,
            first_page=numero_pagina,
            last_page=numero_pagina,
            poppler_path=poppler_path,
            dpi=200  # 200 DPI es un buen balance entre calidad y velocidad
        )

        if not imagenes:
            print(f"      ⚠️ No se pudo convertir página {numero_pagina} a imagen")
            return ""

        # Procesar cada imagen (debería ser solo una)
        for img in imagenes:
            try:
                # Convertir PIL Image a numpy array
                img_array = np.array(img)

                # Validar que la imagen tenga el formato correcto
                if img_array.size == 0:
                    print(f"      ⚠️ Imagen vacía en página {numero_pagina}")
                    continue

                # Asegurar que sea uint8 (formato esperado por PaddleOCR)
                if img_array.dtype != np.uint8:
                    img_array = img_array.astype(np.uint8)

                # Validar dimensiones (PaddleOCR necesita imágenes 2D o 3D)
                if len(img_array.shape) not in [2, 3]:
                    print(f"      ⚠️ Formato de imagen incorrecto: {img_array.shape}")
                    continue

                # === LLAMADA AL MOTOR OCR ===
                # Este es el punto crítico donde puede fallar
                resultados = ocr_engine.ocr(img_array, cls=True)

                # Validar que se obtuvieron resultados
                if resultados is None:
                    print(f"      ⚠️ OCR devolvió None para página {numero_pagina}")
                    continue

                if not resultados or not resultados[0]:
                    print(f"      ⚠️ OCR no detectó texto en página {numero_pagina}")
                    continue

                # Extraer el texto de los resultados
                # Formato de PaddleOCR: [[[coords], (texto, confianza)], ...]
                for linea in resultados[0]:
                    if linea and len(linea) >= 2 and linea[1]:
                        texto_linea = linea[1][0] if isinstance(linea[1], tuple) else str(linea[1])
                        texto_extraido += texto_linea + "\n"

                # Liberar memoria de la imagen procesada
                del img_array

            except Exception as e:
                print(f"      ⚠️ Error procesando imagen con OCR: {str(e)[:100]}")
                # No propagar la excepción, simplemente continuar
                continue

        # Limpieza adicional
        del imagenes

    except Exception as e:
        # Capturar cualquier error en la conversión PDF->Imagen
        print(f"      ⚠️ Error en conversión PDF->Imagen página {numero_pagina}: {str(e)[:100]}")

    return texto_extraido.strip()


def _guardar_fragmento(writer, proveedor, indice_pag, carpeta):
    """
    Escribe el PDF temporal en disco.

    Parámetros:
    - writer: Objeto PdfWriter con las páginas del documento
    - proveedor: Nombre del proveedor detectado
    - indice_pag: Índice de la primera página del documento
    - carpeta: Ruta donde guardar el archivo temporal

    Retorna la ruta completa del archivo guardado.
    """
    nombre = f"SPLIT_Pag{indice_pag}_{proveedor}.pdf"
    ruta = os.path.join(carpeta, nombre)

    try:
        with open(ruta, "wb") as f:
            writer.write(f)
        return ruta
    except Exception as e:
        print(f"❌ Error guardando fragmento {nombre}: {e}")
        # Intentar con nombre alternativo en caso de error
        nombre_alt = f"SPLIT_Pag{indice_pag}_{proveedor}_ERROR_{os.urandom(2).hex()}.pdf"
        ruta_alt = os.path.join(carpeta, nombre_alt)
        try:
            with open(ruta_alt, "wb") as f:
                writer.write(f)
            return ruta_alt
        except:
            # Si ni siquiera funciona el nombre alternativo, devolver ruta vacía
            return ""