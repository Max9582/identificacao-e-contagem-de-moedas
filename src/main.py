import argparse
import sys
from pathlib import Path
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moedas

EXTENSOES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

def processar_imagem(caminho, pasta_saida, tamanho_recorte):
    imagem = cv2.imread(str(caminho))
    if imagem is None:
        print(f"Erro: nao foi possivel abrir {caminho}")
        return

    detectadas, mascara, _ = moedas.detectar_moedas(imagem, tamanho_recorte=tamanho_recorte)
    detectadas = moedas.aplicar_classificacao(detectadas)
    total, incertas = moedas.somar_parcial(detectadas)

    destino = moedas.salvar_saidas(pasta_saida, caminho.stem, imagem, mascara, detectadas)

    print(f"{caminho.name}: {len(detectadas)} moeda(s)")
    for m in detectadas:
        conf = "-" if m["confianca"] is None else f"{m['confianca']:.2f}"
        print(f"  moeda {m['id']:02d}: rotulo={m['rotulo']} conf={conf} valor={m['valor']}")
    if incertas == len(detectadas):
        print("  Valor total: indisponivel (sem modelo ou todas abaixo do limiar)")
    else:
        aviso = f" (parcial: {incertas} moeda(s) incerta(s), revisar)" if incertas else ""
        print(f"  Valor total: R$ {total:.2f}{aviso}")
    print(f"  Saidas salvas em: {destino}")

def listar_imagens(pasta):
    imagens = []
    for arquivo in sorted(pasta.iterdir()):
        if arquivo.is_file() and arquivo.suffix.lower() in EXTENSOES:
            imagens.append(arquivo)
    return imagens

def main():
    parser = argparse.ArgumentParser(description="Detecta moedas e gera recortes para a CNN.")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--entrada", type=Path, help="Caminho de uma imagem.")
    grupo.add_argument("--lote", type=Path, help="Pasta com varias imagens.")
    parser.add_argument("--saida", type=Path, default=Path("out"), help="Pasta de saida (padrao: out).")
    parser.add_argument("--modelo", type=Path, default=None, help="Pasta com modelo.keras e classes.json.")
    parser.add_argument("--limiar", type=float, default=0.80, help="Confianca minima para aceitar o rotulo.")
    parser.add_argument("--tamanho-recorte", type=int, default=moedas.TAMANHO_RECORTE,
                        help="Tamanho do recorte quadrado (padrao: 128).")
    args = parser.parse_args()

    args.saida.mkdir(parents=True, exist_ok=True)
    if args.modelo is not None:
        moedas.carregar_classificador(args.modelo, args.limiar)

    if args.entrada is not None:
        processar_imagem(args.entrada, args.saida, args.tamanho_recorte)
    else:
        imagens = listar_imagens(args.lote)
        if not imagens:
            print(f"Nenhuma imagem encontrada em {args.lote}")
            return
        for caminho in imagens:
            processar_imagem(caminho, args.saida, args.tamanho_recorte)

if __name__ == "__main__":
    main()
