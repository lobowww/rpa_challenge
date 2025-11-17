# RPA Challenge - Desafio de Automação com Python

## 📝 Sobre o Projeto

Este projeto é uma solução automatizada para o desafio RPA Challenge(https://rpachallenge.com/). O objetivo é preencher um formulário dinâmico utilizando dados de uma planilha Excel.

O maior desfio encontrado deste site são os campos de input, que mudam de posição e de atributos a cada envio de dados(ou refresh), o que exigiu uma identificação dos elementos um pouco mais trabalhadas.

### Funcionalidades

- **Leitura de Excel:** Extração de dados usando a biblioteca Pandas.
- **Identificação Robusta:** A automação identifica os campos, mesmo tendo sua posição alterada, graças ao modo de identificação do elemento que foi bastante específico(XPATH).
- **Sistema de Logs:** Registra cada passo e erro em um arquivo separado ('processamento.log') e no terminal.
- **Organização de Arquivos:** Move o arquivo para uma pasta chamada 'processados' após seu uso.
- **Pronto para Buildar:** Código preparado para rodar como script '.py' ou executável compilado('.exe') utilizando pyinstaller ou qualquer outra biblioteca que utilize do mesmo propósito.

---

## Tecnologias Utilizadas

- **Python 3.13.3**
- **Selenium WebDriver:** Para interação com o navegador.
- **Pandas:** Para manipulação de dados.
- **Webdriver Manager:** Gerenciamento automático do driver do Chrome.
- **Logging:** Para monitoramento e debug.
- **Venv:** Ambiente virtual para isolar e organizar o projeto.

## Pré-requisitos e Instalação

Certifique-se de ter o Python(https://www.python.org/) e o Google Chrome(https://www.google.com/chrome/) instalados.

1. **Clone o repositório:** 'git clone https://github.com/lobowww/rpa_challenge.git'.
2. **Crie e ative um ambiente virtual:** 'pyhton -m venv venv' -> '.\venv\Scripts\Activate.ps1'.
2. **Instale as bibliotecas:** 'pip install -r requirements.txt'

## Como Executar

Certifique-se que o arquivo Excel está no padrão do arquivo do RPA Challenge, e se está na pasta raiz do projeto.

Execute o script principal: 'python Script.py'

## Estrutura do projeto

**processados/** -> Pasta onde arquivos finalizados são armazenados.
**Script.py** -> Código principal.
**paths.py** -> Mapeamento dos Xpaths(Caminhos dos campos 'inputs')
**challenge.xlsx** -> Arquivo de entrada(exemplo), pode ser adquirido no site do RPA Challenge.
**requirements.txt** -> Lista de bibliotecas usadas.
**processamento.log** -> Arquivo onde ficam armazenados os logs.
**README.md** -> Documentação do projeto.

---

**Desenvolvido por Felipe Lobo.**