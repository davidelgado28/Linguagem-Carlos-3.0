import argparse
import platform
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def create_bundle(executable, output):
    executable = Path(executable).resolve()
    output = Path(output).resolve()
    if not executable.is_file():
        raise FileNotFoundError("Executável Carlos não encontrado: {}".format(executable))

    required = [
        ROOT / "install.py",
        ROOT / "README.md",
        ROOT / "include" / "carlinho.h",
        ROOT / "extensions" / "vscode-carlos" / "package.json",
        ROOT / "extensions" / "vscode-carlos" / "language-configuration.json",
        ROOT / "extensions" / "vscode-carlos" / "syntaxes" / "carlos.tmLanguage.json",
    ]
    missing = [path for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Arquivo necessário para o instalador ausente: {}".format(missing[0]))

    output.parent.mkdir(parents=True, exist_ok=True)
    extension_files = sorted(
        (ROOT / "extensions" / "vscode-carlos").rglob("*")
    )
    with zipfile.ZipFile(str(output), "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(str(executable), executable.name)
        bundle.write(str(ROOT / "install.py"), "install.py")
        bundle.write(str(ROOT / "README.md"), "README.md")
        bundle.write(str(ROOT / "include" / "carlinho.h"), "include/carlinho.h")
        for path in extension_files:
            if path.is_file():
                bundle.write(
                    str(path),
                    str(Path("extensions") / "vscode-carlos" / path.relative_to(
                        ROOT / "extensions" / "vscode-carlos"
                    )),
                )
    print("Pacote de instalação criado: {}".format(output))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Empacota o compilador Carlos, o cabeçalho e a extensão do VS Code."
    )
    parser.add_argument(
        "--executable",
        default=str(ROOT / "dist" / ("carlos.exe" if sys.platform == "win32" else "carlos")),
        help="executável construído pelo PyInstaller",
    )
    parser.add_argument(
        "--output",
        default=str(ROOT / "dist" / "Carlos-{}.zip".format(platform.system())),
        help="caminho do pacote ZIP resultante",
    )
    args = parser.parse_args(argv)
    try:
        create_bundle(args.executable, args.output)
    except OSError as error:
        print("Erro ao empacotar: {}".format(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
