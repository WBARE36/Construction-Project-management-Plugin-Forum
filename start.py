"""Host and desktop entry point. Use only files explicitly supplied for this review."""
from datetime import date
from importlib.util import find_spec
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
MODULES = ("PIL","scipy","numpy","openpyxl","pdfplumber","docx","reportlab")


def python(prepare=False):
    if all(find_spec(name) for name in MODULES):
        return Path(sys.executable)
    env = ROOT / ".icpp-venv"
    target = env / ("Scripts/python.exe" if os.name=="nt" else "bin/python")
    if target.is_file() and (env/".ready").is_file():
        return target
    if not prepare:
        raise SystemExit("First run needs Python packages. With permission, run python start.py --prepare.")
    subprocess.run([sys.executable,"-m","venv",str(env)],check=True)
    subprocess.run([str(target),"-m","pip","install","-r",str(ROOT/"requirements.txt")],check=True)
    (env/".ready").touch()
    return target


def launch(args):
    exe = python()
    cmd = [str(exe),"-B",str(ROOT/"review.py")]
    if "--files" not in args:
        return subprocess.call(cmd+args)
    start = args.index("--files")
    end = next((i for i in range(start+1,len(args)) if args[i].startswith("--")), len(args))
    files = [Path(p) for p in args[start+1:end]]
    options = args[:start] + args[end:]
    if any(s in options for s in ("--demo","--project","--files")):
        raise ValueError("Choose one input method. Use --files once for selected files.")
    if not files:
        raise ValueError("Supply at least one file after --files.")
    with TemporaryDirectory() as temp:
        subset = Path(temp)/"Selected files"
        subset.mkdir()
        for p in files:
            dest = subset/p.name
            if (p.is_symlink() or not p.is_file() or dest.exists() or p.name.startswith(".")
                    or p.stat().st_size > 50*1024*1024 or len(files)>120):
                raise ValueError("Choose unique, visible regular files of up to 50 MiB each.")
            shutil.copyfile(p,dest)
        if "--as-of" not in options and all(p.suffix.lower() in (".jpg",".jpeg",".png") for p in files):
            options = [*options,"--as-of",date.today().isoformat()]
            print("Using today's date for image review only:",options[-1])
        return subprocess.call(cmd+options+["--project",str(subset)])


def desktop():
    print("ICPP Studio   /   construction project review\n")
    try:
        python()
    except SystemExit:
        if input("Install Python packages in an isolated folder using the internet? [y/N] ").lower() not in ("y","yes"):
            return 1
        python(prepare=True)
    print("Use the fictional clinic first, or choose a folder containing one approved project.")
    real = input("Press Enter for the example, or type project for your files. ").strip().lower()
    args = ["--demo"]
    if real:
        if real!="project":
            raise ValueError("Type project or leave the prompt blank for the example.")
        try:
            from tkinter import Tk, filedialog
            window = Tk()
            window.withdraw()
            path = filedialog.askdirectory(title="Choose one project folder")
            window.destroy()
        except Exception:
            path = input("Project folder path: ").strip().strip('"')
        if not path:
            raise ValueError("Folder selection cancelled.")
        day = input(f"Review date in YYYY-MM-DD, Enter for {date.today()}: ").strip()
        args = ["--project",path,"--as-of",day or str(date.today())]
    prompt = input("Type safety, drawing, rfi, cost, delay, handover or all. Enter for all. ").strip() or "all"
    print("Preparing a draft. Escalate urgent risks through your site procedure immediately.")
    return launch([prompt]+args)


if __name__=="__main__":
    try:
        if sys.version_info<(3,10):
            raise ValueError("Install Python 3.10 or newer.")
        args=sys.argv[1:]
        if args==["--prepare"]:
            python(prepare=True)
            print("ICPP is ready. OCR requires a separate Tesseract installation.")
        else:
            sys.exit(launch(args) if args else desktop())
    except (OSError,ValueError,subprocess.CalledProcessError) as error:
        sys.exit(str(error))
