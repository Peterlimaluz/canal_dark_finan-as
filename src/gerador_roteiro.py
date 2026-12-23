"""
Gerador de roteiro e dados visuais v3.2 — Subsolo Financeiro (Quarentena Anti-Repetição) (Fatos Reais Brasil · Dez/2026).

Destaques desta atualização:
- Injeta dados oficiais reais do Brasil (Banco Central, Receita Federal, Serasa, IBGE/Focus)
  nos roteiros e no catálogo de fallback para acabar com vídeos repetitivos de "financiar imóvel/carro".
- Bloqueia temas batidos/duplicados (ex.: 3x imóvel de R$ 300 mil) e qualquer sobra de estoicismo.
- Entrega JSON estruturado com `dados_visuais` compatível com `src/gerador_infografico.py` (v3).
"""

from __future__ import annotations

import json
import os
import random
import re
from typing import Any

import requests

MODELOS_GEMINI = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash-lite",
]

MODELOS_GROQ = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]

# Fatos reais verificados (fontes oficiais: Banco Central, Receita Federal/gov.br, Serasa, IBGE/Focus — Dez/2026)
FATOS_REAIS_BRASIL_2026: list[str] = [
    "Taxa Selic em 13,75% ao ano (mantida pelo Copom em 09/12/2026, após cair de 15,00% no início de 2026).",
    "IPCA acumulado de jan a nov/2026 em 4,47% (novembro +0,36%), dólar Focus em R$ 5,68 e PIB do 3T26 em -0,4%.",
    "83,9 milhões de brasileiros inadimplentes segundo a Serasa (50,5% mulheres; alta de 7 p.p. entre maiores de 60 anos em 10 anos).",
    "9,47 milhões de empresas (CNPJs) negativadas no Brasil em out/2026, somando R$ 254,2 bilhões (média de R$ 26,8 mil por empresa).",
    "Juros reais do rotativo do cartão no Banco Central (25/11 a 01/12/2026): BB 319,70% a.a., Nubank 349,01% a.a., Bradesco 375,63% a.a., Itaú 382,74% a.a. e até 443,67% a.a.",
    "Nova Tabela do IR 2026 (Receita Federal): isenção total até R$ 5.000/mês (economia de até R$ 312,89/mês), desconto parcial até R$ 7.350/mês e IRPF Mínimo de até 10% acima de R$ 600 mil/ano.",
]

TERMOS_BANIDOS_DUPLICADOS = [
    "marco aurélio",
    "marco aurelio",
    "epicteto",
    "sêneca",
    "seneca",
    "estoic",
    "regra dos 5 segundos",
]

