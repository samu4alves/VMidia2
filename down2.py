import os
import sys
from yt_dlp import YoutubeDL


def coletar_links():
    """Coleta e valida links do usuário."""
    links = []
    print("Cole os links abaixo (pressione Enter vazio para iniciar o download):")
    while True: 
        url = input(">> ").strip()
        if not url:
            break
        if not url.startswith("http"):
            print("⚠️  Link inválido, ignorado.")
            continue
        links.append(url)
    return links


def escolher_opcao():
    """Pergunta se quer baixar vídeo ou áudio."""
    while True:
        opcao = input("\nVocê quer baixar [v]ídeo ou [a]údio? ").lower()
        if opcao in ["v", "a"]:
            return opcao
        print("Opção inválida. Digite 'v' ou 'a'.")


def escolher_resolucao():
    """Pergunta a resolução desejada para vídeo."""
    opcoes = {"1": 1080, "2": 720, "3": 480, "4": 9999}
    while True:
        print("\nResolução:")
        print("  [1] 1080p")
        print("  [2] 720p")
        print("  [3] 480p")
        print("  [4] Melhor disponível")
        escolha = input(">> ").strip()
        if escolha in opcoes:
            return opcoes[escolha]
        print("Opção inválida.")


def escolher_codec_audio():
    """Pergunta o formato de áudio desejado."""
    opcoes = {"1": "mp3", "2": "m4a", "3": "opus"}
    while True:
        print("\nFormato de áudio:")
        print("  [1] mp3  (compatível com tudo)")
        print("  [2] m4a  (boa qualidade, menor tamanho)")
        print("  [3] opus (melhor qualidade por tamanho)")
        escolha = input(">> ").strip()
        if escolha in opcoes:
            return opcoes[escolha]
        print("Opção inválida.")


def progresso(d):
    """Exibe progresso de download de forma limpa."""
    if d["status"] == "downloading":
        pct = d.get("_percent_str", "?%").strip()
        vel = d.get("_speed_str", "?").strip()
        eta = d.get("_eta_str", "?").strip()
        print(f"\r  ⬇️  {pct}  |  {vel}  |  ETA: {eta}   ", end="", flush=True)
    elif d["status"] == "finished":
        print(f"\r  ✅ Arquivo baixado: {os.path.basename(d['filename']):<50}")


def obter_config(tipo):
    """Gera a configuração baseada no tipo (audio/video)."""
    pasta_base = "~/Vídeos" if tipo == "v" else "~/Música"
    caminho = os.path.expanduser(
        f"{pasta_base}/%(playlist_title&|Avulsos)s/%(title)s.%(ext)s"
    )
    arquivo_historico = os.path.expanduser("~/.vmedia_historico.txt")

    ydl_opts = {
        "outtmpl": caminho,
        "noplaylist": False,
        "ignoreerrors": True,
        "quiet": True,
        "no_warnings": True,
        "retries": 10,
        "fragment_retries": 10,
        "download_archive": arquivo_historico,
        "progress_hooks": [progresso],
        # Se continuar dando erro 403, descomente:
        # "cookiesfrombrowser": ("firefox",),
    }

    if tipo == "v":
        resolucao = escolher_resolucao()
        ydl_opts.update(
            {
                "format": f"bestvideo[height<={resolucao}]+bestaudio/best",
                "merge_output_format": "mp4",
            }
        )
    else:
        codec = escolher_codec_audio()
        ydl_opts.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": codec,
                        "preferredquality": "192",
                    }
                ],
            }
        )

    return ydl_opts


if __name__ == "__main__":
    print("=" * 40)
    print("  VMídia Downloader (Clay's Edition)")
    print("=" * 40)

    links = coletar_links()
    if not links:
        print("Nenhum link informado. Saindo...")
        sys.exit()

    opcao = escolher_opcao()
    opts = obter_config(opcao)

    print(f"\nBaixando {len(links)} link(s)... Aguarde.\n")

    try:
        with YoutubeDL(opts) as ydl:
            ydl.download(links)
        print("\n✅ Todos os downloads concluídos!")
    except Exception as e:
        print(f"\n❌ Erro crítico: {e}")
        print("Dica: Tente rodar 'pip install -U yt-dlp'")
