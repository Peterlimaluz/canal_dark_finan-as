"""
Motor v3 Infográfico Noir para o Subsolo Financeiro (Python + Pillow + Matplotlib + FFmpeg).

Gera clipes MP4 100% programáticos em alta definição (1080x1920 para Shorts ou 1920x1080 para Longos):
1. Contador animado em R$ (Frame 0 — prende o olho nos primeiros 1,5s mesmo no mudo).
2. Card estilo Fatura / Alerta Banco Central com marca-texto animado.
3. Gráfico cinético dark-mode no Matplotlib (curva de perda em vermelho vs. ganho em esmeralda).
4. Split-Card de comparação direta (Banco leva vs. Seu bolso).
5. Gradação Noir obrigatória em qualquer B-roll de fundo (sem áudio original).
"""

from __future__ import annotations

import math
import os
import subprocess
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS_PADRAO = 30

COR_BG = (11, 15, 23)         # #0B0F17
COR_CARD = (20, 27, 41)       # #141B29
COR_BORDA = (45, 58, 82)      # #2D3A52
COR_TEXTO = (248, 250, 252)   # #F8FAFC
COR_MUTE = (148, 163, 184)    # #94A3B8
COR_VERMELHO = (239, 68, 68)  # #EF4444
COR_VERDE = (16, 185, 129)    # #10B981
COR_OURO = (245, 158, 11)     # #F59E0B


def _encontrar_fonte(negrito: bool = True) -> str | None:
    candidatos = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
        ]
        if negrito
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for caminho in candidatos:
        if os.path.exists(caminho):
            return caminho
    return None


