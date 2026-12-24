"""
Gerador de Roteiros e Dados Visuais v4 — Subsolo Financeiro ("Bolso Real Brasil").

Estratégia baseada no que realmente gera busca e retenção em finanças no YouTube Brasil:
- Sai manchete jornalística fria ("Retrato da Dívida"); entram simulações diretas com valores
  reais em R$, nomes de bancos/produtos (Nubank, Poupança, Tesouro Selic 13,75%, IR R$ 5.000)
  e passo a passo prático de salário e dívidas.
- Quarentena de tema (nunca repete assunto nos últimos 5 vídeos).
- Retorna `hashtags_tema` cirúrgicas (5 hashtags relevantes, sem spam) + `dados_visuais` completos
  para o `gerador_infografico.py` (v4 tela cheia) e `texto_capa` para thumbnail 1280x720.
"""

from __future__ import annotations

import json
import os
import random
import re
from typing import Any

import requests

MODELOS_GEMINI = (
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-2.0-flash",
)
MODELOS_GROQ = ("llama-3.3-70b-versatile", "llama-3.1-8b-instant")

TEMAS_BOLSO_REAL: dict[str, dict[str, Any]] = {
    "nubank_vs_poupanca_5k": {
        "palavras": ("5.000", "5 mil", "nubank", "caixinha", "poupanca", "poupança"),
        "hashtags": ["#shorts", "#dinheiro", "#nubank", "#poupanca", "#investimentos"],
        "fato": "Com Selic a 13,75% a.a. (Copom dez/2026), R$ 5.000 na Poupança rendem ~R$ 308/ano (6,17% + TR), enquanto em 100% do CDI (Nubank/Tesouro Selic) rendem ~R$ 560 líquidos/ano — quase o dobro com a mesma segurança.",
        "short_pronto": {
            "titulo": "R$ 5.000 no Nubank vs Poupança: A Diferença Choca 💰 #shorts",
            "texto_capa": "R$ 5 MIL NO NUBANK",
            "descricao": "Simulação real com a Selic a 13,75% ao ano: veja quanto R$ 5.000 rendem em 12 meses na Poupança contra 100% do CDI (Caixinha do Nubank / Tesouro Selic). Você ainda deixa dinheiro na poupança? Comenta!",
            "narracao": (
                "Se você deixar cinco mil reais na poupança hoje, em um ano seu dinheiro rende cerca de trezentos e oito reais. "
                "Agora coloque exatamente os mesmos cinco mil reais na caixinha do Nubank ou no Tesouro Selic, com a Selic a treze vírgula setenta e cinco por cento ao ano. "
                "Já descontando o Imposto de Renda, você recebe perto de quinhentos e sessenta reais — quase o dobro sem assumir risco extra. "
                "Seu dinheiro hoje está na poupança ou no CDI? Comenta abaixo."
            ),
            "dados_visuais": {
                "hook_topo": "R$ 5.000 EM 12 MESES",
                "numero_destaque": "R$ 560 vs R$ 308",
                "subtitulo_destaque": "Mesma segurança · Quase o DOBRO no CDI (Selic 13,75%)",
                "comparacao": [
                    {"label": "Poupança", "valor": 308, "texto": "R$ 308/ano", "cor": "#EF4444"},
                    {"label": "Nubank / Selic (líq.)", "valor": 560, "texto": "R$ 560/ano", "cor": "#10B981"},
                ],
                "passos": [
                    "1. Poupança perde força com Selic a 13,75%",
                    "2. 100% do CDI tem liquidez diária",
                    "3. Diferença passa de R$ 250 todo ano",
                ],
            },
        },
    },
    "salario_minimo_caixinha": {
        "palavras": ("salário mínimo", "salario minimo", "1.518", "1518", "todo mês", "todo mes"),
        "hashtags": ["#shorts", "#dinheiro", "#salariominimo", "#rendafixa", "#educacaofinanceira"],
        "fato": "Guardando R$ 300 por mês em renda fixa a 100% do CDI (Selic 13,75% a.a.), em 1 ano você acumula ~R$ 3.830 e em 3 anos passa de R$ 13.000 graças aos juros compostos.",
        "short_pronto": {
            "titulo": "Guardar R$ 300 Por Mês na Selic a 13,75%: Quanto Vira? 📈 #shorts",
            "texto_capa": "R$ 300 POR MÊS",
            "descricao": "Quanto acumula quem guarda R$ 300 todos os meses com a Selic em 13,75% ao ano em 1, 3 e 5 anos? Veja a conta real dos juros compostos!",
            "narracao": (
                "Muita gente acha que trezentos reais por mês não mudam nada, até fazer a conta com a Selic a treze vírgula setenta e cinco por cento. "
                "Em doze meses, você junta mais de três mil e oitocentos reais. Em três anos, o saldo passa de treze mil reais. "
                "E em cinco anos, os juros compostos empurram esse valor para perto de vinte e cinco mil reais, sem precisar investir em nada arriscado. "
                "Você consegue separar trezentos reais por mês? Comenta SIM ou NÃO."
            ),
            "dados_visuais": {
                "hook_topo": "R$ 300/MÊS A 13,75% A.A.",
                "numero_destaque": "R$ 24.900",
                "subtitulo_destaque": "Acumulado estimado em 5 anos no Tesouro Selic / CDI",
                "comparacao": [
                    {"label": "1 Ano", "valor": 3830, "texto": "R$ 3.830", "cor": "#F59E0B"},
                    {"label": "3 Anos", "valor": 13050, "texto": "R$ 13.050", "cor": "#38BDF8"},
                    {"label": "5 Anos", "valor": 24900, "texto": "R$ 24.900", "cor": "#10B981"},
                ],
                "passos": [
                    "1. Transfira no dia em que o salário cair",
                    "2. Use CDB 100% CDI ou Tesouro Selic",
                    "3. Juros trabalham todo mês para você",
                ],
            },
        },
    },
    "dividir_salario_3000": {
        "palavras": ("dividir", "salário de", "salario de", "3.000", "3 mil", "sobrar dinheiro"),
        "hashtags": ["#shorts", "#dinheiro", "#salario", "#financas", "#organizacaofinanceira"],
        "fato": "Regra prática 50-30-20 adaptada para um salário de R$ 3.000 no Brasil: R$ 1.800 (60%) custos essenciais, R$ 600 (20%) lazer/variáveis e R$ 600 (20%) reserva/investimentos.",
        "short_pronto": {
            "titulo": "Como Dividir um Salário de R$ 3.000 Para Sobrar Todo Mês 💸 #shorts",
            "texto_capa": "SALÁRIO DE R$ 3.000",
            "descricao": "Ganha perto de R$ 3.000 e o dinheiro some antes do dia 20? Veja a divisão prática 60/20/20 para pagar as contas e montar sua reserva.",
            "narracao": (
                "Se você ganha três mil reais e o dinheiro desaparece antes do dia vinte, o problema não é só o valor: é o salário sem destino. "
                "Teste a divisão sessenta, vinte, vinte. Assim que o dinheiro cair, separe seiscentos reais — vinte por cento — direto para a sua reserva. "
                "Use até mil e oitocentos reais para contas fixas da casa e deixe seiscentos reais livres para lazer sem culpa. "
                "Em um ano, só esse ajuste coloca mais de sete mil e quinhentos reais no seu bolso. Salva esse vídeo para montar o seu mês."
            ),
            "dados_visuais": {
                "hook_topo": "SALÁRIO DE R$ 3.000 NA PRÁTICA",
                "numero_destaque": "60% · 20% · 20%",
                "subtitulo_destaque": "O mapa simples para sobrar mais de R$ 7.500 em 1 ano",
                "comparacao": [
                    {"label": "Contas Fixas (60%)", "valor": 1800, "texto": "R$ 1.800", "cor": "#F59E0B"},
                    {"label": "Lazer Livre (20%)", "valor": 600, "texto": "R$ 600", "cor": "#38BDF8"},
                    {"label": "Reserva/CDI (20%)", "valor": 600, "texto": "R$ 600", "cor": "#10B981"},
                ],
                "passos": [
                    "1. Pague sua reserva no 1º dia do mês",
                    "2. Separe o lazer numa conta à parte",
                    "3. Em 12 meses: +R$ 7.500 guardados",
                ],
            },
        },
    },
    "ir_2026_isencao_5000": {
        "palavras": ("imposto", "receita", "isenção", "isencao", "5.000", "2.694", "irpf", "ir 2026"),
        "hashtags": ["#shorts", "#impostoderenda", "#salario", "#dinheiro", "#brasil"],
        "fato": "Nova Tabela do IR 2026 (Receita Federal): isenção total para quem ganha até R$ 5.000/mês (economia de até R$ 312,89/mês ou R$ 2.694,15/ano) e desconto parcial até R$ 7.350/mês.",
        "short_pronto": {
            "titulo": "Isenção do IR Até R$ 5.000: Quanto Sobra no Seu Bolso? 🇧🇷 #shorts",
            "texto_capa": "IR ZERO ATÉ 5 MIL",
            "descricao": "Nova tabela do Imposto de Renda 2026: veja quanto sobra no salário de quem ganha até R$ 5.000 e como transformar essa economia em reserva.",
            "narracao": (
                "Com a nova tabela do Imposto de Renda, quem ganha até cinco mil reais por mês passou a ter isenção total — uma economia que chega a trezentos e doze reais por mês, ou quase dois mil e setecentos reais no ano. "
                "E quem ganha até sete mil trezentos e cinquenta reais também recebeu desconto progressivo. "
                "O erro de noventa por cento das pessoas é deixar esse dinheiro sumir no dia a dia. Se você investir essa economia todo mês, em cinco anos ela passa de vinte e quatro mil reais. "
                "Você entrou na faixa de isenção? Comenta SIM ou NÃO."
            ),
            "dados_visuais": {
                "hook_topo": "NOVA TABELA DO IR 2026",
                "numero_destaque": "+R$ 2.694/ANO",
                "subtitulo_destaque": "Isenção total até R$ 5.000/mês · Desconto até R$ 7.350",
                "comparacao": [
                    {"label": "Economia/Mês", "valor": 313, "texto": "R$ 312,89", "cor": "#38BDF8"},
                    {"label": "Economia/Ano", "valor": 2694, "texto": "R$ 2.694", "cor": "#10B981"},
                ],
                "passos": [
                    "1. Até R$ 5.000/mês: IR zerado",
                    "2. R$ 5.000 a R$ 7.350: desconto parcial",
                    "3. Invista a diferença antes de gastar",
                ],
            },
        },
    },
    "juntar_10mil_12_meses": {
        "palavras": ("juntar", "10.000", "10 mil", "desafio", "12 meses"),
        "hashtags": ["#shorts", "#juntardinheiro", "#dinheiro", "#metas", "#financas"],
        "fato": "Para juntar R$ 10.000 em 12 meses rendendo 100% do CDI (Selic 13,75% a.a.), basta aportar cerca de R$ 790/mês — os juros completam os últimos R$ 520.",
        "short_pronto": {
            "titulo": "Como Juntar R$ 10.000 em 12 Meses Começando do Zero 💰 #shorts",
            "texto_capa": "R$ 10 MIL EM 1 ANO",
            "descricao": "O plano exato com a Selic a 13,75% para fechar os próximos 12 meses com R$ 10.000 na conta. Em casal fica menos de R$ 400 para cada!",
            "narracao": (
                "Quer fechar os próximos doze meses com dez mil reais na conta começando do zero? "
                "Sem investir, você precisaria guardar oitocentos e trinta e três reais por mês. "
                "Mas aplicando em renda fixa a cem por cento do CDI com a Selic a treze vírgula setenta e cinco por cento, você precisa de cerca de setecentos e noventa reais mensais — e os juros pagam mais de quinhentos reais por você. "
                "Se for em casal, dá menos de quatrocentos reais para cada um. Topa esse desafio este ano? Comenta EU TOPO."
            ),
            "dados_visuais": {
                "hook_topo": "DESAFIO R$ 10.000 EM 12 MESES",
                "numero_destaque": "R$ 790 / MÊS",
                "subtitulo_destaque": "Em casal: apenas R$ 395 por pessoa em 100% do CDI",
                "comparacao": [
                    {"label": "Seu Aporte (12x)", "valor": 9480, "texto": "R$ 9.480", "cor": "#38BDF8"},
                    {"label": "Juros Pagos", "valor": 520, "texto": "+R$ 520", "cor": "#10B981"},
                    {"label": "Total Final", "valor": 10000, "texto": "R$ 10.000", "cor": "#F59E0B"},
                ],
                "passos": [
                    "1. Individual: R$ 790/mês no CDI",
                    "2. Em casal: R$ 395 cada um",
                    "3. Juros completam +R$ 520 no fim do ano",
                ],
            },
        },
    },
    "rotativo_cartao_bancos": {
        "palavras": ("rotativo", "cartão", "cartao", "itau", "itaú", "nubank 349", "bradesco", "382", "mínimo", "minimo"),
        "hashtags": ["#shorts", "#cartaodecredito", "#dividas", "#dinheiro", "#bancos"],
        "fato": "Ranking oficial do Banco Central (nov/dez 2026) no rotativo do cartão: BB 319,70% a.a., Nubank 349,01% a.a., Bradesco 375,63% a.a. e Itaú 382,74% a.a.",
        "short_pronto": {
            "titulo": "Ranking do Banco Central: Os Cartões Mais Caros do Brasil 💳😱 #shorts",
            "texto_capa": "382% NO CARTÃO!",
            "descricao": "Dados oficiais do Banco Central: compare os juros anuais do rotativo no Banco do Brasil, Nubank, Bradesco e Itaú antes de pagar o mínimo da fatura.",
            "narracao": (
                "Olha o ranking oficial do Banco Central para quem paga o mínimo da fatura do cartão. "
                "No Banco do Brasil, o rotativo passa de trezentos e dezenove por cento ao ano. No Nubank, trezentos e quarenta e nove por cento. "
                "No Bradesco, trezentos e setenta e cinco por cento. E no Itaú, bate trezentos e oitenta e dois por cento ao ano. "
                "Na prática, pagar o mínimo dobra sua dívida em poucos meses. Se apertou, negocie o parcelamento antes do vencimento. Qual cartão você usa hoje?"
            ),
            "dados_visuais": {
                "hook_topo": "RANKING OFICIAL · BANCO CENTRAL",
                "numero_destaque": "382,7% A.A.",
                "subtitulo_destaque": "Juros anuais do rotativo nos maiores bancos do Brasil",
                "comparacao": [
                    {"label": "Banco do Brasil", "valor": 320, "texto": "319,7%", "cor": "#F59E0B"},
                    {"label": "Nubank", "valor": 349, "texto": "349,0%", "cor": "#A855F7"},
                    {"label": "Bradesco", "valor": 376, "texto": "375,6%", "cor": "#F97316"},
                    {"label": "Itaú", "valor": 383, "texto": "382,7%", "cor": "#EF4444"},
                ],
                "passos": [
                    "1. Nunca pague apenas o mínimo",
                    "2. Parcele a fatura antes do vencimento",
                    "3. Troque dívida cara por taxa menor",
                ],
            },
        },
    },
    "sair_dividas_serasa": {
        "palavras": ("serasa", "inadimpl", "nome sujo", "sair das dívidas", "sair das dividas", "83,9"),
        "hashtags": ["#shorts", "#dividas", "#serasa", "#dinheiro", "#financas"],
        "fato": "83,9 milhões de brasileiros estão no vermelho segundo a Serasa (2026). A estratégia bola de neve / juros maiores + negociação à vista no Feirão reduz dívidas em até 90%.",
        "short_pronto": {
            "titulo": "3 Passos Para Sair das Dívidas Mesmo Ganhando Pouco 📉 #shorts",
            "texto_capa": "SAIA DAS DÍVIDAS",
            "descricao": "Mais de 83 milhões de brasileiros estão negativados na Serasa. Veja os 3 passos práticos para negociar sem cair em novas parcelas impagáveis.",
            "narracao": (
                "Oitenta e três milhões de brasileiros estão com o nome no vermelho hoje, e quase metade repete o mesmo erro na hora de negociar. "
                "Primeiro: nunca parcele uma dívida velha se a parcela não couber com folga no mês — senão você quebra de novo em sessenta dias. "
                "Segundo: ataque primeiro a dívida com o maior juro, quase sempre cartão ou cheque especial. "
                "Terceiro: junte dinheiro em separado para quitar à vista com desconto real no feirão. Salva esse passo a passo para aplicar hoje."
            ),
            "dados_visuais": {
                "hook_topo": "83,9 MILHÕES NO VERMELHO",
                "numero_destaque": "3 PASSOS REAIS",
                "subtitulo_destaque": "Como quitar dívidas sem cair em nova bola de neve",
                "comparacao": [
                    {"label": "Endividados BR", "valor": 84, "texto": "83,9 Mi", "cor": "#EF4444"},
                    {"label": "Reincidentes", "valor": 42, "texto": "42% em 10 anos", "cor": "#F59E0B"},
                ],
                "passos": [
                    "1. Liste os juros do maior para o menor",
                    "2. Não aceite parcela que aperte o mês",
                    "3. Junte para quitar à vista com desconto",
                ],
            },
        },
    },
    "tesouro_selic_100k": {
        "palavras": ("100 mil", "100.000", "tesouro selic", "renda passiva", "reserva de emergência", "reserva de emergencia"),
        "hashtags": ["#shorts", "#tesouroselic", "#rendapassiva", "#investimentos", "#dinheiro"],
        "fato": "Com Selic a 13,75% a.a., R$ 100.000 no Tesouro Selic rendem cerca de R$ 930 a R$ 980 líquidos por mês (já descontando IR).",
        "short_pronto": {
            "titulo": "Quanto Rende R$ 100.000 no Tesouro Selic Hoje? (13,75%) 💰 #shorts",
            "texto_capa": "R$ 100 MIL NA SELIC",
            "descricao": "Simulação atualizada com a Selic em 13,75% ao ano: veja quanto R$ 100 mil pagam por mês livres de Imposto de Renda no Tesouro Selic.",
            "narracao": (
                "Com a taxa Selic em treze vírgula setenta e cinco por cento ao ano, quanto rende cem mil reais parados no Tesouro Selic hoje? "
                "No bruto, são cerca de mil e oitenta reais por mês. Já descontando o Imposto de Renda, sobram perto de novecentos e trinta reais líquidos todo mês — pingando sem você precisar trabalhar um minuto a mais. "
                "Na poupança, esse mesmo valor renderia só quinhentos e quinze reais. "
                "Você prefere renda fixa segura ou ações? Comenta abaixo."
            ),
            "dados_visuais": {
                "hook_topo": "R$ 100.000 COM SELIC A 13,75%",
                "numero_destaque": "R$ 930 / MÊS",
                "subtitulo_destaque": "Rendimento mensal líquido estimado vs Poupança",
                "comparacao": [
                    {"label": "Poupança/Mês", "valor": 515, "texto": "R$ 515/mês", "cor": "#EF4444"},
                    {"label": "Tesouro Selic (líq.)", "valor": 930, "texto": "R$ 930/mês", "cor": "#10B981"},
                ],
                "passos": [
                    "1. Liquidez diária com segurança do Tesouro",
                    "2. Quase R$ 415/mês a mais que a poupança",
                    "3. Em 1 ano: +R$ 11.200 líquidos",
                ],
            },
        },
    },
}


