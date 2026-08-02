import os
import sys
import subprocess
import shutil
from pathlib import Path

def build():
    print("==================================================")
    print("[BUILD] COMPILADOR Y GENERADOR DE APLICACION BARBERIA MENPO")
    print("==================================================")
    
    app_dir = Path(__file__).resolve().parent
    os.chdir(app_dir)
    
    icon_path = app_dir / "statics" / "img" / "paper.ico"
    spec_path = app_dir / "barberia_menpo.spec"
    
    if not icon_path.exists():
        print(f"[ERROR] El icono {icon_path} no existe.")
        return
        
    print(f"[INFO] Icono detectado: {icon_path}")
    
    # 1. Asegurar instalación de PyInstaller en el entorno
    try:
        import PyInstaller
        print("[INFO] PyInstaller detectado.")
    except ImportError:
        print("[BUILD] Instalando PyInstaller en el entorno virtual...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # 2. Ejecutar PyInstaller
    print("[BUILD] Compilando aplicacion ejecutable con PyInstaller...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "-y",
        str(spec_path)
    ]
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        dist_dir = app_dir / "dist" / "BarberiaMenpo"
        print("==================================================")
        print("[EXITO] COMPILACION COMPLETADA SATISFACTORIAMENTE")
        print(f"[DIR] La aplicacion ejecutable lista para exportar esta en:\n   {dist_dir}")
        print(f"[EXE] Ejecutable principal: BarberiaMenpo.exe")
        print("==================================================")
    else:
        print("[ERROR] Error durante la compilacion con PyInstaller.")

if __name__ == "__main__":
    build()