# Catálogo pronto de fallback com dados reais do Brasil (para nunca cair em tema vazio ou repetido)
CATALOGO_FALLBACK_BRASIL_SHORTS: list[dict[str, Any]] = [
    {
        "titulo": "Itaú 382%, Nubank 349%: o rotativo real no BC",
        "texto_thumb": "382% AO ANO",
        "descricao": (
            "Dados oficiais do Banco Central (25/11 a 01/12/2026) sobre as taxas anuais do rotativo do cartão "
            "de crédito nos principais bancos do Brasil. Comente qual banco cobra mais caro no seu app."
        ),
        "roteiro": (
            "O Banco Central divulgou quanto os maiores bancos cobram no rotativo do cartão agora no fim de 2026. "
            "Banco do Brasil em trezentos e dezenove por cento ao ano. Nubank em trezentos e quarenta e nove. "
            "Bradesco em trezentos e setenta e cinco. Itaú em trezentos e oitenta e dois por cento ao ano. "
            "Quando você paga só o mínimo, o juro vira uma bola de neve. "
            "Você já conferiu a taxa do seu cartão?"
        ),
        "dados_visuais": {
            "valor_inicial": 1000,
            "valor_final": 4827,
            "rotulo_topo": "BANCO CENTRAL · DEZ/2026",
            "rotulo_base": "R$ 1.000 a 382,74% a.a. (sem teto)",
            "eh_perda": True,
            "fatura_cabecalho": "ROTATIVO DO CARTÃO · BCB",
            "fatura_manchete": "Itaú 382,74% · Bradesco 375,63% · Nubank 349,01%",
            "fatura_destaque": "ATÉ 443% A.A.",
            "grafico": {
                "titulo": "ROTATIVO NO BRASIL (A.A.)",
                "labels": ["BB", "Nubank", "Bradesco", "Itaú"],
                "serie_ruim_nome": "Taxa Rotativo (% a.a.)",
                "serie_ruim": [319.7, 349.0, 375.6, 382.7],
                "serie_boa_nome": "Selic (% a.a.)",
                "serie_boa": [13.75, 13.75, 13.75, 13.75],
            },
            "split_card": {
                "ruim_titulo": "ROTATIVO ITAÚ",
                "ruim_valor": "382,74% a.a.",
                "bom_titulo": "TAXA SELIC",
                "bom_valor": "13,75% a.a.",
            },
        },
    },
    {
        "titulo": "83,9 milhões no vermelho: o choque da Serasa",
        "texto_thumb": "83,9 MILHÕES",
        "descricao": (
            "Levantamento da Serasa em 2026 mostra recorde de inadimplência no Brasil e mudança de perfil "
            "entre mulheres e maiores de 60 anos. Conteúdo educativo baseado em dados públicos."
        ),
        "roteiro": (
            "Oitenta e três vírgula nove milhões de brasileiros estão negativados. "
            "Mas o dado que quase ninguém comenta da Serasa em 2026 é quem mais entrou nessa conta: "
            "as mulheres passaram a ser maioria, com cinquenta vírgula cinco por cento, e a fatia de pessoas "
            "acima de sessenta anos saltou sete pontos percentuais em dez anos. "
            "Com Selic em treze vírgula setenta e cinco por cento, crédito virou complemento de salário. "
            "Qual conta mais pesa hoje?"
        ),
        "dados_visuais": {
            "valor_inicial": 60,
            "valor_final": 83.9,
            "rotulo_topo": "SERASA BRASIL · 2026",
            "rotulo_base": "Milhões de brasileiros negativados",
            "eh_perda": True,
            "fatura_cabecalho": "MAPA DA INADIMPLÊNCIA",
            "fatura_manchete": "42% dos endividados já estavam nessa há 10 anos",
            "fatura_destaque": "83,9 MILHÕES",
            "grafico": {
                "titulo": "EMPRESAS NEGATIVADAS (BI R$)",
                "labels": ["Out/25", "Fev/26", "Jun/26", "Out/26"],
                "serie_ruim_nome": "Dívidas CNPJs (R$ bi)",
                "serie_ruim": [204.8, 221.0, 238.5, 254.2],
                "serie_boa_nome": "Referência Base",
                "serie_boa": [204.8, 204.8, 204.8, 204.8],
            },
            "split_card": {
                "ruim_titulo": "PESSOAS NEGAT.",
                "ruim_valor": "83,9 milhões",
                "bom_titulo": "MÉDIA POR CNPJ",
                "bom_valor": "R$ 26,8 mil",
            },
        },
    },
    {
        "titulo": "IR zero até R$ 5 mil: quem sobra com mais",
        "texto_thumb": "ISENÇÃO R$ 5 MIL",
        "descricao": (
            "Como funciona a nova tabela do Imposto de Renda de 2026 segundo a Receita Federal: "
            "isenção total até R$ 5.000 e desconto parcial até R$ 7.350 por mês."
        ),
        "roteiro": (
            "Com a nova tabela do Imposto de Renda em 2026, quem ganha até cinco mil reais por mês "
            "ficou totalmente isento — uma economia de até trezentos e doze reais e oitenta e nove centavos por mês. "
            "Entre cinco mil e sete mil trezentos e cinquenta, existe desconto parcial. "
            "Em um ano, isso passa de dois mil e seiscentos reais livres. "
            "Você usaria esse dinheiro para sair das dívidas ou investir?"
        ),
        "dados_visuais": {
            "valor_inicial": 0,
            "valor_final": 2694,
            "rotulo_topo": "RECEITA FEDERAL · IR 2026",
            "rotulo_base": "Economia anual até R$ 5 mil/mês",
            "eh_perda": False,
            "fatura_cabecalho": "NOVA TABELA DO IR 2026",
            "fatura_manchete": "Isenção total até R$ 5.000 e desconto até R$ 7.350",
            "fatura_destaque": "R$ 312,89/MÊS",
            "grafico": {
                "titulo": "ECONOMIA ACUMULADA (R$)",
                "labels": ["Mês 3", "Mês 6", "Mês 9", "Mês 12"],
                "serie_ruim_nome": "Imposto Antigo",
                "serie_ruim": [938, 1877, 2816, 3754],
                "serie_boa_nome": "Novo IR (Isento)",
                "serie_boa": [0, 0, 0, 0],
            },
            "split_card": {
                "ruim_titulo": "ANTES (LIMITE)",
                "ruim_valor": "R$ 2.428",
                "bom_titulo": "AGORA (2026)",
                "bom_valor": "R$ 5.000",
            },
        },
    },
]