def _carregar_fonte(tamanho: int, negrito: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    caminho = _encontrar_fonte(negrito=negrito)
    if caminho:
        try:
            return ImageFont.truetype(caminho, tamanho)
        except Exception:
            pass
    return ImageFont.load_default()


def _formatar_reais(valor: float) -> str:
    inteiro = int(round(valor))
    s = f"{inteiro:,}".replace(",", ".")
    return f"R$ {s}"


def _quebrar_linhas(texto: str, max_chars: int) -> list[str]:
    palavras = texto.split()
    linhas: list[str] = []
    atual = ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if len(teste) <= max_chars or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def _dimensoes_formato(formato: str) -> tuple[int, int]:
    return (1080, 1920) if formato == "shorts" else (1920, 1080)


def _desenhar_grade_noir(draw: ImageDraw.ImageDraw, largura: int, altura: int) -> None:
    passo = 90
    cor_linha = (22, 30, 46)
    for x in range(0, largura, passo):
        draw.line([(x, 0), (x, altura)], fill=cor_linha, width=1)
    for y in range(0, altura, passo):
        draw.line([(0, y), (largura, y)], fill=cor_linha, width=1)


def _codificar_frames_para_mp4(pasta_frames: Path, caminho_saida: str, fps: int = FPS_PADRAO) -> str:
    Path(caminho_saida).parent.mkdir(parents=True, exist_ok=True)
    padrao = str(pasta_frames / "frame_%04d.png")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", padrao,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        caminho_saida,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(caminho_saida):
        raise RuntimeError(f"FFmpeg falhou ao codificar {caminho_saida}: {res.stderr[-300:]}")
    return caminho_saida


def renderizar_contador_rs(
    valor_inicial: float,
    valor_final: float,
    rotulo_topo: str,
    rotulo_base: str,
    caminho_saida: str,
    duracao: float = 3.5,
    formato: str = "shorts",
    eh_perda: bool = True,
) -> str:
    """State 1 (Frame 0): Contador animado em R$ com ease-out cúbico."""
    largura, altura = _dimensoes_formato(formato)
    total_frames = max(15, int(round(duracao * FPS_PADRAO)))
    cor_destaque = COR_VERMELHO if eh_perda else COR_VERDE

    pasta_tmp = Path(caminho_saida).parent / (Path(caminho_saida).stem + "_frames")
    pasta_tmp.mkdir(parents=True, exist_ok=True)

    f_topo = _carregar_fonte(42 if formato == "shorts" else 44, negrito=True)
    f_num = _carregar_fonte(126 if formato == "shorts" else 148, negrito=True)
    f_base = _carregar_fonte(36 if formato == "shorts" else 38, negrito=False)

    cy = int(altura * (0.40 if formato == "shorts" else 0.48))

    for i in range(total_frames):
        t = min(1.0, i / max(1, int(total_frames * 0.72)))
        eased = 1.0 - (1.0 - t) ** 3
        val_atual = valor_inicial + (valor_final - valor_inicial) * eased

        img = Image.new("RGB", (largura, altura), COR_BG)
        draw = ImageDraw.Draw(img)
        _desenhar_grade_noir(draw, largura, altura)

        # Barra de acento superior
        draw.rectangle([0, 0, largura, 14], fill=cor_destaque)

        # Selo de topo
        topo_txt = rotulo_topo.upper()[:42]
        bbox_t = draw.textbbox((0, 0), topo_txt, font=f_topo)
        tw = bbox_t[2] - bbox_t[0]
        draw.text(((largura - tw) / 2, cy - 170), topo_txt, font=f_topo, fill=COR_OURO)

        # Valor principal em R$
        num_txt = _formatar_reais(val_atual)
        bbox_n = draw.textbbox((0, 0), num_txt, font=f_num)
        nw = bbox_n[2] - bbox_n[0]
        draw.text(((largura - nw) / 2, cy - 60), num_txt, font=f_num, fill=cor_destaque)

        # Barra de progresso sutil abaixo do número
        bw = int(largura * 0.68)
        bx = (largura - bw) // 2
        by = cy + 108
        draw.rounded_rectangle([bx, by, bx + bw, by + 16], radius=8, fill=COR_CARD)
        draw.rounded_rectangle(
            [bx, by, bx + max(16, int(bw * eased)), by + 16],
            radius=8,
            fill=cor_destaque,
        )

        # Legenda base
        base_linhas = _quebrar_linhas(rotulo_base, 34 if formato == "shorts" else 52)
        for idx, ln in enumerate(base_linhas[:2]):
            bbox_b = draw.textbbox((0, 0), ln, font=f_base)
            lw = bbox_b[2] - bbox_b[0]
            draw.text(((largura - lw) / 2, by + 44 + idx * 48), ln, font=f_base, fill=COR_TEXTO)

        img.save(pasta_tmp / f"frame_{i:04d}.png")

    saida = _codificar_frames_para_mp4(pasta_tmp, caminho_saida)
    for f in pasta_tmp.glob("*.png"):
        f.unlink(missing_ok=True)
    pasta_tmp.rmdir()
    return saida


def renderizar_card_fatura(
    cabecalho: str,
    manchete: str,
    destaque_numero: str,
    caminho_saida: str,
    duracao: float = 4.0,
    formato: str = "shorts",
) -> str:
    """State 2: Card estilo recorte de fatura / comunicado com marca-texto animado."""
    largura, altura = _dimensoes_formato(formato)
    total_frames = max(15, int(round(duracao * FPS_PADRAO)))

    pasta_tmp = Path(caminho_saida).parent / (Path(caminho_saida).stem + "_frames")
    pasta_tmp.mkdir(parents=True, exist_ok=True)

    f_tag = _carregar_fonte(30, negrito=True)
    f_man = _carregar_fonte(52 if formato == "shorts" else 58, negrito=True)
    f_dst = _carregar_fonte(76 if formato == "shorts" else 84, negrito=True)

    margem = 74 if formato == "shorts" else 220
    card_top = int(altura * (0.24 if formato == "shorts" else 0.18))
    card_bot = int(altura * (0.64 if formato == "shorts" else 0.78))

    linhas_man = _quebrar_linhas(manchete, 24 if formato == "shorts" else 38)[:3]

    for i in range(total_frames):
        t = min(1.0, i / max(1, int(total_frames * 0.45)))
        eased = 1.0 - (1.0 - t) ** 3

        img = Image.new("RGB", (largura, altura), COR_BG)
        draw = ImageDraw.Draw(img)
        _desenhar_grade_noir(draw, largura, altura)

        # Card principal estilo recorte editorial escuro
        draw.rounded_rectangle(
            [margem, card_top, largura - margem, card_bot],
            radius=24,
            fill=COR_CARD,
            outline=COR_BORDA,
            width=3,
        )
        draw.rectangle([margem, card_top, margem + 14, card_bot], fill=COR_OURO)

        # Cabeçalho do documento
        draw.text((margem + 48, card_top + 44), cabecalho.upper()[:38], font=f_tag, fill=COR_MUTE)
        draw.line(
            [(margem + 48, card_top + 96), (largura - margem - 48, card_top + 96)],
            fill=COR_BORDA,
            width=2,
        )

        # Manchete
        y_txt = card_top + 132
        for ln in linhas_man:
            draw.text((margem + 48, y_txt), ln, font=f_man, fill=COR_TEXTO)
            y_txt += 68

        # Faixa de marca-texto animada sobre o número-chave
        dst_txt = destaque_numero.upper()[:26]
        bbox_d = draw.textbbox((0, 0), dst_txt, font=f_dst)
        dw = bbox_d[2] - bbox_d[0]
        dh = bbox_d[3] - bbox_d[1]
        hx = margem + 48
        hy = card_bot - dh - 82
        hw_max = min(largura - margem - 48 - hx, dw + 36)
        hw_atual = max(8, int(hw_max * eased))

        draw.rounded_rectangle([hx - 12, hy - 10, hx - 12 + hw_atual, hy + dh + 22], radius=10, fill=COR_OURO)
        draw.text((hx, hy), dst_txt, font=f_dst, fill=COR_BG if eased > 0.35 else COR_OURO)

        img.save(pasta_tmp / f"frame_{i:04d}.png")

    saida = _codificar_frames_para_mp4(pasta_tmp, caminho_saida)
    for f in pasta_tmp.glob("*.png"):
        f.unlink(missing_ok=True)
    pasta_tmp.rmdir()
    return saida


def renderizar_grafico_cinetico(
    titulo: str,
    labels: list[str],
    serie_ruim_nome: str,
    serie_ruim: list[float],
    serie_boa_nome: str,
    serie_boa: list[float],
    caminho_saida: str,
    duracao: float = 5.0,
    formato: str = "shorts",
) -> str:
    """State 3: Gráfico cinético dark-mode no Matplotlib (perda vs. alternativa)."""
    largura, altura = _dimensoes_formato(formato)
    dpi = 100
    total_frames = max(20, int(round(duracao * FPS_PADRAO)))

    pasta_tmp = Path(caminho_saida).parent / (Path(caminho_saida).stem + "_frames")
    pasta_tmp.mkdir(parents=True, exist_ok=True)

    n = min(len(labels), len(serie_ruim), len(serie_boa))
    if n < 2:
        labels = ["Mês 1", "Mês 4", "Mês 8", "Mês 12"]
        serie_ruim = [5000.0, 8200.0, 13100.0, 18420.0]
        serie_boa = [5000.0, 5180.0, 5370.0, 5580.0]
        n = 4

    x_pts = np.arange(n, dtype=float)
    y_ruim = np.array(serie_ruim[:n], dtype=float)
    y_boa = np.array(serie_boa[:n], dtype=float)
    y_max = float(max(y_ruim.max(), y_boa.max(), 100.0)) * 1.18

    # Interpola para curva suave frame a frame
    x_dense = np.linspace(0, n - 1, 120)
    y_ruim_dense = np.interp(x_dense, x_pts, y_ruim)
    y_boa_dense = np.interp(x_dense, x_pts, y_boa)

    fig = plt.figure(figsize=(largura / dpi, altura / dpi), dpi=dpi, facecolor="#0B0F17")
    ax = fig.add_axes(
        (0.14, 0.34, 0.78, 0.42) if formato == "shorts" else (0.10, 0.16, 0.82, 0.66),
        facecolor="#111827",
    )

    for i in range(total_frames):
        ax.clear()
        ax.set_facecolor("#111827")
        progresso = min(1.0, i / max(1, int(total_frames * 0.72)))
        eased = 1.0 - (1.0 - progresso) ** 2.2
        corte = max(2, int(round(eased * len(x_dense))))

        x_slice = [float(v) for v in x_dense[:corte]]
        y_ruim_slice = [float(v) for v in y_ruim_dense[:corte]]
        y_boa_slice = [float(v) for v in y_boa_dense[:corte]]

        ax.plot(x_slice, y_ruim_slice, color="#EF4444", linewidth=6.5, label=serie_ruim_nome)
        ax.fill_between(x_slice, 0.0, y_ruim_slice, color="#EF4444", alpha=0.14)

        ax.plot(x_slice, y_boa_slice, color="#10B981", linewidth=6.0, label=serie_boa_nome)
        ax.fill_between(x_slice, 0.0, y_boa_slice, color="#10B981", alpha=0.12)

        # Ponto final com rótulo ao vivo
        ax.scatter([x_dense[corte - 1]], [y_ruim_dense[corte - 1]], color="#EF4444", s=160, zorder=5)
        ax.scatter([x_dense[corte - 1]], [y_boa_dense[corte - 1]], color="#10B981", s=140, zorder=5)

        if progresso >= 0.70:
            ax.annotate(
                _formatar_reais(float(y_ruim[-1])),
                xy=(x_pts[-1], float(y_ruim[-1])),
                xytext=(-12, 16),
                textcoords="offset points",
                ha="right",
                color="#FCA5A5",
                fontsize=22,
                fontweight="bold",
            )
            ax.annotate(
                _formatar_reais(float(y_boa[-1])),
                xy=(x_pts[-1], float(y_boa[-1])),
                xytext=(-12, -28),
                textcoords="offset points",
                ha="right",
                color="#6EE7B7",
                fontsize=20,
                fontweight="bold",
            )

        ax.set_xlim(-0.15, n - 0.85)
        ax.set_ylim(0, y_max)
        ax.set_xticks(x_pts)
        ax.set_xticklabels(labels[:n], color="#CBD5E1", fontsize=18, fontweight="bold")
        ax.tick_params(axis="y", colors="#94A3B8", labelsize=16)
        ax.grid(axis="y", color="#1E293B", linestyle="--", linewidth=1.2)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        for spine in ("bottom", "left"):
            ax.spines[spine].set_color("#334155")

        ax.set_title(titulo.upper()[:42], color="#F8FAFC", fontsize=24, fontweight="bold", pad=22)
        ax.legend(
            loc="upper left",
            frameon=False,
            labelcolor="#F8FAFC",
            fontsize=18,
        )

        fig.savefig(str(pasta_tmp / f"frame_{i:04d}.png"), facecolor="#0B0F17")

    plt.close(fig)
    saida = _codificar_frames_para_mp4(pasta_tmp, caminho_saida)
    for f in pasta_tmp.glob("*.png"):
        f.unlink(missing_ok=True)
    pasta_tmp.rmdir()
    return saida


def renderizar_split_card(
    ruim_titulo: str,
    ruim_valor: str,
    bom_titulo: str,
    bom_valor: str,
    caminho_saida: str,
    duracao: float = 4.0,
    formato: str = "shorts",
) -> str:
    """State 4: Split-Card comparativo (vermelho = perda/banco vs. verde = seu bolso)."""
    largura, altura = _dimensoes_formato(formato)
    total_frames = max(15, int(round(duracao * FPS_PADRAO)))

    pasta_tmp = Path(caminho_saida).parent / (Path(caminho_saida).stem + "_frames")
    pasta_tmp.mkdir(parents=True, exist_ok=True)

    f_lbl = _carregar_fonte(38 if formato == "shorts" else 40, negrito=True)
    f_val = _carregar_fonte(92 if formato == "shorts" else 104, negrito=True)
    f_vs = _carregar_fonte(34, negrito=True)

    for i in range(total_frames):
        t = min(1.0, i / max(1, int(total_frames * 0.25)))
        eased = 1.0 - (1.0 - t) ** 3
        desloc = int((1.0 - eased) * 180)

        img = Image.new("RGB", (largura, altura), COR_BG)
        draw = ImageDraw.Draw(img)
        _desenhar_grade_noir(draw, largura, altura)

        if formato == "shorts":
            pad = 70
            # Painel superior (vermelho)
            y1, y2 = 340, 740
            draw.rounded_rectangle(
                [pad - desloc, y1, largura - pad - desloc, y2],
                radius=24,
                fill=(45, 16, 22),
                outline=COR_VERMELHO,
                width=4,
            )
            rt = ruim_titulo.upper()[:28]
            bw1 = draw.textbbox((0, 0), rt, font=f_lbl)[2]
            draw.text(((largura - bw1) / 2 - desloc, y1 + 78), rt, font=f_lbl, fill=(252, 165, 165))
            rv = ruim_valor[:18]
            bw2 = draw.textbbox((0, 0), rv, font=f_val)[2]
            draw.text(((largura - bw2) / 2 - desloc, y1 + 168), rv, font=f_val, fill=COR_VERMELHO)

            # Badge VS
            draw.ellipse([largura // 2 - 42, 768, largura // 2 + 42, 852], fill=COR_OURO)
            vs_w = draw.textbbox((0, 0), "VS", font=f_vs)[2]
            draw.text(((largura - vs_w) / 2, 790), "VS", font=f_vs, fill=COR_BG)

            # Painel inferior (esmeralda)
            y3, y4 = 880, 1280
            draw.rounded_rectangle(
                [pad + desloc, y3, largura - pad + desloc, y4],
                radius=24,
                fill=(12, 42, 34),
                outline=COR_VERDE,
                width=4,
            )
            bt = bom_titulo.upper()[:28]
            bw3 = draw.textbbox((0, 0), bt, font=f_lbl)[2]
            draw.text(((largura - bw3) / 2 + desloc, y3 + 78), bt, font=f_lbl, fill=(110, 231, 183))
            bv = bom_valor[:18]
            bw4 = draw.textbbox((0, 0), bv, font=f_val)[2]
            draw.text(((largura - bw4) / 2 + desloc, y3 + 168), bv, font=f_val, fill=COR_VERDE)
        else:
            pad_y = 220
            mid = largura // 2
            draw.rounded_rectangle(
                [90, pad_y - desloc, mid - 36, altura - pad_y - desloc],
                radius=24,
                fill=(45, 16, 22),
                outline=COR_VERMELHO,
                width=4,
            )
            draw.text((150, pad_y + 130 - desloc), ruim_titulo.upper()[:24], font=f_lbl, fill=(252, 165, 165))
            draw.text((150, pad_y + 240 - desloc), ruim_valor[:18], font=f_val, fill=COR_VERMELHO)

            draw.rounded_rectangle(
                [mid + 36, pad_y + desloc, largura - 90, altura - pad_y + desloc],
                radius=24,
                fill=(12, 42, 34),
                outline=COR_VERDE,
                width=4,
            )
            draw.text((mid + 96, pad_y + 130 + desloc), bom_titulo.upper()[:24], font=f_lbl, fill=(110, 231, 183))
            draw.text((mid + 96, pad_y + 240 + desloc), bom_valor[:18], font=f_val, fill=COR_VERDE)

        img.save(pasta_tmp / f"frame_{i:04d}.png")

    saida = _codificar_frames_para_mp4(pasta_tmp, caminho_saida)
    for f in pasta_tmp.glob("*.png"):
        f.unlink(missing_ok=True)
    pasta_tmp.rmdir()
    return saida


def aplicar_filtro_noir_broll(
    caminho_entrada: str,
    caminho_saida: str,
    duracao: float = 4.0,
    formato: str = "shorts",
) -> str:
    """Aplica gradação Noir de alto contraste (sem áudio original) em qualquer B-roll."""
    largura, altura = _dimensoes_formato(formato)
    vf = (
        f"scale={largura}:{altura}:force_original_aspect_ratio=increase,"
        f"crop={largura}:{altura},"
        "eq=contrast=1.22:brightness=-0.12:saturation=0.35,"
        "vignette=angle=PI/4,fps=30,format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", caminho_entrada,
        "-t", str(duracao),
        "-an",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        caminho_saida,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(caminho_saida):
        return caminho_entrada
    return caminho_saida


def montar_cenas_infografico_v3(
    dados_visuais: dict[str, Any],
    clipes_broll: list[dict[str, Any]],
    pasta_temp: str,
    duracao_audio: float,
    formato: str = "shorts",
) -> list[dict[str, Any]]:
    """
    Máquina de Estados Visual v3: intercala automaticamente
    [Contador R$ -> Card Fatura -> Gráfico Matplotlib -> Split-Card -> B-roll Noir]
    para manter 1 troca visual a cada 3–5 segundos e zero aparência de template genérico.
    """
    os.makedirs(pasta_temp, exist_ok=True)
    cenas: list[dict[str, Any]] = []

    try:
        v_ini = float(dados_visuais.get("valor_inicial", 5000))
        v_fim = float(dados_visuais.get("valor_final", 18420))
        c1 = renderizar_contador_rs(
            valor_inicial=v_ini,
            valor_final=v_fim,
            rotulo_topo=str(dados_visuais.get("rotulo_topo", "ALERTA FINANCEIRO")),
            rotulo_base=str(dados_visuais.get("rotulo_base", "O custo silencioso no seu bolso")),
            caminho_saida=os.path.join(pasta_temp, "v3_01_contador.mp4"),
            duracao=3.5 if formato == "shorts" else 5.0,
            formato=formato,
            eh_perda=bool(dados_visuais.get("eh_perda", True)),
        )
        cenas.append({"fonte": "infografico_v3", "id": "contador", "caminho_local": c1})
    except Exception as exc:
        print(f"    [AVISO v3] Falha ao renderizar contador R$: {exc}")

    try:
        c2 = renderizar_card_fatura(
            cabecalho=str(dados_visuais.get("fatura_cabecalho", "RELATÓRIO FINANCEIRO · BRASIL")),
            manchete=str(dados_visuais.get("fatura_manchete", "Taxa efetiva que drena sua renda sem aviso")),
            destaque_numero=str(dados_visuais.get("fatura_destaque", "430% AO ANO")),
            caminho_saida=os.path.join(pasta_temp, "v3_02_fatura.mp4"),
            duracao=4.0 if formato == "shorts" else 6.0,
            formato=formato,
        )
        cenas.append({"fonte": "infografico_v3", "id": "fatura", "caminho_local": c2})
    except Exception as exc:
        print(f"    [AVISO v3] Falha ao renderizar card fatura: {exc}")

    try:
        raw_graf = dados_visuais.get("grafico")
        graf: dict[str, Any] = raw_graf if isinstance(raw_graf, dict) else {}
        raw_labels = graf.get("labels")
        labels_graf = raw_labels if isinstance(raw_labels, list) and raw_labels else ["Mês 1", "Mês 4", "Mês 8", "Mês 12"]
        raw_ruim = graf.get("serie_ruim")
        serie_ruim_graf = raw_ruim if isinstance(raw_ruim, list) and raw_ruim else [5000, 8200, 13100, 18420]
        raw_boa = graf.get("serie_boa")
        serie_boa_graf = raw_boa if isinstance(raw_boa, list) and raw_boa else [5000, 5180, 5370, 5580]
        c3 = renderizar_grafico_cinetico(
            titulo=str(graf.get("titulo", "ARMADILHA VS. ALTERNATIVA")),
            labels=[str(x) for x in labels_graf],
            serie_ruim_nome=str(graf.get("serie_ruim_nome", "Juros do Banco")),
            serie_ruim=[float(x) for x in serie_ruim_graf],
            serie_boa_nome=str(graf.get("serie_boa_nome", "Tesouro Selic")),
            serie_boa=[float(x) for x in serie_boa_graf],
            caminho_saida=os.path.join(pasta_temp, "v3_03_grafico.mp4"),
            duracao=5.5 if formato == "shorts" else 7.5,
            formato=formato,
        )
        cenas.append({"fonte": "infografico_v3", "id": "grafico", "caminho_local": c3})
    except Exception as exc:
        print(f"    [AVISO v3] Falha ao renderizar gráfico cinético: {exc}")

    try:
        raw_sp = dados_visuais.get("split_card")
        sp: dict[str, Any] = raw_sp if isinstance(raw_sp, dict) else {}
        c4 = renderizar_split_card(
            ruim_titulo=str(sp.get("ruim_titulo", "O BANCO LEVA")),
            ruim_valor=str(sp.get("ruim_valor", "R$ 13.420")),
            bom_titulo=str(sp.get("bom_titulo", "SEU BOLSO")),
            bom_valor=str(sp.get("bom_valor", "R$ 5.000")),
            caminho_saida=os.path.join(pasta_temp, "v3_04_split.mp4"),
            duracao=4.0 if formato == "shorts" else 6.0,
            formato=formato,
        )
        cenas.append({"fonte": "infografico_v3", "id": "split", "caminho_local": c4})
    except Exception as exc:
        print(f"    [AVISO v3] Falha ao renderizar split-card: {exc}")

    # Intercala B-roll Noir tratado para completar o tempo total do áudio
    brolls_noir: list[dict[str, Any]] = []
    for idx, clipe in enumerate(clipes_broll):
        src = str(clipe.get("caminho_local", ""))
        if not src or not os.path.exists(src):
            continue
        dst = os.path.join(pasta_temp, f"v3_noir_{idx:02d}.mp4")
        tratado = aplicar_filtro_noir_broll(
            src,
            dst,
            duracao=3.5 if formato == "shorts" else 6.5,
            formato=formato,
        )
        brolls_noir.append({**clipe, "caminho_local": tratado})

    # Sequência final alternada: [Contador, B-roll Noir, Fatura, Gráfico, B-roll Noir, Split, ...]
    sequencia: list[dict[str, Any]] = []
    if len(cenas) >= 1:
        sequencia.append(cenas[0])
    if len(brolls_noir) >= 1:
        sequencia.append(brolls_noir[0])
    if len(cenas) >= 2:
        sequencia.append(cenas[1])
    if len(cenas) >= 3:
        sequencia.append(cenas[2])
    if len(brolls_noir) >= 2:
        sequencia.append(brolls_noir[1])
    if len(cenas) >= 4:
        sequencia.append(cenas[3])
    for extra in brolls_noir[2:]:
        sequencia.append(extra)

    # Garante clipes suficientes para cobrir toda a duração do áudio
    dur_media = 4.0 if formato == "shorts" else 6.5
    alvo_qtd = max(len(sequencia), math.ceil(duracao_audio / dur_media) + 1)
    if sequencia:
        base_len = len(sequencia)
        idx_rep = 0
        while len(sequencia) < alvo_qtd:
            sequencia.append(sequencia[idx_rep % base_len])
            idx_rep += 1

    return sequencia
