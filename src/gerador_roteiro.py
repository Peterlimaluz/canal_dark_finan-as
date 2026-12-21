"""
Gerador de roteiro e dados visuais v3 para o Subsolo Financeiro (Gemini + fallback Groq).

Espelhado nos formatos de alta retenção de Elementar, Investidor Sardinha e Me Poupe!:
- Títulos curtos (≤48 caracteres) com inimigo, aversão à perda ou contraste (zero tom de calculadora).
- Shorts enxutos de 55–85 palavras (~22–34 segundos) com loop verbal no final.
- Entrega JSON estruturado com `dados_visuais` para o Motor v3 Infográfico Noir.
"""

from __future__ import annotations

import json
import os
import random
import re
import time
from typing import Any

import requests

MODELOS_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

MODELOS_GROQ = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]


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


def _montar_prompt_v3(cfg: dict[str, Any], formato: str, titulos_ja_usados: list[str]) -> str:
    rot_cfg = cfg.get("roteiro", {})
    pilares = rot_cfg.get("pilares") or ["armadilha_bancos_cartoes", "duelo_rendimentos_brasil"]
    pilar = random.choice(pilares)

    if formato == "shorts":
        min_p = int(rot_cfg.get("palavras_short_min", 55))
        max_p = int(rot_cfg.get("palavras_short_max", 85))
        instrucao_duracao = (
            f"Roteiro CURTO e elétrico de {min_p} a {max_p} palavras (duração alvo: 22 a 34 segundos). "
            "Primeira frase precisa ser um choque financeiro imediato com número em R$ (zero saudação). "
            "Feche com uma pergunta curta e polarizadora para gerar comentários."
        )
    else:
        min_p = int(rot_cfg.get("palavras_longo_min", 520))
        max_p = int(rot_cfg.get("palavras_longo_max", 750))
        instrucao_duracao = (
            f"Roteiro investigativo de {min_p} a {max_p} palavras estilo mini-documentário "
            "(como Elementar e How Money Works): gancho de tensão, mecanismo oculto dos bancos/juros, "
            "contas reais em R$ e ação prática."
        )

    evitar = ""
    if titulos_ja_usados:
        lista = "\n".join(f"- {t}" for t in titulos_ja_usados[-35:])
        evitar = f"\nNÃO repita nem crie variações parecidas com estes títulos já publicados:\n{lista}\n"

    return (
        "Você é roteirista chefe do canal brasileiro 'Subsolo Financeiro' "
        "(estilo investigativo de finanças pessoais no Brasil, inspirado em Elementar, Investidor Sardinha e Me Poupe!).\n"
        f"Pilar obrigatório deste episódio: {pilar}.\n"
        f"{instrucao_duracao}\n"
        f"{evitar}\n"
        "REGRAS OBRIGATÓRIAS DE TÍTULO E ROTEIRO:\n"
        "- TÍTULO: máximo 48 caracteres (para não cortar no celular), sem hashtags, sem aspas, sem < ou >. "
        "PROIBIDO começar com 'Quanto custa', 'O custo real', 'Quanto R$' ou 'Como funciona'. "
        "Use tensão, inimigo ou choque real (ex: 'O Botão do Cartão Que Triplica Sua Dívida', "
        "'Por Que o Banco Ama Quem Paga o Mínimo', 'Você Paga 2 Carros e Só Leva 1').\n"
        "- TEXTO DA CAPA (texto_thumb): 2 a 4 palavras impactantes em MAIÚSCULAS.\n"
        "- DESCRIÇÃO: 2 frases curtas em PT-BR com gancho para comentários.\n"
        "- DADOS VISUAIS (dados_visuais): números reais e coerentes em Reais (R$) com o roteiro para gerar "
        "contador animado, card de fatura, gráfico comparativo (4 pontos) e split-card.\n"
        "Responda APENAS com JSON válido exatamente neste esquema:\n"
        "{\n"
        '  "titulo": "...",\n'
        '  "texto_thumb": "BANCO LUCRA",\n'
        '  "descricao": "...",\n'
        '  "roteiro": "...",\n'
        '  "dados_visuais": {\n'
        '    "valor_inicial": 5000,\n'
        '    "valor_final": 18420,\n'
        '    "eh_perda": true,\n'
        '    "rotulo_topo": "ROTATIVO EM 12 MESES",\n'
        '    "rotulo_base": "O que o banco cobra quando você paga só o mínimo",\n'
        '    "fatura_cabecalho": "BANCO CENTRAL · JUROS ROTATIVOS",\n'
        '    "fatura_manchete": "Sua dívida dobra antes do fim do ano sem você perceber",\n'
        '    "fatura_destaque": "430% AO ANO",\n'
        '    "grafico": {\n'
        '      "titulo": "ROTATIVO VS. TESOURO SELIC",\n'
        '      "labels": ["Mês 1", "Mês 4", "Mês 8", "Mês 12"],\n'
        '      "serie_ruim_nome": "Rotativo",\n'
        '      "serie_ruim": [5000, 8200, 13100, 18420],\n'
        '      "serie_boa_nome": "Selic",\n'
        '      "serie_boa": [5000, 5180, 5370, 5580]\n'
        '    },\n'
        '    "split_card": {\n'
        '      "ruim_titulo": "O BANCO LEVA",\n'
        '      "ruim_valor": "R$ 13.420",\n'
        '      "bom_titulo": "SUA COMPRA",\n'
        '      "bom_valor": "R$ 5.000"\n'
        '    }\n'
        '  }\n'
        "}"
    )


def _chamar_gemini(prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json"},
    }
    for modelo in MODELOS_GEMINI:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        for tentativa in range(1, 4):
            try:
                resp = requests.post(url, params={"key": api_key}, json=payload, timeout=50)
                if resp.status_code == 404:
                    break
                if resp.status_code in (429, 500, 503):
                    time.sleep(5 * tentativa)
                    continue
                if resp.status_code != 200:
                    break
                txt = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                dados = _extrair_json(txt)
                if dados.get("titulo") and dados.get("roteiro"):
                    print(f"    [OK] Pacote roteiro + infográficos gerado via Gemini ({modelo}).")
                    return dados
            except Exception:
                time.sleep(3 * tentativa)
    return None


def _chamar_groq(prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for modelo in MODELOS_GROQ:
        payload = {
            "model": modelo,
            "temperature": 0.8,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Responda apenas com JSON válido em Português do Brasil."},
                {"role": "user", "content": prompt},
            ],
        }
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=40,
            )
            if resp.status_code != 200:
                continue
            dados = _extrair_json(resp.json()["choices"][0]["message"]["content"])
            if dados.get("titulo") and dados.get("roteiro"):
                print(f"    [OK] Pacote roteiro + infográficos gerado via Groq ({modelo}).")
                return dados
        except Exception:
            continue
    return None


def gerar_pacote_infografico_v3(
    cfg: dict[str, Any],
    formato: str = "shorts",
    titulos_ja_usados: list[str] | None = None,
) -> dict[str, Any] | None:
    """Retorna dicionário completo com título, roteiro, descrição, thumb e dados_visuais."""
    prompt = _montar_prompt_v3(cfg, formato=formato, titulos_ja_usados=titulos_ja_usados or [])
    dados = _chamar_gemini(prompt) or _chamar_groq(prompt)
    if not dados:
        return None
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
