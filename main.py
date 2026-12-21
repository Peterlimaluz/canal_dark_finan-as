import argparse
import math
import os
import shutil
from datetime import datetime
from dotenv import load_dotenv

from src.analisador_video import analisar_video
from src.capturador_midia import capturar_clipes
from src.config_loader import carregar_config
from src.database import (
    contar_uploads_hoje,
    listar_titulos_recentes,
    registrar_clipes_usados,
    registrar_roteiro_usado,
    registrar_upload,
    roteiro_ja_usado,
    titulo_ja_usado,
)
from src.gerador_infografico import montar_cenas_infografico_v3
from src.gerador_roteiro import gerar_pacote_infografico_v3
from src.gerador_thumb import gerar_thumbnail_longo
from src.legendador import _obter_duracao_audio, gerar_narracao_e_legenda
from src.transformador_video import montar_video_unico
from src.youtube_uploader import fazer_upload_youtube

load_dotenv()

TEMP_DIR = "temp"


def limpar_pasta_temp() -> None:
    if not os.path.exists(TEMP_DIR):
        return
    for nome in os.listdir(TEMP_DIR):
        caminho = os.path.join(TEMP_DIR, nome)
        try:
            if os.path.isfile(caminho) or os.path.islink(caminho):
                os.unlink(caminho)
            elif os.path.isdir(caminho):
                shutil.rmtree(caminho)
        except Exception as e:
            print(f"[AVISO] Não foi possível remover {caminho}: {e}")


def _selecionar_roteiro_local(cfg: dict, formato: str) -> tuple[str | None, str | None, str | None]:
    pasta = cfg.get("narracao", {}).get("pasta_roteiros", "")
    if not pasta or not os.path.isdir(pasta):
        return None, None, None

    prefixo = "short" if formato == "shorts" else "longo"
    arquivos = sorted(f for f in os.listdir(pasta) if f.lower().endswith(".txt"))

    candidatos = [f for f in arquivos if prefixo in f.lower()] or arquivos
    for nome in candidatos:
        if roteiro_ja_usado(nome):
            continue
        caminho = os.path.join(pasta, nome)
        with open(caminho, "r", encoding="utf-8") as f:
            linhas = [ln.strip() for ln in f.readlines() if ln.strip()]
        if len(linhas) >= 2:
            return nome, linhas[0], " ".join(linhas[1:])
    return None, None, None


def _decidir_proximo_formato(cfg: dict, modo: str) -> str | None:
    limites = cfg["limites"]
    longos_hoje = contar_uploads_hoje(formato="longo")
    shorts_hoje = contar_uploads_hoje(formato="shorts")

    max_longos = int(limites.get("max_longos_dia", 1))
    max_shorts = int(limites.get("max_shorts_dia", 1))

    print(f"[COTA HOJE] Longos: {longos_hoje}/{max_longos} | Shorts: {shorts_hoje}/{max_shorts}")

    if modo == "longo":
        return "longo" if longos_hoje < max_longos else None
    if modo == "short":
        return "shorts" if shorts_hoje < max_shorts else None

    if longos_hoje < max_longos:
        return "longo"
    if shorts_hoje < max_shorts:
        return "shorts"
    return None


