import argparse
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "0.1.0"


def _split_line_comment(line):
    quote = None
    escaped = False

    for index, character in enumerate(line):
        if escaped:
            escaped = False
            continue
        if character == "\\":
            escaped = True
            continue
        if quote:
            if character == quote:
                quote = None
            continue
        if character in ('"', "'"):
            quote = character
        elif line[index:index + 2] == "//":
            return line[:index], line[index:]

    return line, ""


def transpile_line(line):
    code, comment = _split_line_comment(line)
    stripped = code.strip()
    if not stripped:
        return line.rstrip("\r\n")

    stripped = re.sub(r"\bmatch\s*\((.*?)\)", r"switch(\1)", stripped)
    stripped = re.sub(r"\bcase\s+_:", "default:", stripped)

    if stripped.startswith("elif"):
        stripped = re.sub(r"^elif\b", "else if", stripped, count=1)

    if stripped.startswith("for"):
        match = re.search(r"\((.*?)\)", stripped)
        if match:
            inner_for = match.group(1).replace(",", ";")
            stripped = stripped[:match.start(1)] + inner_for + stripped[match.end(1):]

    if not (
        stripped.endswith(("{", "}", ":", ";"))
        or stripped.startswith("#")
    ):
        stripped += ";"

    indent = code[:len(code) - len(code.lstrip())]
    translated = indent + stripped
    if comment:
        translated += " " + comment
    return translated


def validate_indentation(source):
    depth = 0
    case_bodies = set()

    for number, line in enumerate(source.splitlines(), start=1):
        code, _ = _split_line_comment(line)
        stripped = code.strip()
        if not stripped or stripped.startswith("#"):
            continue

        is_case = bool(re.match(r"^(?:case\b.*|default)\s*:", stripped))
        closing_braces = len(stripped) - len(stripped.lstrip("}"))
        expected_depth = max(0, depth - closing_braces)
        expected_spaces = expected_depth * 4
        if expected_depth in case_bodies and not is_case:
            expected_spaces += 4

        indentation = code[:len(code) - len(code.lstrip())]
        if indentation != " " * expected_spaces:
            raise ValueError(
                "Indentação inválida na linha {}: esperado {} espaço(s).".format(
                    number, expected_spaces
                )
            )

        if is_case:
            case_bodies.add(depth)

        quote = None
        escaped = False
        for character in code:
            if escaped:
                escaped = False
                continue
            if character == "\\":
                escaped = True
                continue
            if quote:
                if character == quote:
                    quote = None
                continue
            if character in ('"', "'"):
                quote = character
            elif character == "{":
                depth += 1
            elif character == "}":
                depth = max(0, depth - 1)

        case_bodies = {case_depth for case_depth in case_bodies if case_depth <= depth}


def _include_directory():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent.parent / "include"
    return Path(__file__).resolve().parent.parent / "include"


def _find_cpp_compiler(requested):
    command_text = requested or os.environ.get("CXX")
    if command_text:
        candidates = shlex.split(command_text, posix=os.name != "nt")
        if os.name == "nt":
            candidates = [
                candidate[1:-1]
                if len(candidate) >= 2 and candidate[0] == candidate[-1]
                and candidate[0] in ('"', "'")
                else candidate
                for candidate in candidates
            ]
    elif platform.system() == "Darwin":
        candidates = ["clang++"]
    else:
        candidates = ["g++"]

    if not candidates or not shutil.which(candidates[0]):
        executable = candidates[0] if candidates else "C++ compiler"
        raise FileNotFoundError(
            "Compilador C++ não encontrado: {}. Instale g++ ou clang++ "
            "e/ou defina a variável CXX.".format(executable)
        )
    return candidates


def compile_carlos(filepath, output=None, cpp_compiler=None):
    source_path = Path(filepath).expanduser().resolve()
    if source_path.suffix.lower() != ".crl":
        raise ValueError("O arquivo de entrada deve ter a extensão .crl.")
    if not source_path.is_file():
        raise FileNotFoundError("Arquivo Carlos não encontrado: {}".format(source_path))

    try:
        source = source_path.read_text(encoding="utf-8")
    except UnicodeError as error:
        raise ValueError("O arquivo Carlos deve estar codificado em UTF-8.") from error

    validate_indentation(source)
    cpp_path = source_path.with_suffix(".cpp")
    cpp_path.write_text(
        "\n".join(transpile_line(line) for line in source.splitlines()),
        encoding="utf-8",
    )

    executable_path = (
        Path(output).expanduser().resolve()
        if output
        else source_path.with_suffix(".exe" if os.name == "nt" else "")
    )
    executable_path.parent.mkdir(parents=True, exist_ok=True)
    command = _find_cpp_compiler(cpp_compiler)
    command.extend([
        str(cpp_path),
        "-o",
        str(executable_path),
        "-I",
        str(_include_directory()),
        "-std=c++17",
        "-O2",
    ])

    result = subprocess.run(command, check=False)
    if result.returncode == 0:
        print("Executável gerado: {}".format(executable_path))
    else:
        print("Falha ao compilar o código C++ (código {}).".format(result.returncode),
              file=sys.stderr)
    return result.returncode


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="carlos",
        description="Transpila um arquivo Carlos para C++ e compila o executável.",
    )
    parser.add_argument("arquivo", nargs="?", help="arquivo de origem .crl")
    parser.add_argument("-o", "--output", help="caminho do executável de saída")
    parser.add_argument(
        "--cxx",
        help="compilador C++ (ou comando); por padrão usa CXX ou g++/clang++",
    )
    parser.add_argument("--version", action="version", version="Carlos {}".format(VERSION))
    args = parser.parse_args(argv)

    if not args.arquivo:
        parser.error("informe um arquivo .crl")

    try:
        return compile_carlos(args.arquivo, args.output, args.cxx)
    except (FileNotFoundError, ValueError, OSError) as error:
        print("Erro: {}".format(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
