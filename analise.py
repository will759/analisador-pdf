import os
import json
import pdfplumber
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# gpt-4o-mini: mais barato que o gpt-4o e suficiente pra análise de texto
MODEL = "gpt-4o-mini"

# Preços por 1.000 tokens (gpt-4o-mini, Mai/2025)
PRICE_INPUT  = 0.000150
PRICE_OUTPUT = 0.000600

# Limite de caracteres enviados pra API (~15k chars ≈ ~4k tokens)
CHAR_LIMIT = 15000

    # Extrai o texto do Pdf
def extract_pdf_text(pdf_path):
    
    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"
    return full_text


def analyze_document(document_text, question, source_name):
    # Manda o texto + pergunta pra OpenAI e devolve o JSON com a análise

    # Garante que o source_name não vai quebrar o JSON
    source_name_safe = source_name.replace('"', "'")

    prompt = f"""
Você é um analista de BI experiente.

DOCUMENTO ({source_name_safe}):
{document_text}

PERGUNTA:
{question}

Responda SOMENTE com um JSON válido neste formato:
{{
  "type": "text",
  "text": "<resposta detalhada em Markdown, com títulos e listas>",
  "source": "{source_name_safe}",
  "suggestions": [
    "<pergunta de acompanhamento 1>",
    "<pergunta de acompanhamento 2>",
    "<pergunta de acompanhamento 3>"
  ]
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "Você responde apenas em JSON válido, sem texto fora do objeto."},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content, response.usage


def show_cost(usage):
    # Mostra um resumo de tokens e custo estimado da chamada
    custo = (usage.prompt_tokens / 1000 * PRICE_INPUT) + \
            (usage.completion_tokens / 1000 * PRICE_OUTPUT)

    print(f"\n--- Uso da API ---")
    print(f"Tokens: {usage.total_tokens:,} (entrada: {usage.prompt_tokens:,} | saída: {usage.completion_tokens:,})")
    print(f"Custo estimado: US$ {custo:.6f}")


def main():
    print("=== ANALISADOR DE DOCUMENTOS ===\n")

    pdf_path = input("Digite o caminho do PDF: ").strip()
    question = input("Digite sua pergunta: ").strip()

    try:
        print("\nLendo PDF...")

        if not os.path.exists(pdf_path):
            print(f"Arquivo não encontrado: '{pdf_path}'")
            print("Verifique se o caminho está correto e tente novamente.")
            return

        document_text = extract_pdf_text(pdf_path)

        if not document_text.strip():
            print("Não consegui extrair texto desse PDF.")
            print("Ele pode ser um documento escaneado (só imagem, sem texto selecionável).")
            return

        # Avisa se o documento for muito grande e precisar ser cortado
        if len(document_text) > CHAR_LIMIT:
            print(f"Aviso: documento grande — usando os primeiros {CHAR_LIMIT:,} caracteres.")
            document_text = document_text[:CHAR_LIMIT]

        source_name = os.path.basename(pdf_path)

        print("Enviando para IA...")
        result, usage = analyze_document(document_text, question, source_name)

        parsed = json.loads(result)

        print("\n=== RESPOSTA ===\n")
        print(json.dumps(parsed, indent=2, ensure_ascii=False))

        show_cost(usage)
        print("\nResposta gerada com sucesso!")

    except json.JSONDecodeError:
        print("A IA devolveu uma resposta que não é um JSON válido. Tente novamente.")
    except Exception as e:
        print(f"Erro inesperado: {e}")


if __name__ == "__main__":
    main()