CATALOGO_FALLBACK_BRASIL_LONGO: list[dict[str, Any]] = [
    {
        "titulo": "A armadilha real dos juros de 13,75% no Brasil",
        "texto_thumb": "SELIC 13,75%",
        "descricao": (
            "Mini-documentário sobre o impacto real da Selic em 13,75% a.a. (Copom dez/2026), "
            "a dívida recorde de 83,9 milhões de brasileiros e 9,47 milhões de CNPJs, e as taxas "
            "oficiais do rotativo divulgadas pelo Banco Central."
        ),
        "roteiro": (
            "Em dezembro de 2026, o Banco Central manteve a taxa Selic em treze vírgula setenta e cinco por cento ao ano. "
            "Para muita gente, isso parece apenas um número frio de jornal. Mas na prática ele explica por que "
            "oitenta e três vírgula nove milhões de brasileiros e nove vírgula quarenta e sete milhões de empresas "
            "terminaram o ano negativados. "
            "Quando o juro básico fica perto de quatorze por cento ao ano, o crédito comercial explode. "
            "Os dados oficiais do Banco Central publicados no fim de novembro de 2026 mostram o rotativo do cartão "
            "em trezentos e dezenove vírgula sete por cento ao ano no Banco do Brasil, trezentos e quarenta e nove "
            "no Nubank, trezentos e setenta e cinco no Bradesco e trezentos e oitenta e dois vírgula setenta e quatro "
            "no Itaú — chegando a mais de quatrocentos e quarenta e três por cento em financeiras menores. "
            "Enquanto isso, a inflação oficial acumulada entre janeiro e novembro de 2026 marcou quatro vírgula "
            "quarenta e sete por cento, o dólar projetado no Focus ficou em cinco reais e sessenta e oito centavos "
            "e o PIB do terceiro trimestre recuou zero vírgula quatro por cento. "
            "É esse choque entre renda apertada e juro altíssimo que faz quarenta e dois por cento dos inadimplentes "
            "atuais já terem passado pela mesma situação dez anos atrás, segundo a Serasa. "
            "No lado das empresas, a dívida média por CNPJ chegou a vinte e seis mil e oitocentos reais, somando "
            "duzentos e cinquenta e quatro vírgula dois bilhões de reais em aberto. "
            "E onde está o alívio real em 2026? A nova tabela do Imposto de Renda isentou quem ganha até cinco mil "
            "reais por mês, liberando até trezentos e doze reais e oitenta e nove centavos por mês no orçamento — "
            "um dinheiro que, usado para quitar dívida cara primeiro ou montar reserva acima da inflação, muda "
            "completamente o jogo em doze meses. "
            "Antes de assumir qualquer parcelamento longo em 2027, olhe sempre o Custo Efetivo Total e compare "
            "com a Selic em treze vírgula setenta e cinco por cento."
        ),
        "dados_visuais": {
            "valor_inicial": 13.75,
            "valor_final": 382.74,
            "rotulo_topo": "SELIC VS ROTATIVO · DEZ/2026",
            "rotulo_base": "Diferença real no Banco Central",
            "eh_perda": True,
            "fatura_cabecalho": "CENÁRIO BRASIL · DEZ/2026",
            "fatura_manchete": "83,9 mi negativados e 9,47 mi de CNPJs no vermelho",
            "fatura_destaque": "R$ 254,2 BI",
            "grafico": {
                "titulo": "DÍVIDAS DE EMPRESAS (R$ BI)",
                "labels": ["Out/25", "Fev/26", "Jun/26", "Out/26"],
                "serie_ruim_nome": "Total Negativado (R$ bi)",
                "serie_ruim": [204.8, 221.0, 238.5, 254.2],
                "serie_boa_nome": "Estabilidade (Base)",
                "serie_boa": [204.8, 204.8, 204.8, 204.8],
            },
            "split_card": {
                "ruim_titulo": "ROTATIVO MÉDIO",
                "ruim_valor": "15,18% a.m.",
                "bom_titulo": "IPCA JAN–NOV/26",
                "bom_valor": "4,47%",
            },
        },
    }
]


