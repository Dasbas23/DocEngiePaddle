# -*- mode: python ; coding: utf-8 -*-
"""
Configuración mejorada de PyInstaller para DocEngie con PaddleOCR
Resuelve problemas de:
- Librerías OCR no reconocidas
- Fallo en proceso de división de documentos
- Inclusión correcta de modelos de PaddleOCR
"""

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_dynamic_libs
import os

# ==========================================
# PASO 1: RECOLECCIÓN DE DEPENDENCIAS OCR
# ==========================================

datas = []
binaries = []
hiddenimports = []

# PaddleOCR y sus dependencias (esto ya lo tenías, pero lo mejoramos)
for pkg in ['paddleocr', 'paddlepaddle', 'paddlepaddle_gpu']:
    try:
        tmp_ret = collect_all(pkg)
        datas += tmp_ret[0]
        binaries += tmp_ret[1]
        hiddenimports += tmp_ret[2]
    except Exception:
        pass  # Si no existe paddlepaddle_gpu, no pasa nada

# Recoger archivos de datos de PaddleOCR (CRÍTICO para modelos)
try:
    paddle_data = collect_data_files('paddleocr', include_py_files=True)
    datas += paddle_data
except Exception as e:
    print(f"⚠️ Advertencia recolectando datos de PaddleOCR: {e}")

# Bibliotecas de visión computacional necesarias
for lib in ['cv2', 'PIL', 'numpy', 'scipy']:
    try:
        tmp_ret = collect_all(lib)
        datas += tmp_ret[0]
        binaries += tmp_ret[1]
        hiddenimports += tmp_ret[2]
    except Exception:
        pass

# PDF2Image (necesita Poppler)
try:
    tmp_ret = collect_all('pdf2image')
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]
except Exception:
    pass

# ==========================================
# PASO 2: INCLUIR ARCHIVOS DE LA APLICACIÓN
# ==========================================

# Incluir el archivo de configuración de proveedores (IMPORTANTE)
datas += [
    ('data/proveedores.json', 'data'),
]

# Incluir la carpeta bin con Poppler (si la tienes en tu proyecto)
# Ajusta esta ruta según dónde tengas Poppler
if os.path.exists('bin/poppler'):
    datas += [('bin/poppler', 'bin/poppler')]

# ==========================================
# PASO 3: IMPORTS OCULTOS ADICIONALES
# ==========================================

# Estos son módulos que PyInstaller a veces no detecta automáticamente
hiddenimports += [
    'paddleocr',
    'paddleocr.ppocr',
    'paddleocr.ppocr.utils',
    'paddleocr.tools',
    'paddle',
    'paddle.fluid',
    'paddle.vision',
    'numpy.core._methods',
    'numpy.lib.format',
    'cv2',
    'PIL._tkinter_finder',
    'pkg_resources.py2_warn',
    'packaging.version',
    'packaging.specifiers',
    'packaging.requirements',
    # Para CustomTkinter
    'customtkinter',
    'tkinter',
    'tkinter.ttk',
    # Para pypdf
    'pypdf',
    'pypdf._reader',
    'pypdf._writer',
]

# ==========================================
# PASO 4: ANÁLISIS Y COMPILACIÓN
# ==========================================

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Excluir paquetes que no necesitamos para reducir tamaño
        'matplotlib',
        'torch',
        'tensorflow',
        'pytest',
    ],
    noarchive=False,
    optimize=0,  # No optimizar para facilitar debug
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DocEngie',
    debug=False,  # Cambiar a True si necesitas ver errores detallados
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Comprimir ejecutable
    console=True,  # Mostrar consola para ver mensajes de error
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Añade aquí tu icono si tienes uno
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DocEngie',
)