def executar_agente(modo: str = "auto", dry_run: bool = False) -> None:
    cfg = carregar_config()
    canal_nome = cfg["canal"]["nome"]
    print(f"[INÍCIO v3 Infográfico Noir] Canal: {canal_nome} | Modo: {modo}")

    formato = _decidir_proximo_formato(cfg, modo)
    if not formato:
        print("[LIMITE] Meta diária já atingida para o formato solicitado. Encerrando.")
        return

    try:
        descricao_unica: str | None = None
        texto_thumb: str | None = None
        dados_visuais: dict = {}

        nome_roteiro, titulo, texto_narracao = _selecionar_roteiro_local(cfg, formato)
        if not texto_narracao:
            print(" -> Gerando roteiro investigativo + dados visuais v3 (Gemini + fallback Groq)...")
            titulos_recentes = listar_titulos_recentes(limite=35)
            for _ in range(2):
                pacote = gerar_pacote_infografico_v3(
                    cfg, formato=formato, titulos_ja_usados=titulos_recentes
                )
                if pacote and not titulo_ja_usado(pacote["titulo"]):
                    titulo = pacote["titulo"]
                    texto_narracao = pacote["roteiro"]
                    descricao_unica = pacote.get("descricao")
                    texto_thumb = pacote.get("texto_thumb")
                    dados_visuais = pacote.get("dados_visuais") or {}
                    break
                if pacote:
                    print(f"    [AVISO] Título repetido ('{pacote['titulo']}'). Solicitando novo tema...")
                    titulos_recentes.append(pacote["titulo"])

        if not texto_narracao or not titulo:
            print("[BLOQUEADO] Nenhum roteiro único disponível. Upload cancelado.")
            return

        if titulo_ja_usado(titulo):
            print(f"[BLOQUEADO] Título '{titulo}' já publicado anteriormente. Upload cancelado.")
            return

        print(f" -> Título definido: {titulo}")

        os.makedirs(TEMP_DIR, exist_ok=True)
        audio_tmp = os.path.join(TEMP_DIR, "narracao.mp3")
        ass_tmp = os.path.join(TEMP_DIR, "legenda.ass")
        voz = cfg.get("narracao", {}).get("voz_edge_tts", "pt-BR-AntonioNeural")
        print(f" -> Gerando narração ({voz}) e legenda...")
        caminho_narracao, caminho_legenda = gerar_narracao_e_legenda(
            texto=texto_narracao,
            caminho_audio=audio_tmp,
            caminho_ass=ass_tmp,
            cfg=cfg,
            formato=formato,
        )
        if not caminho_narracao:
            print("[ERRO] Falha ao gerar áudio da narração. Upload cancelado.")
            return

        duracao_audio = _obter_duracao_audio(caminho_narracao)
        edicao = cfg["edicao"]
        duracao_corte = float(
            edicao["duracao_corte_short_seg"]
            if formato == "shorts"
            else edicao["duracao_corte_longo_seg"]
        )

        # Captura poucos B-rolls de apoio (filtrados) para intercalar com os infográficos Noir
        qtd_broll = 3 if formato == "shorts" else max(4, math.ceil(duracao_audio / (duracao_corte * 2)))
        print(f" -> Duração da narração: {duracao_audio:.1f}s | Capturando {qtd_broll} B-rolls de apoio...")
        clipes_broll = capturar_clipes(cfg, formato=formato, qtd_desejada=qtd_broll) or []

        if edicao.get("usar_infografico_v3", True):
            print(" -> Renderizando infográficos Noir v3 (Contador R$, Fatura, Gráfico Matplotlib, Split-Card)...")
            clipes = montar_cenas_infografico_v3(
                dados_visuais=dados_visuais,
                clipes_broll=clipes_broll,
                pasta_temp=os.path.join(TEMP_DIR, "v3_infograficos"),
                duracao_audio=duracao_audio,
                formato=formato,
            )
        else:
            clipes = clipes_broll

        if not clipes:
            print("[ERRO] Nenhuma cena visual disponível para montagem.")
            return

        producao_id = f"{formato}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        saida_final = os.path.join(TEMP_DIR, f"{producao_id}.mp4")
        print(f" -> Montando vídeo v3 ({formato.upper()}) com {len(clipes)} cenas alternadas...")
        montar_video_unico(
            clipes=clipes,
            caminho_final=saida_final,
            cfg=cfg,
            formato=formato,
            caminho_narracao=caminho_narracao,
            caminho_legenda=caminho_legenda,
        )

        info_video = analisar_video(saida_final)
        print(
            f" -> Vídeo pronto: {info_video['duracao']}s "
            f"({info_video['largura']}x{info_video['altura']}) | "
            f"Formato: {info_video['formato'].upper()}"
        )

        caminho_thumb = None
        if not info_video["eh_short"] and clipes:
            thumb_tmp = os.path.join(TEMP_DIR, f"{producao_id}_thumb.jpg")
            caminho_thumb = gerar_thumbnail_longo(
                caminho_clipe_base=clipes[0]["caminho_local"],
                texto_thumb=texto_thumb or " ".join(titulo.split()[:3]),
                caminho_saida=thumb_tmp,
                cfg=cfg,
            )
            if caminho_thumb:
                print(f" -> Thumbnail automática gerada: {caminho_thumb}")

        meta_cfg = cfg["metadados"]
        corpo_desc = descricao_unica if descricao_unica else titulo
        rodape = meta_cfg.get("descricao_rodape", "").strip()
        descricao = f"{corpo_desc}\n\n{rodape}".strip()
        tags = list(meta_cfg.get("tags_base", []))

        if dry_run:
            print(f"[DRY-RUN] Vídeo v3 gerado em {saida_final}. Upload no YouTube ignorado.")
            return

        yt_id = fazer_upload_youtube(
            caminho_arquivo=saida_final,
            titulo=titulo,
            descricao=descricao,
            tags=tags,
            eh_short=info_video["eh_short"],
            cfg=cfg,
            caminho_thumb=caminho_thumb,
        )

        clipes_ids = [f"{c['fonte']}_{c['id']}" for c in clipes]
        if yt_id:
            if clipes_broll:
                registrar_clipes_usados(clipes_broll)
            if nome_roteiro:
                registrar_roteiro_usado(nome_roteiro)
            registrar_upload(
                producao_id=producao_id,
                formato=formato,
                titulo=titulo,
                status="postado",
                youtube_id=yt_id,
                clipes_ids=clipes_ids,
            )
        else:
            registrar_upload(
                producao_id=producao_id,
                formato=formato,
                titulo=titulo,
                status="erro_upload",
                clipes_ids=clipes_ids,
            )

    finally:
        if not dry_run:
            limpar_pasta_temp()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agente autônomo v3 Infográfico Noir — Subsolo Financeiro")
    parser.add_argument("--modo", choices=["auto", "longo", "short"], default="auto")
    parser.add_argument("--dry-run", action="store_true", help="Gera o vídeo local sem subir ao YouTube")
    args = parser.parse_args()
    executar_agente(modo=args.modo, dry_run=args.dry_run)