def _as_dict(valor: Any) -> dict[str, Any]:
    return valor if isinstance(valor, dict) else {}


def _extrair_json(texto: str) -> dict[str, Any]:
    limpo = texto.strip()
    bloco = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", limpo, re.DOTALL)
    if bloco:
        limpo = bloco.group(1)
    inicio = limpo.find("{")
    fim = limpo.rfind("}")
    if inicio != -1 and fim != -1 and fim > inicio:
        limpo = limpo[inicio : fim + 1]
    dados = json.loads(limpo)
    return dados if isinstance(dados, dict) else {}



TEMAS_QUARENTENA: dict[str, dict[str, Any]] = {
    "rotativo_cartao": {
        "palavras": ("rotativo", "cartão", "cartao", "itau", "itaú", "nubank", "bradesco", "382", "349", "375", "443", "mínimo", "minimo"),
        "fato": "Juros reais do rotativo do cartão no Banco Central (25/11 a 01/12/2026): BB 319,70% a.a., Nubank 349,01% a.a., Bradesco 375,63% a.a., Itaú 382,74% a.a. e até 443,67% a.a.",
    },
    "selic_rendimentos": {
        "palavras": ("selic", "13,75", "copom", "poupança", "poupanca", "tesouro", "cdb", "rendimento", "caderneta"),
        "fato": "Taxa Selic em 13,75% ao ano (mantida pelo Copom em 09/12/2026, após cair de 15,00% no início de 2026), enquanto a poupança rende muito menos e perde força frente ao CDI/Tesouro Selic.",
    },
    "serasa_inadimplencia_pf": {
        "palavras": ("serasa", "inadimpl", "negativad", "83,9", "nome sujo", "dívida", "divida", "idoso", "60+"),
        "fato": "83,9 milhões de brasileiros inadimplentes segundo a Serasa (50,5% mulheres; 42% já estavam negativados há 10 anos; fatia de maiores de 60 anos subiu +7 p.p. na década).",
    },
    "empresas_cnpj_quebrando": {
        "palavras": ("cnpj", "empresa", "empresas", "9,47", "254", "mei", "negócio", "negocio"),
        "fato": "9,47 milhões de empresas (CNPJs) negativadas no Brasil em out/2026 (+9,5% em 1 ano), somando R$ 254,2 bilhões em dívidas (média de R$ 26,8 mil por CNPJ).",
    },
    "nova_tabela_ir_2026": {
        "palavras": ("imposto", "receita", "isenção", "isencao", "5.000", "5 mil", "7.350", "irpf", "salário", "salario"),
        "fato": "Nova Tabela do IR 2026 (Receita Federal): isenção total até R$ 5.000/mês (economia de até R$ 312,89/mês ou R$ 2.694,15/ano), desconto parcial até R$ 7.350/mês e IRPF Mínimo de até 10% acima de R$ 600 mil/ano.",
    },
    "inflacao_ipca_dolar": {
        "palavras": ("ipca", "inflação", "inflacao", "dólar", "dolar", "5,68", "4,47", "mercado", "compras", "pib"),
        "fato": "IPCA acumulado de jan a nov/2026 em 4,47% (novembro +0,36%), dólar Focus projetado em R$ 5,68 e PIB do 3T26 em -0,4%, comprimindo o poder de compra da classe média.",
    },
    "financiamento_imovel_carro": {
        "palavras": ("imóvel", "imovel", "carro", "financiar", "financiamento", "parcelado", "300 mil", "400 mil", "80 mil"),
        "fato": "Com Selic a 13,75% a.a., financiamentos longos de imóveis (30 anos) ou veículos (60 meses) fazem o comprador pagar perto do dobro do valor financiado em juros.",
    },
}