def _as_dict(val: Any) -> dict[str, Any]:
    return val if isinstance(val, dict) else {}


def _detectar_tema(titulo: str) -> str | None:
    t = (titulo or "").lower()
    for tema_id, info in TEMAS_BOLSO_REAL.items():
        if any(p in t for p in info["palavras"]):
            return tema_id
    return None


def _tokens_titulo(titulo: str) -> set[str]:
    limpo = re.sub(r"#\w+", "", (titulo or "").lower())
    stop = {"para", "como", "mais", "menos", "sobre", "quem", "voce", "você", "pelo", "pela", "isso", "brasil", "hoje"}
    return {
        p for p in re.findall(r"[a-zà-ú0-9]+", limpo)
        if (len(p) >= 4 or (p.isdigit() and len(p) >= 2)) and p not in stop
    }


def _titulo_proibido(titulo: str, titulos_ja_usados: list[str]) -> bool:
    tema_novo = _detectar_tema(titulo)
    temas_recentes = {_detectar_tema(t) for t in titulos_ja_usados[-5:] if t}
    temas_recentes.discard(None)
    if tema_novo and tema_novo in temas_recentes:
        return True

    novos = _tokens_titulo(titulo)
    for antigo in titulos_ja_usados[-25:]:
        antigos = _tokens_titulo(antigo)
        if novos and antigos:
            inter = len(novos & antigos) / max(min(len(novos), len(antigos)), 1)
            if inter >= 0.45:
                return True
    return False


