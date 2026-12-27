"""
Gerador de Infográficos Animados Tela Cheia + Thumbnail Alto CTR v5 — Subsolo Financeiro.

Upgrades v5:
- 4 Cards Tela Cheia com zoom cinematográfico suave (nunca mais imagem morta):
  1. Card Hook Numérico (abre no segundo 0 do vídeo — acaba com B-roll aleatório na capa do Short!)
  2. Card Comparativo de Barras (ex.: Poupança vs Nubank vs Tesouro Selic)
  3. Card Passo a Passo Prático (3 ações numeradas)
  4. Card CTA / Pergunta de Engajamento (dispara comentários no final)
- Thumbnail 1280x720 de ALTO CTR estilo Primo Pobre / Financeologia (Verde Dinheiro #00E676
  + Amarelo Ouro #FFD400 + contorno preto grosso + selo editorial).
- 100% compatível com `main.py` (todos os itens retornados contêm `"id"`, `"fonte"` e `"caminho_local"`).
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

COR_OURO = (255, 212, 0)
COR_VERDE = (0, 230, 118)
COR_ALERTA = (255, 59, 48)
COR_BRANCO = (255, 255, 255)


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


def _hex_rgb(cor: str, padrao: tuple[int, int, int] = COR_VERDE) -> tuple[int, int, int]:
    c = (cor or "").strip().lstrip("#")
    if len(c) == 6:
        try:
            return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
        except ValueError:
            pass
    return padrao


def _fundo_financeiro(largura: int, altura: int) -> Image.Image:
    img = Image.new("RGB", (largura, altura), (8, 12, 22))
    draw = ImageDraw.Draw(img)
    # Grade financeira discreta
    for x in range(0, largura, 96):
        draw.line([(x, 0), (x, altura)], fill=(15, 23, 38), width=1)
    for y in range(0, altura, 96):
        draw.line([(0, y), (largura, y)], fill=(15, 23, 38), width=1)
    # Faixa superior verde/ouro
    draw.rectangle([0, 0, largura, 16], fill=COR_VERDE)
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
    img = _fundo_financeiro(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    selo_txt = str(dados.get("selo", "CONTA REAL BRASIL")).upper()[:22]
    f_selo = _carregar_fonte(34 if formato == "shorts" else 30, True)
    sb = draw.textbbox((0, 0), selo_txt, font=f_selo)
    draw.rounded_rectangle([pad, 92, pad + (sb[2] - sb[0]) + 56, 158], radius=14, fill=COR_OURO)
    draw.text((pad + 28, 106), selo_txt, font=f_selo, fill=(10, 14, 23))

    f_hook = _carregar_fonte(60 if formato == "shorts" else 56, True)
    hook_txt = str(dados.get("hook_topo", "SIMULAÇÃO REAL BRASIL")).upper()
    y = 240 if formato == "shorts" else 205
    for ln in _quebrar_linhas(draw, hook_txt, f_hook, largura - pad * 2)[:2]:
        draw.text((pad, y), ln, font=f_hook, fill=COR_BRANCO)
        y += 78

    card_top = y + 54
    card_bot = card_top + (440 if formato == "shorts" else 340)
    draw.rounded_rectangle(
        [pad, card_top, largura - pad, card_bot],
        radius=32,
        fill=(14, 21, 36),
        outline=COR_VERDE,
        width=6,
    )
    tam_num = 114 if formato == "shorts" else 128
    f_num = _carregar_fonte(tam_num, True)
    num_txt = str(dados.get("numero_destaque", "13,75% A.A.")).upper()
    while draw.textbbox((0, 0), num_txt, font=f_num)[2] > (largura - pad * 2 - 80) and tam_num > 56:
        tam_num -= 8
        f_num = _carregar_fonte(tam_num, True)
    bbox = draw.textbbox((0, 0), num_txt, font=f_num)
    nw, nh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((largura - nw) // 2, card_top + (card_bot - card_top - nh) // 2 - 18), num_txt, font=f_num, fill=COR_VERDE)

    f_sub = _carregar_fonte(46 if formato == "shorts" else 42, False)
    sub_txt = str(dados.get("subtitulo_destaque", "Conta real com dados oficiais do Brasil"))
    y_sub = card_bot + 64
    for ln in _quebrar_linhas(draw, sub_txt, f_sub, largura - pad * 2)[:3]:
        draw.text((pad, y_sub), ln, font=f_sub, fill=(215, 224, 238))
        y_sub += 62

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def renderizar_card_comparacao_tela_cheia(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_financeiro(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    f_tit = _carregar_fonte(54 if formato == "shorts" else 50, True)
    draw.text((pad, 110 if formato == "shorts" else 80), "COMPARAÇÃO REAL NO BOLSO", font=f_tit, fill=COR_OURO)

    raw_comp = dados.get("comparacao")
    itens = [x for x in raw_comp if isinstance(x, dict)] if isinstance(raw_comp, list) else []
    if not itens:
        itens = [
            {"label": "Poupança", "valor": 78, "texto": "+R$ 78", "cor": "#EF4444"},
            {"label": "CDB 100% CDI", "valor": 114, "texto": "+R$ 114", "cor": "#00E676"},
        ]

    max_val = max((float(x.get("valor", 1)) for x in itens), default=1.0)
    max_val = max(max_val, 1.0)

    f_lbl = _carregar_fonte(42 if formato == "shorts" else 36, True)
    f_val = _carregar_fonte(44 if formato == "shorts" else 38, True)

    y = 260 if formato == "shorts" else 210
    esp = 240 if formato == "shorts" else 175
    larg_max_barra = largura - pad * 2

    for item in itens[:4]:
        lbl = str(item.get("label", "Opção"))
        val = float(item.get("valor", 1))
        txt_val = str(item.get("texto", str(val)))
        cor = _hex_rgb(str(item.get("cor", "#00E676")), COR_VERDE)

        draw.text((pad, y), lbl, font=f_lbl, fill=COR_BRANCO)
        vw = draw.textbbox((0, 0), txt_val, font=f_val)[2]
        draw.text((largura - pad - vw, y), txt_val, font=f_val, fill=cor)

        barra_y = y + 66
        barra_h = 62 if formato == "shorts" else 54
        draw.rounded_rectangle([pad, barra_y, pad + larg_max_barra, barra_y + barra_h], radius=16, fill=(22, 32, 50))
        fill_w = max(int(larg_max_barra * (val / max_val)), 60)
        draw.rounded_rectangle([pad, barra_y, pad + fill_w, barra_y + barra_h], radius=16, fill=cor)
        y += esp

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def renderizar_card_passos_tela_cheia(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_financeiro(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.06)

    f_tit = _carregar_fonte(54 if formato == "shorts" else 50, True)
    draw.text((pad, 110 if formato == "shorts" else 80), "O QUE FAZER AGORA", font=f_tit, fill=COR_VERDE)

    raw_passos = dados.get("passos")
    passos = [str(p) for p in raw_passos if str(p).strip()] if isinstance(raw_passos, list) else []
    if not passos:
        passos = [
            "1. Pare de deixar dinheiro parado na Poupança",
            "2. Use CDB 100% CDI com liquidez diária",
            "3. Automatize seu aporte no dia do pagamento",
        ]

    f_item = _carregar_fonte(42 if formato == "shorts" else 38, True)
    y = 260 if formato == "shorts" else 210
    alt_box = 235 if formato == "shorts" else 185

    for passo in passos[:3]:
        draw.rounded_rectangle(
            [pad, y, largura - pad, y + alt_box],
            radius=24,
            fill=(15, 23, 40),
            outline=COR_OURO,
            width=4,
        )
        y_txt = y + 36
        for ln in _quebrar_linhas(draw, passo, f_item, largura - pad * 2 - 70)[:3]:
            draw.text((pad + 36, y_txt), ln, font=f_item, fill=COR_BRANCO)
            y_txt += 54
        y += alt_box + 42

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def renderizar_card_pergunta_engajamento(dados: dict[str, Any], destino: Path, formato: str = "shorts") -> Path:
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    img = _fundo_financeiro(largura, altura)
    draw = ImageDraw.Draw(img)
    pad = int(largura * 0.07)

    f_tag = _carregar_fonte(38 if formato == "shorts" else 34, True)
    draw.rounded_rectangle([pad, 280 if formato == "shorts" else 170, pad + 420, (350 if formato == "shorts" else 235)], radius=14, fill=COR_OURO)
    draw.text((pad + 28, 294 if formato == "shorts" else 184), "COMENTA ABAIXO", font=f_tag, fill=(10, 14, 23))

    pergunta = str(dados.get("pergunta_final", "Qual é a sua meta financeira para 2027?")).upper()
    f_perg = _carregar_fonte(64 if formato == "shorts" else 58, True)
    y = 430 if formato == "shorts" else 310
    for ln in _quebrar_linhas(draw, pergunta, f_perg, largura - pad * 2)[:4]:
        draw.text((pad, y), ln, font=f_perg, fill=COR_BRANCO)
        y += 84

    draw.rectangle([pad, y + 36, pad + 320, y + 50], fill=COR_VERDE)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "PNG")
    return destino


def gerar_capa_financeira_v4(
    dados: dict[str, Any],
    texto_capa: str,
    destino: Path,
) -> Path:
    """
    Gera Thumbnail 1280x720 de ALTO CTR estilo Primo Pobre / Financeologia:
    - Selo de choque no topo (SELIC 13,75%, PLANO 2027, ALERTA BANCOS)
    - Número gigante em Verde Dinheiro (#00E676) com contorno preto grosso
    - Headline branca/ouro gigante abaixo
    - Seta ascendente gráfica à direita para apelo visual imediato no feed
    """
    largura, altura = 1280, 720
    img = _fundo_financeiro(largura, altura)
    draw = ImageDraw.Draw(img)

    # Gráfico estilizado subindo ao fundo à direita
    pts = [(760, 620), (880, 520), (980, 545), (1120, 360), (1230, 190)]
    draw.line(pts, fill=(0, 230, 118), width=14)
    draw.polygon([(1230, 190), (1175, 200), (1215, 248)], fill=COR_VERDE)

    # Selo editorial no topo esquerdo
    selo_txt = str(dados.get("selo", "CONTA REAL BRASIL")).upper()[:22]
    f_selo = _carregar_fonte(32, True)
    sb = draw.textbbox((0, 0), selo_txt, font=f_selo)
    cor_selo = COR_ALERTA if "ALERTA" in selo_txt else COR_OURO
    cor_txt_selo = COR_BRANCO if "ALERTA" in selo_txt else (10, 14, 23)
    draw.rounded_rectangle([60, 52, 60 + (sb[2] - sb[0]) + 46, 118], radius=12, fill=cor_selo)
    draw.text((83, 66), selo_txt, font=f_selo, fill=cor_txt_selo)

    # Número gigante em verde dinheiro com contorno preto grosso
    tam_num = 148
    f_num = _carregar_fonte(tam_num, True)
    num_txt = str(dados.get("numero_destaque", "13,75% A.A.")).upper()
    while draw.textbbox((0, 0), num_txt, font=f_num)[2] > 1060 and tam_num > 72:
        tam_num -= 8
        f_num = _carregar_fonte(tam_num, True)
    draw.text((66, 168), num_txt, font=f_num, fill=(0, 0, 0))
    draw.text((60, 160), num_txt, font=f_num, fill=COR_VERDE, stroke_width=8, stroke_fill=(0, 0, 0))

    # Headline gigante em branco/ouro
    tam_h = 94
    f_head = _carregar_fonte(tam_h, True)
    head_txt = (texto_capa or "A CONTA REAL NO BRASIL").strip().upper()[:30]
    linhas = _quebrar_linhas(draw, head_txt, f_head, 1080)[:2]
    y = 365
    for idx, ln in enumerate(linhas):
        cor = COR_OURO if idx == len(linhas) - 1 and len(linhas) > 1 else COR_BRANCO
        draw.text((64, y + 6), ln, font=f_head, fill=(0, 0, 0))
        draw.text((60, y), ln, font=f_head, fill=cor, stroke_width=7, stroke_fill=(0, 0, 0))
        y += 108

    draw.rounded_rectangle([60, 626, 420, 644], radius=6, fill=COR_OURO)

    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(destino), "JPEG", quality=94, optimize=True)
    return destino


def _imagem_para_mp4_suave(img_path: Path, mp4_path: Path, duracao: float, largura: int, altura: int) -> Path:
    """Converte o card PNG em MP4 com leve movimento zoom-in (sensação de edição profissional)."""
    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    dur = max(float(duracao), 2.5)
    frames = max(int(round(dur * 30)), 30)
    vf = (
        f"scale={largura * 2}:{altura * 2}:flags=lanczos,"
        f"zoompan=z='1.0+0.045*(on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={largura}x{altura}:fps=30,format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", f"{dur:.2f}", "-i", str(img_path),
        "-vf", vf,
        "-t", f"{dur:.2f}",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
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
    Abre SEMPRE com o Card 1 (Hook Numérico Tela Cheia no segundo 0!),
    intercala B-rolls limpos e encerra com o Card 4 de Engajamento.
    """
    pasta = Path(pasta_temp)
    pasta.mkdir(parents=True, exist_ok=True)
    largura, altura = (1080, 1920) if formato == "shorts" else (1920, 1080)
    dur_card = max(4.5, min(duracao_audio / 6.0, 9.5))

    p1 = renderizar_card_hook_tela_cheia(dados_visuais, pasta / "card_01_hook.png", formato)
    p2 = renderizar_card_comparacao_tela_cheia(dados_visuais, pasta / "card_02_comp.png", formato)
    p3 = renderizar_card_passos_tela_cheia(dados_visuais, pasta / "card_03_passos.png", formato)
    p4 = renderizar_card_pergunta_engajamento(dados_visuais, pasta / "card_04_cta.png", formato)

    cards_mp4 = [
        _imagem_para_mp4_suave(p1, pasta / "card_01_hook.mp4", dur_card, largura, altura),
        _imagem_para_mp4_suave(p2, pasta / "card_02_comp.mp4", dur_card, largura, altura),
        _imagem_para_mp4_suave(p3, pasta / "card_03_passos.mp4", dur_card, largura, altura),
        _imagem_para_mp4_suave(p4, pasta / "card_04_cta.mp4", max(3.5, dur_card * 0.8), largura, altura),
    ]

    cenas: list[dict[str, Any]] = []
    # Card 1 abre no segundo 0; alterna com B-rolls; Card 4 fecha o vídeo
    for idx, mp4 in enumerate(cards_mp4[:-1]):
        cenas.append({"caminho_local": str(mp4), "fonte": "infografico_v5", "id": f"card_{idx:02d}_{mp4.stem}"})
        if idx < len(clipes_broll) and isinstance(clipes_broll[idx], dict):
            cenas.append(clipes_broll[idx])

    for extra in clipes_broll[len(cards_mp4) - 1:]:
        if isinstance(extra, dict):
            cenas.append(extra)

    cenas.append({"caminho_local": str(cards_mp4[-1]), "fonte": "infografico_v5", "id": f"card_03_{cards_mp4[-1].stem}"})
    return cenas