def _detectar_tema(titulo: str) -> str | None:
    t = (titulo or "").lower()
    for tema_id, info in TEMAS_QUARENTENA.items():
        if any(p in t for p in info["palavras"]):
            return tema_id
    return None


def _tokens_titulo(titulo: str) -> set[str]:
    limpo = re.sub(r"#\w+", "", (titulo or "").lower())
    stopwords = {"para", "como", "mais", "menos", "sobre", "quem", "voce", "você", "pelo", "pela", "isso", "este", "esta", "esse", "essa", "cada", "todo", "toda", "seus", "suas", "pode", "fazer", "brasil"}
    return {
        p for p in re.findall(r"[a-zà-ú0-9]+", limpo)
        if (len(p) >= 4 or (p.isdigit() and len(p) >= 2)) and p not in stopwords
    }


def _titulo_proibido(titulo: str, titulos_ja_usados: list[str]) -> bool:
    lower = (titulo or "").lower()
    if any(t in lower for t in TERMOS_BANIDOS_DUPLICADOS):
        return True

    # 1. Quarentena de tema: bloqueia repetir o MESMO assunto dos últimos 4 vídeos
    tema_novo = _detectar_tema(titulo)
    temas_recentes = {_detectar_tema(t) for t in titulos_ja_usados[-4:] if t}
    temas_recentes.discard(None)
    if tema_novo and tema_novo in temas_recentes:
        return True

    # 2. Similaridade lexical mais rigorosa (0.45) incluindo números como 382, 5000, 13
    palavras_novas = _tokens_titulo(titulo)
    for antigo in titulos_ja_usados[-25:]:
        palavras_antigas = _tokens_titulo(antigo)
        if palavras_novas and palavras_antigas:
            inter = len(palavras_novas & palavras_antigas) / max(min(len(palavras_novas), len(palavras_antigas)), 1)
            if inter >= 0.45:
                return True
    return False


def _escolher_tema_livre(titulos_ja_usados: list[str]) -> tuple[str, str]:
    temas_recentes = {_detectar_tema(t) for t in titulos_ja_usados[-5:] if t}
    temas_recentes.discard(None)
    livres = [tid for tid in TEMAS_QUARENTENA if tid not in temas_recentes]
    if not livres:
        livres = list(TEMAS_QUARENTENA.keys())
    escolhido = random.choice(livres)
    return escolhido, str(TEMAS_QUARENTENA[escolhido]["fato"])


