# Linguagem Carlos

Carlos é uma linguagem compilada de sintaxe inspirada em C++ e Python. Ela mantém tipos estáticos, bibliotecas e estruturas do ecossistema C++, mas remove o ponto e vírgula no fim das instruções. O compilador transpila arquivos `.crl` para C++17 e usa `g++` ou `clang++` para gerar o executável.

## Recursos atuais

- Tipagem estática com `int`, `long long`, `double`, `char`, `string` e `bool`.
- Blocos delimitados por chaves e indentação obrigatória de quatro espaços por nível.
- Instruções sem ponto e vírgula; o compilador os acrescenta ao gerar C++.
- Condicionais `if`, `elif` e `else`, laços `for`, `while` e `do ... while`, e `match`/`case`.
- Entrada e saída com `cin` e `cout`.
- Contêineres C++ disponíveis por meio de `<carlinho.h>`, incluindo `vector`, `map`, `set` e as variantes `unordered_*`.
- Extensão do Visual Studio Code para arquivos `.crl`, com realce de sintaxe, pares de chaves e comentários `//`.

Carlos é um transpiler, não uma implementação independente do runtime C++. O código gerado segue as regras do C++: por exemplo, `match` vira `switch`, portanto cada `case` deve terminar com `break` se não quiser continuar para o próximo caso.

## Instalação

### Requisitos

- Python 3.10 ou superior e `pip`, para instalar a partir do código-fonte.
- PyInstaller, instalado pelas dependências do projeto.
- Um compilador C++17: `g++` ou `clang++`. No Windows, instale uma distribuição como MinGW-w64 ou LLVM e deixe o compilador no `PATH`.
- Visual Studio Code (opcional, para realce de sintaxe).

### Instalar a partir do repositório

```sh
git clone https://github.com/davidelgado28/Linguagem-Carlos-3.0.git
cd Linguagem-Carlos-3.0
python -m pip install -r requirements.txt
python install.py
```

O instalador constrói um executável Carlos para o sistema atual, instala o binário e `carlinho.h` em um diretório do usuário e copia a extensão para o perfil do VS Code e/ou VS Code Insiders já existente. Reinicie o editor depois da instalação. O instalador não instala Python, um compilador C++ ou o VS Code.

O workflow também publica o executável junto com `install.py`, `carlinho.h` e a extensão em um ZIP por sistema operacional. Extraia o ZIP e execute `python install.py`; nesse formato, o instalador usa o executável incluído e não precisa do PyInstaller nem do código-fonte. Se não existir um perfil do VS Code, instale a extensão copiando `extensions/vscode-carlos` para a pasta de extensões do seu perfil.

O diretório padrão é:

| Sistema | Diretório |
| --- | --- |
| Windows | `%LOCALAPPDATA%\Programs\Carlos` |
| macOS | `~/Library/Application Support/Carlos` |
| Linux | `~/.local/share/carlos` |

Adicione o subdiretório `bin` desse local ao `PATH` para executar `carlos` de qualquer diretório. Para escolher outro local ou pular a extensão:

```sh
python install.py --prefix "caminho/para/Carlos"
python install.py --skip-vscode
```

Em Windows, use o caminho apropriado, por exemplo `python install.py --prefix "D:\Ferramentas\Carlos"`. A compilação de programas Carlos ainda precisa de `g++` ou `clang++`. Para selecionar um compilador ou passar opções no nome do comando, configure `CXX` ou use `--cxx`.

### Instalar somente a extensão do VS Code

Se não quiser construir o compilador, copie `extensions/vscode-carlos` para a pasta `extensions` do perfil do VS Code, usando o nome de destino `carlos-lang.carlos-language-0.1.0` (por exemplo, `%USERPROFILE%\.vscode\extensions\carlos-lang.carlos-language-0.1.0` no Windows ou `~/.vscode/extensions/carlos-lang.carlos-language-0.1.0` no Linux/macOS). A extensão associa `.crl` ao modo de linguagem Carlos e inclui a gramática TextMate e a configuração de edição.

## Primeiro programa

Salve como `ola.crl`:

```cpp
#include <carlinho.h>

using namespace facilitador

int main() {
    string saudacao = "Bem-vindo ao Carlos!"
    cout << saudacao << "\n"
    return 0
}
```

Compile e execute:

```sh
carlos ola.crl
./ola
```

No Windows, o executável gerado termina em `.exe`:

```powershell
.\ola.exe
```

O compilador também pode ser chamado diretamente sem instalação:

```sh
python src/transpiler.py ola.crl
python src/transpiler.py ola.crl --cxx clang++
python src/transpiler.py ola.crl --output build/ola
```

O arquivo C++ intermediário (`ola.cpp`) fica ao lado do arquivo de origem; `--output` altera somente o caminho do executável. `CXX` pode conter o comando e opções, por exemplo `CXX="clang++ -stdlib=libc++"`.

## Guia da linguagem

### Inclusões, tipos e variáveis

Inclua `<carlinho.h>` para acessar a biblioteca padrão C++ e use `facilitador` como namespace. Não há tipo `float`; use `double` para valores fracionários.

```cpp
#include <carlinho.h>
using namespace facilitador

int idade = 25
double saldo = 1500.50
char inicial = 'C'
string nome = "Carlos"
bool ativo = true
long long universo = 999999999999
```