def _escolher_tema_livre(titulos_ja_usados: list[str]) -> tuple[str, dict[str, Any]]:
    temas_recentes = {_detectar_tema(t) for t in titulos_ja_usados[-5:] if t}
    temas_recentes.discard(None)
    livres = [tid for tid in TEMAS_BOLSO_REAL if tid not in temas_recentes]
    if not livres:
        livres = list(TEMAS_BOLSO_REAL.keys())
    escolhido = random.choice(livres)
    return escolhido, TEMAS_BOLSO_REAL[escolhido]


def gerar_pacote_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any]:
    """
    Gera pacote completo (compatível com `main.py` do Subsolo Financeiro):
    - No modo 'shorts': prioriza os roteiros de alta busca ('Bolso Real Brasil') fora da quarentena
      para garantir títulos magnéticos, hashtags cirúrgicas e infográficos 100% fiéis à conta falada.
    - No modo 'longo': gera roteiro investigativo aprofundado via Gemini/Groq sobre 1 tema livre
      com dados visuais completos + texto de capa 1280x720.
    """
    usados = list(titulos_ja_usados or [])
    tema_id, tema_info = _escolher_tema_livre(usados)

    if formato == "shorts":
        pronto = json.loads(json.dumps(tema_info["short_pronto"], ensure_ascii=False))
        hashtags = " ".join(tema_info["hashtags"])
        pronto["descricao"] = f"{pronto['descricao']}\n\n{hashtags}"
        pronto["hashtags"] = list(tema_info["hashtags"])
        pronto["tema_id"] = tema_id
        return pronto

    # Para vídeos longos, usa LLM focado exclusivamente no tema livre sorteado (com fallback sólido)
    gerado = _gerar_longo_llm(tema_id, tema_info, usados)
    if gerado:
        return gerado

    base = json.loads(json.dumps(tema_info["short_pronto"], ensure_ascii=False))
    base["titulo"] = base["titulo"].replace("#shorts", "").strip()
    base["hashtags"] = [h for h in tema_info["hashtags"] if h.lower() != "#shorts"]
    base["tema_id"] = tema_id
    return base