def _montar_prompt_v3(cfg: dict[str, Any], formato: str, titulos_ja_usados: list[str]) -> str:
    rot_cfg = _as_dict(cfg.get("roteiro"))
    raw_pilares = rot_cfg.get("pilares")
    pilares = [str(p) for p in raw_pilares] if isinstance(raw_pilares, list) and raw_pilares else [
        "dados_reais_banco_central",
        "inadimplencia_e_credito_brasil",
        "nova_tabela_ir_2026",
        "economia_real_vs_bancos",
    ]
    tema_sorteado, fato_unico = _escolher_tema_livre(titulos_ja_usados)
    pilar = tema_sorteado
    fatos_str = f"- FATO OBRIGATÓRIO DESTE VÍDEO ({tema_sorteado}): {fato_unico}"

    if formato == "shorts":
        min_p = int(rot_cfg.get("palavras_short_min", 55))
        max_p = int(rot_cfg.get("palavras_short_max", 85))
        instrucao_duracao = (
            f"Roteiro CURTO de {min_p} a {max_p} palavras (22 a 34 segundos). "
            "Abra direto com um número real do Brasil em 2026 (zero saudação). "
            "Feche com pergunta curta para comentários."
        )
    else:
        min_p = int(rot_cfg.get("palavras_longo_min", 580))
        max_p = int(rot_cfg.get("palavras_longo_max", 820))
        instrucao_duracao = (
            f"Roteiro investigativo de {min_p} a {max_p} palavras estilo mini-documentário "
            "(inspirado em Elementar e How Money Works): gancho forte nos primeiros 10s, "
            "explicação dos números reais do Brasil em 2026, impacto no bolso e ação prática."
        )

    evitar = ""
    if titulos_ja_usados:
        lista = "\n".join(f"- {t}" for t in titulos_ja_usados[-35:])
        evitar = (
            "\nNÃO repita nem faça variações parecidas (especialmente 'financiar imóvel 300 mil' ou "
            "'carro 80 mil') com estes títulos já publicados:\n"
            f"{lista}\n"
        )

    return (
        "Você é roteirista chefe do canal brasileiro 'Subsolo Financeiro' "
        "(finanças pessoais investigativas focadas no Brasil).\n"
        f"Pilar obrigatório: {pilar}.\n"
        f"{instrucao_duracao}\n"
        f"\nUSE APENAS ESTES FATOS REAIS DO BRASIL (DEZ/2026) — NÃO INVENTE DADOS:\n{fatos_str}\n"
        f"{evitar}\n"
        "PROIBIDO: temas de estoicismo (Marco Aurélio, Epicteto, Sêneca) ou títulos genéricos de calculadora.\n"
        "Retorne APENAS um JSON válido com as chaves:\n"
        "{\n"
        '  "titulo": "Título curto (<= 52 caracteres) com número real e tensão",\n'
        '  "texto_thumb": "MAX 3 PALAVRAS EM CAIXA ALTA",\n'
        '  "descricao": "Descrição curta citando a fonte oficial (BCB, Serasa ou Receita Federal)",\n'
        '  "roteiro": "Texto falado natural em PT-BR",\n'
        '  "dados_visuais": {\n'
        '    "valor_inicial": 1000,\n'
        '    "valor_final": 4827,\n'
        '    "rotulo_topo": "FONTE · DEZ/2026",\n'
        '    "rotulo_base": "Resumo curto da comparação",\n'
        '    "eh_perda": true,\n'
        '    "fatura_cabecalho": "RELATÓRIO OFICIAL · BRASIL",\n'
        '    "fatura_manchete": "Frase curta de impacto com dados reais",\n'
        '    "fatura_destaque": "NÚMERO PRINCIPAL",\n'
        '    "grafico": {\n'
        '      "titulo": "TITULO CURTO DO GRAFICO",\n'
        '      "labels": ["A", "B", "C", "D"],\n'
        '      "serie_ruim_nome": "Série Principal",\n'
        '      "serie_ruim": [10, 20, 30, 40],\n'
        '      "serie_boa_nome": "Referência",\n'
        '      "serie_boa": [5, 5, 5, 5]\n'
        "    },\n"
        '    "split_card": {\n'
        '      "ruim_titulo": "LADO RUIM",\n'
        '      "ruim_valor": "VALOR 1",\n'
        '      "bom_titulo": "LADO BOM",\n'
        '      "bom_valor": "VALOR 2"\n'
        "    }\n"
        "  }\n"
        "}"
    )


