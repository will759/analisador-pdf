# Analisador de Documentos com IA

Ferramenta em Python que recebe um arquivo PDF e uma pergunta em linguagem natural, envia para a API da OpenAI e retorna um JSON estruturado com insights prontos para uso por analistas de BI.

---

## Como executar

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd <nome-da-pasta>
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure sua chave da OpenAI


Renomeie o arquivo .env.example para .env ou crie um novo arquivo .env na pasta do projeto.


Abra o `.env` e substitua pelo valor real:

```
OPENAI_API_KEY=sua-chave-aqui
```

> Sua chave pode ser gerada em: https://platform.openai.com/api-keys

### 4. Rode o script

```bash
python analise.py
```

O programa vai pedir o caminho do PDF e a pergunta:

```
=== ANALISADOR DE DOCUMENTOS ===

Digite o caminho do PDF: relatorio.pdf
Digite sua pergunta: Quais foram os principais resultados?
```

---

## Formato de saída

A resposta é sempre um JSON válido com esta estrutura:

```json
{
  "type": "text",
  "text": "## Análise\n\nOs principais resultados foram...",
  "source": "relatorio.pdf",
  "suggestions": [
    "Qual foi o crescimento em relação ao período anterior?",
    "Quais áreas tiveram maior impacto?",
    "Como esses resultados se comparam à meta?"
  ]
}
```

| Campo         | Descrição                                               |
|---------------|---------------------------------------------------------|
| `type`        | Sempre `"text"`                                         |
| `text`        | Resposta em Markdown com títulos, listas e destaques    |
| `source`      | Nome do arquivo PDF analisado                           |
| `suggestions` | 3 perguntas de acompanhamento relevantes                |

Ao final, o script também exibe o consumo de tokens e o custo estimado da chamada:

```
--- Uso da API ---
Tokens: 1,226 (entrada: 1,102 | saída: 124)
Custo estimado: US$ 0.000240
```

---

## Modelo escolhido: `gpt-4o-mini`

Escolhi o `gpt-4o-mini` porque:

- **Custo baixo**: US$ 0,00015/1K tokens de entrada e US$ 0,00060/1K de saída — ideal pra processar documentos longos sem custo alto
- **Qualidade suficiente**: para análise de texto extraído de PDF, o mini performa muito bem sem precisar do modelo completo
- **Suporte a `response_format: json_object`**: garante que a API sempre retorne JSON válido

## Estrutura do projeto

```
├── analise.py        # Script principal
├── requirements.txt   # Dependências
├── .env.example       # Modelo de configuração da chave
└── README.md          # Este arquivo
```