def _gerar_longo_llm(tema_id: str, tema_info: dict[str, Any], usados: list[str]) -> dict[str, Any] | None:
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if not gemini_key and not groq_key:
        return None

    evitar = "\n".join(f"- {t}" for t in usados[-15:])
    prompt = f"""
Você é roteirista de finanças pessoais no YouTube Brasil (estilo prático e direto no bolso, como Primo Pobre / Me Poupe / Canal do Holder).
Crie um vídeo longo (650 a 900 palavras) focado EXCLUSIVAMENTE neste tema real do Brasil:
TEMA: {tema_id}
FATO BASE REAL: {tema_info['fato']}

NÃO repita estes títulos:
{evitar}

REGRAS OBRIGATÓRIAS:
- Título chamativo com valor em R$ ou número concreto (máximo 68 caracteres, sem linguagem acadêmica/jornalística).
- 'texto_capa': 2 a 4 palavras em MAIÚSCULAS com número forte (ex.: 'R$ 100 MIL NA SELIC', 'SALÁRIO DE R$ 3.000').
- 'narracao': texto corrido pronto para voz em português do Brasil, com simulações reais passo a passo.
- 'dados_visuais': preencha exatamente com 'hook_topo', 'numero_destaque', 'subtitulo_destaque', 'comparacao' (2 a 4 barras com label/valor/texto/cor) e 'passos' (3 itens curtos).
- Responda APENAS com JSON válido:
{{"titulo": "...", "texto_capa": "...", "descricao": "...", "narracao": "...", "dados_visuais": {{"hook_topo": "...", "numero_destaque": "...", "subtitulo_destaque": "...", "comparacao": [{{"label": "...", "valor": 100, "texto": "R$ 100", "cor": "#10B981"}}], "passos": ["1. ...", "2. ...", "3. ..."]}}}}
""".strip()

    raw = ""
    if gemini_key:
        for modelo in MODELOS_GEMINI:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                    params={"key": gemini_key},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.75, "responseMimeType": "application/json"},
                    },
                    timeout=45,
                )
                if r.status_code == 200:
                    raw = str(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                    break
            except Exception:
                continue
    if not raw and groq_key:
        for modelo in MODELOS_GROQ:
            try:
                r = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                    json={"model": modelo, "messages": [{"role": "user", "content": prompt}], "temperature": 0.75},
                    timeout=45,
                )
                if r.status_code == 200:
                    raw = str(r.json()["choices"][0]["message"]["content"])
                    break
            except Exception:
                continue

    if not raw:
        return None
    limpo = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        parsed = json.loads(limpo)
    except Exception:
        return None
    if not isinstance(parsed, dict) or not parsed.get("titulo") or not parsed.get("narracao"):
        return None
    if _titulo_proibido(str(parsed["titulo"]), usados):
        return None
    parsed["hashtags"] = [h for h in tema_info["hashtags"] if h.lower() != "#shorts"]
    parsed["tema_id"] = tema_id
    return parsed


def gerar_pacote_infografico_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any]:
    """
    Função principal importada pelo `main.py` do Subsolo Financeiro.
    Garante compatibilidade total das chaves: `titulo`, `roteiro`, `narracao`,
    `descricao`, `texto_thumb`, `texto_capa`, `dados_visuais` e `hashtags`.
    """
    pacote = gerar_pacote_v3(cfg=cfg, formato=formato, titulos_ja_usados=titulos_ja_usados)
    narracao = str(pacote.get("narracao") or pacote.get("roteiro") or "").strip()
    texto_thumb = str(pacote.get("texto_thumb") or pacote.get("texto_capa") or "SUBSOLO FINANCEIRO").strip()
    pacote["roteiro"] = narracao
    pacote["narracao"] = narracao
    pacote["texto_thumb"] = texto_thumb
    pacote["texto_capa"] = texto_thumb
    return pacote