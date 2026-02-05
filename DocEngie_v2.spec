# -*- mode: python ; coding: utf-8 -*-
"""
DocEngie.spec - Configuración de PyInstaller (Versión Final con Fix Cython)
===========================================================================
"""

from PyInstaller.utils.hooks import collect_all, collect_submodules, collect_data_files, copy_metadata
import os

# ==========================================
# CONFIGURACIÓN DE RUTAS
# ==========================================

SPECPATH = os.path.abspath(SPEC)
PROJECT_ROOT = os.path.dirname(SPECPATH)

# Ajusta esto si tu carpeta poppler está en otro sitio
POPPLER_SOURCE = os.path.join(PROJECT_ROOT, 'bin', 'poppler')

# ==========================================
# RECOLECCIÓN AUTOMÁTICA DE LIBRERÍAS (HOOKS)
# ==========================================

print("🔍 Recolectando dependencias complejas...")

# 1. PADDLEOCR
tmp_paddleocr = collect_all('paddleocr')
datas_paddle = tmp_paddleocr[0]
binaries_paddle = tmp_paddleocr[1]
hiddenimports_paddle = tmp_paddleocr[2]

# 2. PADDLE (Framework base)
# Importante para evitar errores en paddle.base
tmp_paddle = collect_all('paddle')
datas_paddle += tmp_paddle[0]
binaries_paddle += tmp_paddle[1]
hiddenimports_paddle += tmp_paddle[2]

# 3. CYTHON (<<<< NUEVO FIX PARA EL ERROR CppSupport)
# Esto soluciona el error: FileNotFoundError ... Cython\Utility\CppSupport.cpp
print("🔍 Aplicando parche para Cython...")
tmp_cython = collect_all('Cython')
datas_cython = tmp_cython[0]
binaries_cython = tmp_cython[1]
hiddenimports_cython = tmp_cython[2]


# ==========================================
# RECOLECCIÓN DE POPPLER
# ==========================================

datas_poppler = []

if os.path.exists(POPPLER_SOURCE):
    print(f"📦 Empaquetando Poppler desde: {POPPLER_SOURCE}")
    # Copiamos la carpeta entera a 'bin/poppler' dentro del exe/carpeta
    datas_poppler.append((POPPLER_SOURCE, 'bin/poppler'))
else:
    print(f"⚠️ ADVERTENCIA: No se encuentra Poppler en {POPPLER_SOURCE}")

# ==========================================
# DATOS DEL PROYECTO
# ==========================================

# Dejamos esto vacío para que copies el JSON y las carpetas 'data' a mano
# después de compilar, así es más flexible.
datas_proyecto = []

# ==========================================
# FIX METADATA (Para error imageio)
# ==========================================
print("🔍 Copiando metadatos de librerías...")
datas_metadata = []
try:
    datas_metadata += copy_metadata('imageio')   # <--- EL FIX DE AHORA
    datas_metadata += copy_metadata('tqdm')      # <--- Probablemente sea el siguiente, nos adelantamos
    datas_metadata += copy_metadata('packaging') # <--- Preventivo
except Exception as e:
    print(f"⚠️ Aviso: No se pudieron copiar algunos metadatos: {e}")

# ==========================================
# ANÁLISIS DE LA APLICACIÓN
# ==========================================

a = Analysis(
    ['main.py'],
    pathex=[PROJECT_ROOT],
    # AQUI JUNTAMOS TODOS LOS BINARIOS RECOLECTADOS
    binaries=binaries_paddle + binaries_cython,

    # AQUI JUNTAMOS TODOS LOS DATOS (Poppler + Paddle + Cython)
    datas=datas_paddle + datas_poppler + datas_cython + datas_proyecto + datas_metadata,

    # AQUI JUNTAMOS TODOS LOS IMPORTS OCULTOS
    hiddenimports=hiddenimports_paddle + hiddenimports_cython + [
        'numpy',
        'PIL',
        'cv2',
        'customtkinter',
        'packaging',
        'logging',
        # --- AÑADIDOS NUEVOS ---
        'pyclipper',  # <--- EL CULPABLE DE AHORA
        'shapely',    # <--- Suele pedirlo después
        'skimage',    # <--- Procesamiento de imagen
        'imgaug',     # <--- Aumentación de imágenes
        'scipy.io',   # <--- A veces lo pide
        'lmdb',
        'requests',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'pytest',
        'IPython',
    ],
    noarchive=False,
    optimize=0,
)

# ==========================================
# GENERACIÓN DEL EJECUTABLE
# ==========================================

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True, # MODO CARPETA (ONEDIR) - RECOMENDADO AHORA MISMO
    name='DocEngie',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True, # DÉJALO EN TRUE PARA VER ERRORES
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# ==========================================
# COLECCIÓN FINAL
# ==========================================

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DocEngie',
)