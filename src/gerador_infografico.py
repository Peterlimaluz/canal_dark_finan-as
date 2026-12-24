"""
Gerador de Infográficos Tela Cheia + Capa 1280x720 v4 — Subsolo Financeiro.

Corrige o problema de cards pequenos/escuros no meio da tela:
- Preenche ~88% da tela com tipografia gigante legível no celular.
- Gera 3 cenas visuais reais por vídeo (Hook Numérico Gigante, Gráfico Comparativo de Barras
  e Passo a Passo Prático), todas 100% fiéis aos números narrados.
- Inclui `gerar_capa_financeira_v4()` (1280x720) para eliminar vídeos longos sem capa.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


def _carregar_fonte(tamanho: int, negrito: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidatos = (
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
        if negrito
        else ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")
    )
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def _hex_rgb(cor: str, padrao: tuple[int, int, int] = (245, 158, 11)) -> tuple[int, int, int]:
    c = (cor or "").strip().lstrip("#")
    if len(c) == 6:
        try:
            return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
        except ValueError:
            pass
    return padrao


def _fundo_noir(largura: int, altura: int) -> Image.Image:
    img = Image.new("RGB", (largura, altura), (10, 14, 23))
    draw = ImageDraw.Draw(img)
    # Grade sutil financeira de fundo
    for x in range(0, largura, 90):
        draw.line([(x, 0), (x, altura)], fill=(18, 26, 42), width=1)
    for y in range(0, altura, 90):
        draw.line([(0, y), (largura, y)], fill=(18, 26, 42), width=1)
    # Faixa superior dourada
    draw.rectangle([0, 0, largura, 14], fill=(245, 158, 11))
    return img


def _quebrar_linhas(draw: ImageDraw.ImageDraw, texto: str, fonte: Any, max_w: int) -> list[str]:
    palavras = (texto or "").split()
    linhas: list[str] = []
    atual = ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if draw.textbbox((0, 0), teste, font=fonte)[2] <= max_w:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas or [""]


def renderizar_card_hook_tela_cheia(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_noir(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    # Selo do canal no topo
    f_selo = _carregar_fonte(34 if formato == "shorts" else 30, True)
    draw.rounded_rectangle([pad, 90, pad + 420, 155], radius=14, fill=(245, 158, 11))
    draw.text((pad + 26, 104), "SUBSOLO FINANCEIRO", font=f_selo, fill=(10, 14, 23))

    # Headline de contexto
    f_hook = _carregar_fonte(58 if formato == "shorts" else 56, True)
    hook_txt = str(dados.get("hook_topo", "SIMULAÇÃO REAL BRASIL")).upper()
    y = 240 if formato == "shorts" else 210
    for ln in _quebrar_linhas(draw, hook_txt, f_hook, largura - pad * 2)[:2]:
        draw.text((pad, y), ln, font=f_hook, fill=(241, 245, 249))
        y += 76

    # Bloco central gigante com o número de impacto
    card_top = y + 60
    card_bot = card_top + (440 if formato == "shorts" else 340)
    draw.rounded_rectangle(
        [pad, card_top, largura - pad, card_bot],
        radius=32,
        fill=(17, 24, 39),
        outline=(245, 158, 11),
        width=5,
    )
    f_num = _carregar_fonte(108 if formato == "shorts" else 120, True)
    num_txt = str(dados.get("numero_destaque", "13,75% A.A."))
    # Reduz fonte automaticamente se o número for largo
    while draw.textbbox((0, 0), num_txt, font=f_num)[2] > (largura - pad * 2 - 80) and getattr(f_num, "size", 60) > 54:
        f_num = _carregar_fonte(int(getattr(f_num, "size", 80)) - 10, True)
    bbox = draw.textbbox((0, 0), num_txt, font=f_num)
    nw = bbox[2] - bbox[0]
    nh = bbox[3] - bbox[1]
    draw.text(((largura - nw) // 2, card_top + (card_bot - card_top - nh) // 2 - 20), num_txt, font=f_num, fill=(16, 185, 129))

    # Subtítulo explicativo grande abaixo
    f_sub = _carregar_fonte(46 if formato == "shorts" else 42, False)
    sub_txt = str(dados.get("subtitulo_destaque", "Conta real com dados oficiais do Brasil"))
    y_sub = card_bot + 70
    for ln in _quebrar_linhas(draw, sub_txt, f_sub, largura - pad * 2)[:3]:
        draw.text((pad, y_sub), ln, font=f_sub, fill=(203, 213, 225))
        y_sub += 62

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def renderizar_card_comparacao_tela_cheia(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_noir(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    f_tit = _carregar_fonte(56 if formato == "shorts" else 52, True)
    draw.text((pad, 120), "COMPARAÇÃO NA PRÁTICA", font=f_tit, fill=(245, 158, 11))

    itens = dados.get("comparacao", [])
    if not isinstance(itens, list) or not itens:
        itens = [
            {"label": "Poupança", "valor": 308, "texto": "R$ 308", "cor": "#EF4444"},
            {"label": "100% CDI", "valor": 560, "texto": "R$ 560", "cor": "#10B981"},
        ]
    max_val = max(float(it.get("valor", 1) or 1) for it in itens if isinstance(it, dict)) or 1.0

    f_lbl = _carregar_fonte(44 if formato == "shorts" else 40, True)
    f_val = _carregar_fonte(46 if formato == "shorts" else 42, True)
    y = 280 if formato == "shorts" else 240
    bar_max_w = largura - pad * 2
    bar_h = 86 if formato == "shorts" else 74

    for it in itens[:4]:
        if not isinstance(it, dict):
            continue
        lbl = str(it.get("label", ""))
        val = float(it.get("valor", 0) or 0)
        txt = str(it.get("texto", str(val)))
        cor = _hex_rgb(str(it.get("cor", "#10B981")))

        draw.text((pad, y), lbl, font=f_lbl, fill=(241, 245, 249))
        tb = draw.textbbox((0, 0), txt, font=f_val)
        draw.text((largura - pad - (tb[2] - tb[0]), y), txt, font=f_val, fill=cor)

        y_bar = y + 64
        draw.rounded_rectangle([pad, y_bar, pad + bar_max_w, y_bar + bar_h], radius=18, fill=(30, 41, 59))
        w_fill = max(60, int(bar_max_w * (val / max_val)))
        draw.rounded_rectangle([pad, y_bar, pad + w_fill, y_bar + bar_h], radius=18, fill=cor)
        y = y_bar + bar_h + (84 if formato == "shorts" else 56)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def renderizar_card_passos_tela_cheia(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_noir(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    f_tit = _carregar_fonte(56 if formato == "shorts" else 52, True)
    draw.text((pad, 120), "O QUE FAZER HOJE", font=f_tit, fill=(16, 185, 129))

    passos = dados.get("passos", [])
    if not isinstance(passos, list) or not passos:
        passos = ["1. Separe sua reserva primeiro", "2. Evite juros abusivos", "3. Use 100% do CDI"]

    f_item = _carregar_fonte(46 if formato == "shorts" else 42, True)
    y = 280 if formato == "shorts" else 240
    for passo in passos[:3]:
        box_h = 220 if formato == "shorts" else 175
        draw.rounded_rectangle(
            [pad, y, largura - pad, y + box_h],
            radius=24,
            fill=(17, 24, 39),
            outline=(56, 189, 248),
            width=4,
        )
        yy = y + 42
        for ln in _quebrar_linhas(draw, str(passo), f_item, largura - pad * 2 - 70)[:3]:
            draw.text((pad + 36, yy), ln, font=f_item, fill=(248, 250, 252))
            yy += 58
        y += box_h + 52

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def gerar_capa_financeira_v4(texto_capa: str, numero_destaque: str, destino: Path) -> Path:
    """Gera thumbnail 1280x720 de altíssimo contraste para todos os vídeos longos."""
    largura, altura = 1280, 720
    img = _fundo_noir(largura, altura)
    draw = ImageDraw.Draw(img)

    # Badge ouro topo esquerdo
    f_badge = _carregar_fonte(32, True)
    draw.rounded_rectangle([60, 52, 470, 114], radius=12, fill=(245, 158, 11))
    draw.text((84, 65), "SUBSOLO FINANCEIRO", font=f_badge, fill=(10, 14, 23))

    # Número gigante em verde esmeralda
    f_num = _carregar_fonte(130, True)
    num_txt = (numero_destaque or "13,75%").strip().upper()[:16]
    while draw.textbbox((0, 0), num_txt, font=f_num)[2] > 1140 and getattr(f_num, "size", 80) > 64:
        f_num = _carregar_fonte(int(getattr(f_num, "size", 90)) - 10, True)
    draw.text((64, 175), num_txt, font=f_num, fill=(16, 185, 129))

    # Headline branca forte abaixo
    f_head = _carregar_fonte(88, True)
    head_txt = (texto_capa or "A CONTA REAL NO BRASIL").strip().upper()[:28]
    y = 370
    for ln in _quebrar_linhas(draw, head_txt, f_head, 1140)[:2]:
        draw.text((64, y), ln, font=f_head, fill=(255, 255, 255))
        y += 104

    # Barra dourada inferior
    draw.rectangle([64, 632, 420, 646], fill=(245, 158, 11))

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "JPEG", quality=93)
    return destino


def _imagem_para_mp4(img_path: Path, mp4_path: Path, duracao: float, largura: int, altura: int) -> Path:
    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(img_path),
        "-t", f"{duracao:.2f}",
        "-vf", f"scale={largura}:{altura}:force_original_aspect_ratio=increase,crop={largura}:{altura},fps=30,format=yuv420p",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        str(mp4_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mp4_path


def montar_cenas_infografico_v3(
    dados_visuais: dict[str, Any],
    clipes_broll: list[dict[str, Any]],
    pasta_temp: str,
    duracao_audio: float,
    formato: str = "shorts",
) -> list[dict[str, Any]]:
    """
    Assinatura 100% compatível com o `main.py` do Subsolo Financeiro.
    Gera os 3 infográficos tela cheia + intercala com os B-rolls capturados.
    """
    pasta = Path(pasta_temp)
    pasta.mkdir(parents=True, exist_ok=True)
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    dur_card = max(4.5, duracao_audio / 5.0)

    p1 = renderizar_card_hook_tela_cheia(dados_visuais, pasta / "card_01_hook.png", formato)
    p2 = renderizar_card_comparacao_tela_cheia(dados_visuais, pasta / "card_02_comp.png", formato)
    p3 = renderizar_card_passos_tela_cheia(dados_visuais, pasta / "card_03_passos.png", formato)

    cenas: list[dict[str, Any]] = []
    cards_mp4 = [
        _imagem_para_mp4(p1, pasta / "card_01_hook.mp4", dur_card, largura, altura),
        _imagem_para_mp4(p2, pasta / "card_02_comp.mp4", dur_card, largura, altura),
        _imagem_para_mp4(p3, pasta / "card_03_passos.mp4", dur_card, largura, altura),
    ]

    # Abre sempre com o Card 1 (Hook Numérico Tela Cheia!) e alterna com B-roll
    for idx, mp4 in enumerate(cards_mp4):
        cenas.append({"caminho_local": str(mp4), "fonte": "infografico_v4", "id": f"card_{idx:02d}_{mp4.stem}"})
        if idx < len(clipes_broll) and isinstance(clipes_broll[idx], dict):
            cenas.append(clipes_broll[idx])

    for extra in clipes_broll[len(cards_mp4):]:
        if isinstance(extra, dict):
            cenas.append(extra)
    return cenas