def _chamar_gemini(prompt: str) -> dict[str, Any] | None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    for modelo in MODELOS_GEMINI:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.65, "responseMimeType": "application/json"},
        }
        try:
            resp = requests.post(url, json=payload, timeout=45)
            if resp.status_code != 200:
                continue
            texto = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            dados = _extrair_json(texto)
            if dados.get("titulo") and dados.get("roteiro"):
                print(f"    [OK] Pacote v3.1 Brasil gerado via Gemini ({modelo}).")
                return dados
        except Exception:
            continue
    return None


def _chamar_groq(prompt: str) -> dict[str, Any] | None:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return None
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for modelo in MODELOS_GROQ:
        payload = {
            "model": modelo,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.65,
            "response_format": {"type": "json_object"},
        }
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=45,
            )
            if resp.status_code != 200:
                continue
            dados = _extrair_json(resp.json()["choices"][0]["message"]["content"])
            if dados.get("titulo") and dados.get("roteiro"):
                print(f"    [OK] Pacote v3.1 Brasil gerado via Groq ({modelo}).")
                return dados
        except Exception:
            continue
    return None


def _escolher_fallback_brasil(formato: str, titulos_ja_usados: list[str]) -> dict[str, Any]:
    lista = CATALOGO_FALLBACK_BRASIL_SHORTS if formato == "shorts" else CATALOGO_FALLBACK_BRASIL_LONGO
    candidatos = [item for item in lista if not _titulo_proibido(str(item["titulo"]), titulos_ja_usados)]
    escolhido = dict(random.choice(candidatos if candidatos else lista))
    print(f"    [OK] Usando pauta real verificada (fallback Brasil): {escolhido['titulo']}")
    return escolhido


def gerar_pacote_infografico_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any] | None:
    """Retorna dicionário completo com título, roteiro, descrição, thumb e dados_visuais."""
    usados = titulos_ja_usados or []
    prompt = _montar_prompt_v3(cfg, formato=formato, titulos_ja_usados=usados)
    dados = _chamar_gemini(prompt) or _chamar_groq(prompt)

    if dados:
        titulo_cand = str(dados.get("titulo", "")).strip().strip('"').strip("'")[:60]
        if not titulo_cand or _titulo_proibido(titulo_cand, usados):
            print("    [AVISO] Título repetido ou fora do nicho bloqueado; usando pauta real Brasil.")
            dados = _escolher_fallback_brasil(formato, usados)
    else:
        dados = _escolher_fallback_brasil(formato, usados)

    titulo = str(dados.get("titulo", "")).strip().strip('"').strip("'")[:60]
    roteiro = str(dados.get("roteiro", "")).strip()
    if not titulo or not roteiro:
        return None
    dados["titulo"] = titulo
    dados["roteiro"] = roteiro
    dados["descricao"] = str(dados.get("descricao", "")).strip()
    dados["texto_thumb"] = str(dados.get("texto_thumb", "")).strip() or " ".join(titulo.split()[:3]).upper()
    if not isinstance(dados.get("dados_visuais"), dict):
        dados["dados_visuais"] = {}
    return dados


def gerar_roteiro_automatico(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> tuple[str | None, str | None, str | None, str | None]:
    """Compatibilidade direta com chamadas antigas do motor v2."""
    pacote = gerar_pacote_infografico_v3(cfg, formato=formato, titulos_ja_usados=titulos_ja_usados)
    if not pacote:
        return None, None, None, None
    return (
        pacote["titulo"],
        pacote["roteiro"],
        pacote["descricao"],
        pacote["texto_thumb"],
    )