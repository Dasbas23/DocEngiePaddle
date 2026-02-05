import sys
import os
from datetime import datetime
from app.gui.main_window import PDFClassifierApp

# --- 📝 BLOQUE DE LOGS (Redirección de Consola) ---

# Si estamos en el EXE compilado, redirigimos los print a un archivo
if getattr(sys, 'frozen', False):
    # 1. Crear carpeta logs si no existe
    # Usamos sys.executable para saber dónde está el .exe
    base_dir = os.path.dirname(sys.executable)
    log_dir = os.path.join(base_dir, 'data', 'logs')
    os.makedirs(log_dir, exist_ok=True)

    # 2. Nombre del log con fecha (para no machacar)
    log_name = f"debug_{datetime.now().strftime('%Y-%m-%d')}.txt"
    log_file = os.path.join(log_dir, log_name)

    # 3. Redirigir stdout (print) y stderr (errores) al archivo
    # 'a' = append (añadir al final)
    sys.stdout = open(log_file, "a", encoding="utf-8", buffering=1)
    sys.stderr = sys.stdout

    print(f"\n{'=' * 40}")
    print(f"🚀 INICIO DE SESIÓN: {datetime.now()}")
    print(f"{'=' * 40}\n")
# ----------------------------------------------------

if __name__ == "__main__":
    app = PDFClassifierApp()
    app.mainloop()
