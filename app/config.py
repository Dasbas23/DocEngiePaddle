import os
import sys

# ==========================================
# CONFIGURACIÓN DE RUTAS (SISTEMA HÍBRIDO MEJORADO)
# ==========================================

# Detectamos si estamos corriendo como ejecutable compilado (.exe) o como script (.py)
if getattr(sys, 'frozen', False):
    # MODO EXE: Tenemos DOS rutas importantes:
    # 1. _MEIPASS: Donde PyInstaller descomprime los recursos temporales
    # 2. sys.executable: Donde está el .exe del usuario (para datos persistentes)

    # Para archivos que deben persistir (JSON, logs, PDFs procesados)
    BASE_DIR = os.path.dirname(sys.executable)

    # Para recursos empaquetados (como Poppler)
    RESOURCE_DIR = sys._MEIPASS
else:
    # MODO SCRIPT: La ruta base es subir dos niveles desde este archivo
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    RESOURCE_DIR = BASE_DIR

# --- DEFINICIÓN DE RUTAS RELATIVAS ---

# Archivo de base de datos (persistente, debe estar junto al .exe)
PROVIDERS_JSON_PATH = os.path.join(BASE_DIR, "data", "proveedores.json")

# Carpetas de trabajo (persistentes)
DEFAULT_INPUT_DIR = os.path.join(BASE_DIR, "data", "input")
DEFAULT_OUTPUT_DIR = os.path.join(BASE_DIR, "data", "output")
DEFAULT_ERROR_DIR = os.path.join(DEFAULT_OUTPUT_DIR, "Revision_Manual")

# RUTAS DE MOTORES EXTERNOS (OCR)
# La estrategia es: en desarrollo, usa la carpeta local.
# En producción (exe), usa la carpeta descomprimida por PyInstaller.
BIN_DIR = os.path.join(RESOURCE_DIR, "bin")

# Ruta a la carpeta 'bin' de Poppler
POPPLER_PATH = os.path.join(BIN_DIR, "poppler", "Library", "bin")

# ==========================================
# CONFIGURACIÓN CRÍTICA DE DLLs PARA POPPLER
# ==========================================
# Este bloque DEBE ejecutarse al importar el módulo, ANTES de que pdf2image
# intente usar Poppler. Es por eso que está aquí y no en otra parte.

if os.path.exists(POPPLER_PATH):
    print(f"📍 Poppler detectado en: {POPPLER_PATH}")

    # PASO 1: Añadir al PATH del sistema (para búsqueda de ejecutables)
    # Colocamos al PRINCIPIO para que tenga prioridad sobre cualquier otra instalación
    os.environ['PATH'] = POPPLER_PATH + os.pathsep + os.environ.get('PATH', '')

    # PASO 2: Configurar búsqueda de DLLs (Python 3.8+)
    # Esto le dice a Windows dónde buscar las DLLs cuando pdftoppm.exe se ejecute
    if sys.platform == 'win32':
        try:
            # Este es el método moderno y robusto en Python 3.8+
            os.add_dll_directory(POPPLER_PATH)
            print("✅ DLL directory configurado correctamente")
        except AttributeError:
            # Python < 3.8 no tiene add_dll_directory, usamos fallback
            print("⚠️ Python < 3.8 detectado, usando método alternativo")
            # En versiones antiguas, modificar PATH suele ser suficiente
            pass
        except OSError as e:
            print(f"⚠️ No se pudo configurar DLL directory: {e}")
            # Continuar de todas formas, a veces funciona sin esto
            pass
else:
    print(f"⚠️ ADVERTENCIA: No se encuentra Poppler en {POPPLER_PATH}")
    print("   El OCR de imágenes escaneadas no funcionará.")

# Logs
LOG_DIR = os.path.join(BASE_DIR, "data", "logs")

# Título APP
TITULO_APP = "⚙️ ClassDoc Engine"

# Versión actual
VERSION_ACTUAL = "v2.6 (OCR_Paddle)"


# ==========================================
# FUNCIONES DE UTILIDAD PARA DEBUGGING
# ==========================================

def verificar_entorno():
    """
    Función de diagnóstico para verificar que todo está configurado correctamente.
    Útil para debugging en el .exe
    """
    print("\n" + "=" * 50)
    print("VERIFICACIÓN DE ENTORNO")
    print("=" * 50)
    print(f"Modo de ejecución: {'EXE (Congelado)' if getattr(sys, 'frozen', False) else 'Script (Desarrollo)'}")
    print(f"BASE_DIR: {BASE_DIR}")
    print(f"RESOURCE_DIR: {RESOURCE_DIR}")
    print(f"POPPLER_PATH: {POPPLER_PATH}")
    print(f"¿Existe Poppler?: {os.path.exists(POPPLER_PATH)}")

    if os.path.exists(POPPLER_PATH):
        archivos = os.listdir(POPPLER_PATH)
        print(f"Archivos en Poppler ({len(archivos)}): {archivos[:5]}...")  # Primeros 5

    print(f"PATH actual: {os.environ.get('PATH', '')[:200]}...")  # Primeros 200 chars
    print("=" * 50 + "\n")

# Descomentar la siguiente línea si quieres ver la verificación al iniciar
# verificar_entorno()