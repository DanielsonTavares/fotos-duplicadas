# FotoDuplicadas 📸

FotoDuplicadas é uma ferramenta desenvolvida em Python para identificar imagens duplicadas ou visualmente semelhantes em um diretório local. Ao contrário de comparadores de arquivos simples, este app utiliza **Perceptual Hashing (pHash)**, o que permite detectar imagens que são a mesma foto, mesmo que tenham sido redimensionadas ou convertidas para formatos diferentes.

## ✨ Funcionalidades
 
- **Varredura Recursiva**: Analisa a pasta selecionada e todas as suas subpastas.
- **Detecção de Similaridade**: Identifica fotos idênticas ou muito semelhantes.
- **Controle de Sensibilidade**: Ajuste do percentual de similaridade diretamente na interface via slider.
- **Prévia de Imagens**: Visualização instantânea da foto selecionada para facilitar a decisão de remoção.
- **Interface Gráfica (GUI)**: Interface intuitiva feita com Tkinter.
- **Processamento Assíncrono**: Utiliza threading para que a interface não trave durante a análise de grandes volumes de imagens.
- **Gerenciamento de Arquivos**:
    - **Deletar**: Remove permanentemente as duplicatas selecionadas.
    - **Backup**: Move as imagens selecionadas para uma pasta de backup dedicada, evitando a perda acidental de dados.
- **Suporte a Formatos**: `.jpg`, `.jpeg`, `.png`, `.webp`.


## 🚀 Como Executar

### Pré-requisitos
- Python 3.10+ instalado.

### Instalação e Execução

1. **Clone o repositório** (ou acesse a pasta do projeto).
2. **Crie e ative o ambiente virtual**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # No Windows: venv\Scripts\activate
   ```
3. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Inicie a aplicação**:
   ```bash
   python main.py
   ```

## 🧪 Como Rodar os Testes

O projeto utiliza o framework `pytest` para garantir a estabilidade de cada módulo.

1. Certifique-se de que o ambiente virtual está ativo.
2. Execute todos os testes definindo o `PYTHONPATH` para evitar erros de importação:
   ```bash
   PYTHONPATH=. pytest tests/
   ```

## ⚙️ Configuração
 
As configurações do app podem ser ajustadas no arquivo `config.json` ou diretamente na interface:
- `similarity_threshold`: Define a sensibilidade padrão (quanto menor o valor, mais idênticas as fotos precisam ser). Pode ser sobrescrito via slider na GUI.
- `supported_extensions`: Lista de extensões de imagem que o scanner deve considerar.
- `default_move_folder`: Nome da pasta criada automaticamente ao usar a função de backup.


## 🛠️ Arquitetura

- `main.py`: Ponto de entrada do aplicativo.
- `ui.py`: Implementação da interface gráfica e lógica de interação.
- `scanner.py`: Responsável por localizar arquivos de imagem no sistema.
- `hashing.py`: Lógica de geração de hashes perceptuais.
- `comparator.py`: Lógica de comparação de Hamming distance e agrupamento.
