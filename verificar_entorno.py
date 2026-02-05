"""
Script de Verificación Pre-Compilación
======================================

Este script verifica que tu entorno está configurado correctamente
ANTES de intentar compilar con PyInstaller.

Ejecuta esto cada vez antes de compilar para detectar problemas temprano.
"""

import os
import sys
import subprocess
from pathlib import Path


class Colors:
    """Colores ANSI para la consola"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.ENDC}\n")


def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")


def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.ENDC}")


def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")


def print_info(text):
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.ENDC}")


def verificar_python():
    """Verifica la versión de Python"""
    print_header("1. VERIFICACIÓN DE PYTHON")

    version = sys.version_info
    print_info(f"Versión: Python {version.major}.{version.minor}.{version.micro}")

    if version.major != 3:
        print_error("Necesitas Python 3.x")
        return False

    if version.minor < 8:
        print_warning(f"Python 3.{version.minor} es antiguo. Recomendado: 3.11+")
        print_warning("La función os.add_dll_directory() no estará disponible")
    else:
        print_success(f"Python 3.{version.minor} es compatible")

    return True


def verificar_librerias():
    """Verifica que todas las librerías necesarias están instaladas"""
    print_header("2. VERIFICACIÓN DE LIBRERÍAS")

    librerias_requeridas = [
        ('customtkinter', 'CustomTkinter (GUI)'),
        ('pypdf', 'PyPDF (lectura de PDFs)'),
        ('pdf2image', 'pdf2image (conversión a imágenes)'),
        ('paddleocr', 'PaddleOCR (OCR con IA)'),
        ('paddle', 'PaddlePaddle (framework de IA)'),
        ('numpy', 'NumPy (arrays numéricos)'),
        ('PIL', 'Pillow (procesamiento de imágenes)'),
        ('PyInstaller', 'PyInstaller (empaquetado)'),
    ]

    todas_ok = True

    for modulo, nombre in librerias_requeridas:
        try:
            __import__(modulo)
            print_success(f"{nombre} instalado")
        except ImportError:
            print_error(f"{nombre} NO instalado")
            print_info(f"   Instálalo con: pip install {modulo}")
            todas_ok = False

    return todas_ok


def verificar_poppler():
    """Verifica que Poppler existe y es funcional"""
    print_header("3. VERIFICACIÓN DE POPPLER")

    # Detectar la ruta del proyecto (donde está este script)
    project_root = Path(__file__).parent
    poppler_path = project_root / 'bin' / 'poppler' / 'Library' / 'bin'

    print_info(f"Buscando en: {poppler_path}")

    if not poppler_path.exists():
        print_error("No se encuentra la carpeta de Poppler")
        print_info("Deberías tener: bin/poppler/Library/bin/")
        return False

    print_success("Carpeta de Poppler encontrada")

    # Verificar archivos críticos
    archivos_criticos = [
        'pdftoppm.exe',
        'pdfinfo.exe',
        'libpng16.dll',
        'zlib.dll',
        'freetype.dll',
    ]

    archivos_encontrados = list(poppler_path.glob('*'))
    nombres_archivos = [f.name for f in archivos_encontrados]

    print_info(f"Archivos en Poppler: {len(archivos_encontrados)}")

    todos_ok = True
    for archivo in archivos_criticos:
        if archivo in nombres_archivos:
            print_success(f"  {archivo}")
        else:
            print_warning(f"  {archivo} NO encontrado (puede causar errores)")
            todos_ok = False

    # Intentar ejecutar pdftoppm para verificar que funciona
    pdftoppm = poppler_path / 'pdftoppm.exe'
    if pdftoppm.exists():
        try:
            result = subprocess.run(
                [str(pdftoppm), '-h'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                print_success("pdftoppm.exe ejecuta correctamente")
            else:
                print_error("pdftoppm.exe falla al ejecutarse")
                print_info(f"   Error: {result.stderr.decode('utf-8', errors='ignore')}")
                todos_ok = False
        except Exception as e:
            print_error(f"No se pudo ejecutar pdftoppm: {e}")
            todos_ok = False

    return todos_ok


def verificar_archivos_proyecto():
    """Verifica que existen los archivos clave del proyecto"""
    print_header("4. VERIFICACIÓN DE ARCHIVOS DEL PROYECTO")

    project_root = Path(__file__).parent

    archivos_importantes = [
        ('main.py', 'Punto de entrada'),
        ('app/config.py', 'Configuración'),
        ('app/core/pdf_processor.py', 'Procesador de PDFs'),
        ('app/core/parser.py', 'Analizador de documentos'),
        ('app/core/splitter.py', 'Divisor de PDFs'),
        ('app/gui/main_window.py', 'Interfaz gráfica'),
        ('data/proveedores.json', 'Base de datos de proveedores'),
        ('DocEngie.spec', 'Configuración de PyInstaller'),
    ]

    todos_ok = True
    for ruta, descripcion in archivos_importantes:
        archivo = project_root / ruta
        if archivo.exists():
            print_success(f"{descripcion}: {ruta}")
        else:
            print_error(f"{descripcion} NO encontrado: {ruta}")
            todos_ok = False

    return todos_ok


def verificar_carpetas():
    """Verifica y crea carpetas necesarias"""
    print_header("5. VERIFICACIÓN DE ESTRUCTURA DE CARPETAS")

    project_root = Path(__file__).parent

    carpetas_necesarias = [
        'data',
        'data/input',
        'data/output',
        'data/logs',
    ]

    for carpeta in carpetas_necesarias:
        ruta = project_root / carpeta
        if ruta.exists():
            print_success(f"{carpeta}/ existe")
        else:
            print_warning(f"{carpeta}/ no existe, creándola...")
            try:
                ruta.mkdir(parents=True, exist_ok=True)
                print_success(f"{carpeta}/ creada")
            except Exception as e:
                print_error(f"Error creando {carpeta}/: {e}")
                return False

    return True


def test_ocr_rapido():
    """Prueba rápida de que PaddleOCR se puede cargar"""
    print_header("6. TEST DE CARGA DE PADDLEOCR")

    try:
        print_info("Intentando cargar PaddleOCR...")
        from paddleocr import PaddleOCR

        print_info("Inicializando motor OCR (puede tardar)...")
        ocr = PaddleOCR(use_angle_cls=True, lang='es', show_log=False)

        print_success("PaddleOCR inicializado correctamente")
        print_info("Esto significa que los modelos de IA están disponibles")
        return True

    except Exception as e:
        print_error(f"Error cargando PaddleOCR: {e}")
        print_warning("Esto NO impide la compilación, pero el OCR podría fallar en el .exe")
        return False


def generar_reporte():
    """Genera un reporte final de la verificación"""
    print_header("RESUMEN DE VERIFICACIÓN")

    resultados = {
        'Python': verificar_python(),
        'Librerías': verificar_librerias(),
        'Poppler': verificar_poppler(),
        'Archivos': verificar_archivos_proyecto(),
        'Carpetas': verificar_carpetas(),
        'OCR': test_ocr_rapido(),
    }

    print(f"\n{Colors.BOLD}Resultados:{Colors.ENDC}\n")

    for componente, resultado in resultados.items():
        if resultado:
            print_success(f"{componente}: OK")
        else:
            print_error(f"{componente}: FALLO")

    todos_ok = all(resultados.values())

    print("\n" + "=" * 60 + "\n")

    if todos_ok:
        print_success("✨ LISTO PARA COMPILAR ✨")
        print_info("\nPuedes ejecutar: pyinstaller --clean DocEngie.spec")
    else:
        print_error("⚠️  HAY PROBLEMAS QUE RESOLVER ⚠️")
        print_info("\nRevisa los errores arriba antes de compilar")

    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    print_header("VERIFICADOR PRE-COMPILACIÓN DE DOCENGIE")
    print_info("Este script verifica que tu entorno está listo para compilar")

    try:
        generar_reporte()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Verificación cancelada por el usuario{Colors.ENDC}")
    except Exception as e:
        print_error(f"\nError inesperado: {e}")
        import traceback

        traceback.print_exc()