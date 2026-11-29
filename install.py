import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXTENSION_SOURCE = ROOT / "extensions" / "vscode-carlos"


def default_prefix():
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return base / "Programs" / "Carlos"
    if platform.system() == "Darwin":
        return Path.home() / "Library" / "Application Support" / "Carlos"
    return Path.home() / ".local" / "share" / "carlos"


def vscode_extension_roots():
    home = Path.home()
    candidates = [
        (home / ".vscode", "code"),
        (home / ".vscode-insiders", "code-insiders"),
    ]
    roots = []
    for profile, command in candidates:
        if profile.exists() or shutil.which(command):
            roots.append(profile / "extensions")
    return roots


def build_compiler(destination):
    bundled_executable = ROOT / ("carlos.exe" if os.name == "nt" else "carlos")
    if bundled_executable.is_file():
        return bundled_executable

    build_dir = destination / "build"
    dist_dir = destination / "dist"
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        "--onefile",
        "--name",
        "carlos",
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(build_dir),
        "--specpath",
        str(destination),
        str(ROOT / "src" / "transpiler.py"),
    ]
    subprocess.run(command, cwd=str(ROOT), check=True)
    executable = "carlos.exe" if os.name == "nt" else "carlos"
    return dist_dir / executable


def install(args):
    prefix = Path(args.prefix).expanduser().resolve() if args.prefix else default_prefix()
    bin_dir = prefix / "bin"
    include_dir = prefix / "include"
    bin_dir.mkdir(parents=True, exist_ok=True)
    include_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="carlos-build-") as temporary:
        compiler = build_compiler(Path(temporary))
        installed_name = "carlos.exe" if os.name == "nt" else "carlos"
        shutil.copy2(str(compiler), str(bin_dir / installed_name))

    shutil.copy2(str(ROOT / "include" / "carlinho.h"),
                 str(include_dir / "carlinho.h"))

    installed_extensions = []
    if not args.skip_vscode:
        if not EXTENSION_SOURCE.is_dir():
            raise FileNotFoundError("Extensão do VS Code ausente: {}".format(EXTENSION_SOURCE))
        for extensions_dir in vscode_extension_roots():
            target = extensions_dir / "carlos-lang.carlos-language-0.1.0"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(str(EXTENSION_SOURCE), str(target), dirs_exist_ok=True)
            installed_extensions.append(target)

    print("Carlos instalado em: {}".format(prefix))
    print("Compilador: {}".format(bin_dir / ("carlos.exe" if os.name == "nt" else "carlos")))
    print("Cabeçalho: {}".format(include_dir / "carlinho.h"))
    if installed_extensions:
        for extension in installed_extensions:
            print("Extensão do VS Code: {}".format(extension))
        print("Reinicie o VS Code para ativar o destaque da sintaxe.")
    elif args.skip_vscode:
        print("Instalação da extensão do VS Code ignorada.")
    else:
        print("VS Code não encontrado; a extensão não foi instalada.")
        print("Copie a pasta extensions/vscode-carlos para o diretório de extensões do VS Code.")

    print("Adicione {} ao PATH para usar o comando 'carlos'.".format(bin_dir))


def main():
    parser = argparse.ArgumentParser(
        description="Constrói e instala o compilador Carlos e a extensão do VS Code."
    )
    parser.add_argument(
        "--prefix",
        help="diretório de instalação (padrão: diretório do usuário)",
    )
    parser.add_argument(
        "--skip-vscode",
        action="store_true",
        help="instala somente o compilador e o cabeçalho",
    )
    args = parser.parse_args()

    try:
        install(args)
    except subprocess.CalledProcessError as error:
        print("Falha ao construir o compilador (código {}).".format(error.returncode),
              file=sys.stderr)
        return error.returncode or 1
    except (FileNotFoundError, OSError) as error:
        print("Erro na instalação: {}".format(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