Tipos reconhecidos: `int`, `long long`, `double`, `char`, `string`, `bool` e `void` para funções sem valor de retorno. O cabeçalho rejeita declarações com `float`; `double` é a alternativa.

### Indentação e blocos

Use quatro espaços por nível de bloco. Tabs ou recuos inconsistentes geram um erro antes da compilação C++. As chaves continuam obrigatórias:

```cpp
if (idade >= 18) {
    cout << "Maior de idade\n"
} else {
    cout << "Menor de idade\n"
}
```

### Condicionais e seleção

```cpp
if (nota >= 90) {
    cout << "Aprovado com excelência\n"
} elif (nota >= 70) {
    cout << "Aprovado\n"
} else {
    cout << "Reprovado\n"
}

match (opcao) {
    case 1:
        cout << "Opção 1\n"
        break
    case 2:
        cout << "Opção 2\n"
        break
    case _:
        cout << "Opção padrão\n"
        break
}
```

`elif` é convertido em `else if`, `match` em `switch` e `case _:` em `default:`. Como a seleção usa a semântica de `switch` do C++, escreva `break` para evitar fall-through entre os casos.

### Laços

No cabeçalho de `for`, separe as três expressões por vírgula; o transpiler converte essas vírgulas em ponto e vírgula.

```cpp
for (int i = 0, i < 5, i++) {
    cout << "Iteração: " << i << "\n"
}

int contador = 0
while (contador < 3) {
    cout << contador << "\n"
    contador++
}

int x = 0
do {
    x++
} while (x < 1)
```

### Entrada, saída e funções

`cin`, `cout` e seus operadores `>>`/`<<` são os fluxos de entrada e saída do C++.

```cpp
int idade
string nome
cout << "Digite seu nome e idade: "
cin >> nome >> idade
cout << "Olá, " << nome << ". Você tem " << idade << " anos.\n"
```

Funções usam parâmetros tipados e o tipo de retorno antes do nome:

```cpp
int somar(int a, int b) {
    return a + b
}

void imprimir_mensagem(string mensagem) {
    cout << mensagem << "\n"
}
```

### Vetores, matrizes, mapas e conjuntos

Como Carlos transpila para C++, os contêineres e métodos seguem a biblioteca padrão C++.

```cpp
vector<int> numeros = {1, 2, 3}
int matriz[2][2] = {{1, 2}, {3, 4}}

map<string, int> pontuacao
pontuacao["Carlos"] = 100

set<int> unicos
unicos.insert(10)
```

O cabeçalho também inclui `unordered_map` e `unordered_set`.

## Arquitetura do repositório

```text
.
├── src/
│   └── transpiler.py                 # CLI, validação, tradução para C++ e invocação do compilador C++
├── include/
│   └── carlinho.h                    # cabeçalho padrão Carlos e aliases para a biblioteca C++
├── package_installer.py              # empacota o executável e a extensão em um ZIP por plataforma
├── extensions/
│   └── vscode-carlos/
│       ├── package.json              # manifesto e associação de .crl ao VS Code
│       ├── language-configuration.json# comentários, pares e edição de blocos
│       └── syntaxes/
│           └── carlos.tmLanguage.json# regras TextMate para realce de sintaxe
├── examples/
│   └── hello.crl                     # programa de exemplo
├── tests/
│   └── test_transpiler.py            # testes da tradução de linhas
├── install.py                        # constrói e instala binário, cabeçalho e extensão
├── requirements.txt                  # dependências de build
└── .github/workflows/build.yml       # build do instalador em Windows, Linux e macOS
```

### Fluxo de compilação

1. `src/transpiler.py` lê o `.crl` como UTF-8 e verifica a indentação de quatro espaços por bloco.
2. As instruções são traduzidas linha a linha: terminações recebem `;`, `elif` vira `else if`, `match`/`case _` viram `switch`/`default`, e as vírgulas do cabeçalho `for` viram `;`.
3. O C++ gerado é salvo ao lado do original; o compilador C++ é chamado com `-std=c++17`, otimização e o caminho para `include/carlinho.h`.
4. `install.py` usa PyInstaller para construir o executável do transpiler (ou usa o binário já incluído no ZIP) e instala o binário e o cabeçalho juntos. A extensão declarativa é copiada para o diretório de extensões do VS Code sem depender de serviços externos. `package_installer.py` agrega esses componentes em um ZIP portátil para cada plataforma de build.

## Desenvolvimento e testes

Instale as dependências e execute os testes com:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Para construir o executável manualmente:

```sh
pyinstaller --onefile src/transpiler.py --name carlos
```

O executável aparecerá em `dist/`. Para compilar programas, instale um compilador C++17 e configure `CXX` quando o nome do executável não for `g++` (ou `clang++` no macOS).

## Limitações da versão atual

- A implementação é um transpiler de regras simples, não possui parser completo, inferência de tipos ou mensagens de erro semânticas próprias.
- A sintaxe das expressões e muitas construções seguem o C++17; somente as transformações descritas acima são específicas de Carlos.
- `match` herda as regras de `switch` do C++, incluindo fall-through quando falta `break`.
- A geração do executável depende de `g++` ou `clang++` disponível no sistema. O instalador empacota o transpiler, não o compilador C++.
- A indentação valida blocos delimitados por chaves com quatro espaços por nível; não é uma sintaxe Python baseada em blocos sem chaves.
