# Pipeline: Otsu + GrabCut -> Morfologia -> Watershed -> Filtro + Hough -> Recortes 128x128
from pathlib import Path
import cv2
import numpy as np
from skimage.segmentation import watershed

K = 7
TAMANHO_RECORTE = 128
CIRC_MIN = 0.50         # circularidade minima para aceitar como moeda
CIRC_SUSPEITA = 0.75    # abaixo disso, usa o Hough para conferir
FRACAO_SEMENTE = 0.50   # define o centro das moedas no watershed
FRACAO_VAZAMENTO = 0.25 # se a mascara passar de 25% da foto, provavelmente vazou
LADO_GRABCUT = 600
ITER_GRABCUT = 5

# Rotulos = valor em centavos (nome da pasta de treino sem zeros a esquerda).
VALOR_POR_ROTULO = {"1": 0.01, "5": 0.05, "10": 0.10, "25": 0.25, "50": 0.50, "100": 1.00}

def criar_kernel(tamanho=K):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (tamanho, tamanho))

def calcular_circularidade(area, perimetro):
    if perimetro <= 0:
        return 0.0
    return float(4 * np.pi * area / (perimetro * perimetro))

def pegar_maior_contorno(mascara_blob):
    contornos, _ = cv2.findContours(mascara_blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contornos:
        return None
    return max(contornos, key=cv2.contourArea)

# Inverte a mascara se as bordas da imagem estiverem brancas (fundo claro)
def corrigir_fundo(mascara):
    borda = np.concatenate([mascara[0, :], mascara[-1, :], mascara[:, 0], mascara[:, -1]])
    if np.mean(borda) > 127:
        return cv2.bitwise_not(mascara)
    return mascara

# Preenche buracos internos e remove regioes gigantes (> 35% da foto)
def preencher_buracos(mascara):
    alt, lar = mascara.shape
    binaria = (mascara > 127).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
    
    saida = np.zeros_like(mascara)
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] > 0.35 * alt * lar:
            continue
            
        blob = (labels == i).astype(np.uint8) * 255
        contorno = pegar_maior_contorno(blob)
        if contorno is not None:
            cv2.drawContours(saida, [contorno], -1, 255, thickness=-1)
    return saida

# Aplica Otsu (no cinza ou na saturacao) com limpeza morfologica
def aplicar_otsu(imagem, usar_saturacao=False, fechamento=2, abertura=1):
    if usar_saturacao:
        canal = cv2.cvtColor(imagem, cv2.COLOR_BGR2HSV)[:, :, 1]
    else:
        canal = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
        
    canal = cv2.medianBlur(canal, K)
    _, mascara = cv2.threshold(canal, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mascara = corrigir_fundo(mascara)
    
    kernel = criar_kernel()
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, kernel, iterations=fechamento)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, kernel, iterations=abertura)
    return preencher_buracos(mascara)

# Refina a mascara usando GrabCut numa versao menor da imagem para ficar mais rapido
def aplicar_grabcut(imagem, semente):
    cv2.setRNGSeed(0) # fixa a semente para o resultado nao mudar toda vez
    alt, lar = imagem.shape[:2]
    escala = min(1.0, LADO_GRABCUT / max(alt, lar))
    
    nova_lar, nova_alt = int(lar * escala), int(alt * escala)
    img_pequena = cv2.resize(imagem, (nova_lar, nova_alt), interpolation=cv2.INTER_AREA)
    sem_pequena = cv2.resize(semente, (nova_lar, nova_alt), interpolation=cv2.INTER_NEAREST)
    
    if cv2.countNonZero(sem_pequena) == 0:
        return np.zeros((alt, lar), np.uint8)
        
    # Monta a mascara inicial do GrabCut (fundo, provavel moeda, certeza moeda)
    rotulos = np.full(sem_pequena.shape, cv2.GC_PR_BGD, np.uint8)
    dilatada = cv2.dilate(sem_pequena, criar_kernel(5), iterations=2)
    erodida = cv2.erode(sem_pequena, criar_kernel(5), iterations=2)
    
    rotulos[dilatada > 127] = cv2.GC_PR_FGD
    rotulos[erodida > 127] = cv2.GC_FGD
    
    # Marca as bordas da foto como fundo garantido
    b = max(3, int(0.02 * min(sem_pequena.shape)))
    rotulos[:b, :] = cv2.GC_BGD
    rotulos[-b:, :] = cv2.GC_BGD
    rotulos[:, :b] = cv2.GC_BGD
    rotulos[:, -b:] = cv2.GC_BGD
    
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    
    try:
        cv2.grabCut(img_pequena, rotulos, None, bgd_model, fgd_model, ITER_GRABCUT, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return np.zeros((alt, lar), np.uint8)
        
    # Pega o que o GrabCut marcou como objeto e volta para o tamanho original
    mascara_gc = np.where((rotulos == cv2.GC_FGD) | (rotulos == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    mascara_gc = cv2.resize(mascara_gc, (lar, alt), interpolation=cv2.INTER_LINEAR)
    mascara_gc = (mascara_gc > 127).astype(np.uint8) * 255
    
    mascara_gc = cv2.morphologyEx(mascara_gc, cv2.MORPH_OPEN, criar_kernel(), iterations=1)
    return preencher_buracos(mascara_gc)

# Junta o Otsu de cinza com o de saturacao e passa no GrabCut
def mascara_moedas(imagem):
    masc_cinza = aplicar_otsu(imagem, usar_saturacao=False, fechamento=2, abertura=1)
    masc_sat = aplicar_otsu(imagem, usar_saturacao=True, fechamento=3, abertura=2)

    juntas = cv2.bitwise_or(masc_cinza, masc_sat)
    mascara = aplicar_grabcut(imagem, juntas)

    # Se a mascara cobrir mais de 25% da foto, tenta de novo so com a escala de cinza
    if np.mean(mascara > 127) > FRACAO_VAZAMENTO:
        mascara = aplicar_grabcut(imagem, masc_cinza)
        # Se ainda vazou, o Otsu cinza muitas vezes ja tem as moedas limpas
        if np.mean(mascara > 127) > FRACAO_VAZAMENTO:
            mascara = masc_cinza

    # Se o GrabCut apagou quase tudo, cai no Otsu cinza so se ele tiver
    # componentes com raio minimo (evita mancha do piso virar falso positivo)
    if np.mean(mascara > 127) < 0.005 and np.mean(masc_cinza > 127) >= 0.005:
        raio_c = estimar_raio(masc_cinza)
        if raio_c >= 0.025 * min(imagem.shape[:2]):
            mascara = masc_cinza
    return mascara

# Estima o raio medio das moedas usando a transformada de distancia
def estimar_raio(mascara):
    binaria = (mascara > 127).astype(np.uint8)
    dist = cv2.distanceTransform(binaria, cv2.DIST_L2, 5)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binaria, 8)
    
    raios_bons = []
    todos_raios = []
    
    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        if area < 0.0015 * binaria.size:
            continue
            
        r = float(dist[labels == i].max())
        todos_raios.append(r)
        
        blob = (labels == i).astype(np.uint8) * 255
        cnt = pegar_maior_contorno(blob)
        if cnt is not None:
            circ = calcular_circularidade(area, cv2.arcLength(cnt, True))
            if circ >= 0.70 and area <= 0.20 * binaria.size:
                raios_bons.append(r)
                
    if raios_bons:
        return float(np.median(raios_bons))
    if todos_raios:
        return float(np.median(todos_raios))
    return 0.0

# Separa moedas que estao encostadas usando Watershed
def separar_watershed(mascara, raio):
    binaria = (mascara > 127).astype(np.uint8)
    if raio <= 2 or not np.any(binaria):
        return np.ones(mascara.shape, np.int32)
        
    dist = cv2.distanceTransform(binaria, cv2.DIST_L2, 5)
    sementes_bin = (dist >= FRACAO_SEMENTE * raio).astype(np.uint8)
    num_sementes, sementes = cv2.connectedComponents(sementes_bin)
    
    if num_sementes <= 1:
        return np.ones(mascara.shape, np.int32)
        
    rotulos = watershed(-dist, markers=sementes, mask=binaria.astype(bool))
    
    # Fundo fica como 1, moedas ficam como 2, 3, 4...
    marcadores = np.ones(mascara.shape, np.int32)
    marcadores[rotulos > 0] = rotulos[rotulos > 0] + 1
    return marcadores

# Detecta circulos com Hough apenas dentro da mascara
def buscar_circulos_hough(cinza, mascara, raio):
    if raio < 5:
        return []
        
    borrada = cv2.GaussianBlur(cinza, (9, 9), 2)
    achados = cv2.HoughCircles(
        borrada, cv2.HOUGH_GRADIENT, dp=1.2,
        minDist=max(10, int(1.2 * raio)),
        param1=100, param2=30,
        minRadius=max(5, int(0.6 * raio)),
        maxRadius=int(1.5 * raio) + 1
    )
    
    if achados is None:
        return []
        
    alt, lar = mascara.shape
    aceitos = []
    for x, y, r in achados[0]:
        xi, yi = int(round(x)), int(round(y))
        if 0 <= yi < alt and 0 <= xi < lar and mascara[yi, xi] > 127:
            aceitos.append((float(x), float(y), float(r)))
            
    # Remove circulos muito sobrepostos mantendo o maior
    aceitos.sort(key=lambda c: c[2], reverse=True)
    filtrados = []
    for x, y, r in aceitos:
        sobrepoe = False
        for x2, y2, r2 in filtrados:
            if np.hypot(x - x2, y - y2) < 0.6 * (r + r2):
                sobrepoe = True
                break
        if not sobrepoe:
            filtrados.append((x, y, r))
            
    return filtrados

# Revisa regioes que nao ficaram muito redondas usando os circulos do Hough
def revisar_com_hough(marcadores, circulos):
    regioes = []
    rejeitadas = 0
    
    for rot in np.unique(marcadores):
        if rot < 2:
            continue
            
        blob = (marcadores == rot).astype(np.uint8) * 255
        area = float(cv2.countNonZero(blob))
        cnt = pegar_maior_contorno(blob)
        
        if cnt is None or area < 1:
            rejeitadas += 1
            continue
            
        circ = calcular_circularidade(area, float(cv2.arcLength(cnt, True)))
        if circ >= CIRC_SUSPEITA:
            regioes.append(blob)
            continue
            
        # Verifica quantos circulos do Hough caem dentro dessa regiao
        alt, lar = blob.shape
        centros_dentro = []
        for x, y, _ in circulos:
            xi, yi = int(round(x)), int(round(y))
            if 0 <= yi < alt and 0 <= xi < lar and blob[yi, xi] > 127:
                centros_dentro.append((x, y))
                
        if len(centros_dentro) == 0:
            rejeitadas += 1
        elif len(centros_dentro) == 1:
            regioes.append(blob)
        else:
            # Se tiver 2 ou mais circulos, divide a regiao pelo centro mais proximo
            ys, xs = np.nonzero(blob)
            distancias = [(xs - cx) ** 2 + (ys - cy) ** 2 for cx, cy in centros_dentro]
            dono = np.argmin(distancias, axis=0)
            
            for k in range(len(centros_dentro)):
                parte = np.zeros_like(blob)
                parte[ys[dono == k], xs[dono == k]] = 255
                regioes.append(parte)
                
    return regioes, rejeitadas

# Faz um recorte quadrado da moeda com fundo preto para passar na CNN
def fazer_recorte(imagem, blob, cx, cy, raio, tamanho):
    lado = int(max(8, 2 * raio * 1.15))
    x0 = int(round(cx - lado / 2))
    y0 = int(round(cy - lado / 2))
    alt, lar = imagem.shape[:2]
    
    recorte = np.zeros((lado, lado, 3), np.uint8)
    xs0, ys0 = max(0, x0), max(0, y0)
    xs1, ys1 = min(lar, x0 + lado), min(alt, y0 + lado)
    
    if xs1 > xs0 and ys1 > ys0:
        pedaco = imagem[ys0:ys1, xs0:xs1].copy()
        circ = np.zeros(blob.shape, np.uint8)
        cv2.circle(circ, (int(round(cx)), int(round(cy))), int(round(1.05 * raio)), 255, -1)
        usar = (blob > 127) & (circ > 127)
        pedaco[~usar[ys0:ys1, xs0:xs1]] = 0
        recorte[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = pedaco
        
    return cv2.resize(recorte, (tamanho, tamanho), interpolation=cv2.INTER_AREA)

# Funcao principal que roda todo o pipeline e retorna as moedas encontradas
def detectar_moedas(imagem, tamanho_recorte=TAMANHO_RECORTE):
    if imagem is None or imagem.size == 0:
        raise ValueError("Imagem vazia ou nao lida.")
        
    mascara = mascara_moedas(imagem)
    raio = estimar_raio(mascara)
    marcadores = separar_watershed(mascara, raio)
    
    cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    masc_watershed = (marcadores >= 2).astype(np.uint8) * 255
    circulos = buscar_circulos_hough(cinza, masc_watershed, raio)
    
    regioes, rejeitadas = revisar_com_hough(marcadores, circulos)
    area_esperada = np.pi * (raio ** 2)
    
    moedas = []
    mascara_final = np.zeros(imagem.shape[:2], np.uint8)
    
    for blob in regioes:
        area = float(cv2.countNonZero(blob))
        cnt = pegar_maior_contorno(blob)
        
        if cnt is None or area < 0.35 * area_esperada or area > 2.6 * area_esperada:
            rejeitadas += 1
            continue
            
        peri = float(cv2.arcLength(cnt, True))
        circ = calcular_circularidade(area, peri)
        mom = cv2.moments(blob, binaryImage=True)
        
        if circ < CIRC_MIN or mom["m00"] == 0:
            rejeitadas += 1
            continue
            
        cx = mom["m10"] / mom["m00"]
        cy = mom["m01"] / mom["m00"]
        r = float(np.sqrt(area / np.pi))
        recorte = fazer_recorte(imagem, blob, cx, cy, r, tamanho_recorte)
        
        moedas.append({
            "cx": cx, "cy": cy, "raio": r,
            "recorte": recorte, "rotulo": None, "valor": None
        })
        mascara_final[blob > 127] = 255
        
    # Ordena as moedas de cima para baixo, da esquerda para a direita
    faixa = max(20.0, raio)
    moedas.sort(key=lambda m: (int(m["cy"] // faixa), m["cx"]))
    for i, moeda in enumerate(moedas, start=1):
        moeda["id"] = i
        
    info = {
        "contagem": len(moedas),
        "raio_tipico_px": round(raio, 1),
        "rejeitadas": rejeitadas
    }
    return moedas, mascara_final, info

# Classificacao (CNN)
_CLF = None

def carregar_classificador(pasta_modelo, limiar=0.80):
    """Carrega o modelo uma unica vez. Sem chamar isto, classificar() devolve None."""
    global _CLF
    from classificador import Classificador
    _CLF = Classificador(pasta_modelo, limiar)

def classificar(recortes):
    """recortes: lista de imagens BGR 128x128. Devolve lista de rotulos (str) ou None se incerto."""
    rotulos, _ = classificar_com_confianca(recortes)
    return rotulos

def classificar_com_confianca(recortes):
    if _CLF is None or not recortes:
        return [None] * len(recortes), [None] * len(recortes)
    return _CLF.prever(recortes)

def aplicar_classificacao(moedas):
    rotulos, confs = classificar_com_confianca([m["recorte"] for m in moedas])
    palpites = _CLF.palpites if _CLF is not None and moedas else [None] * len(moedas)
    for moeda, rotulo, conf, palpite in zip(moedas, rotulos, confs, palpites):
        moeda["palpite"] = palpite
        moeda["rotulo"] = rotulo
        moeda["confianca"] = conf
        moeda["valor"] = VALOR_POR_ROTULO.get(str(rotulo)) if rotulo is not None else None
    return moedas

# Soma o total em reais se todas as moedas tiverem valor identificado
def somar_valores(moedas):
    if not moedas:
        return 0.0
    total = 0.0
    for m in moedas:
        if m["valor"] is None:
            return None
        total += m["valor"]
    return total

# Soma so as moedas com valor e informa quantas ficaram incertas
def somar_parcial(moedas):
    conhecidas = [m["valor"] for m in moedas if m["valor"] is not None]
    return sum(conhecidas), len(moedas) - len(conhecidas)

# Desenha os circulos e os numeros das moedas na foto original
def escrever(vis, texto, pos, escala, cor, esp):
    # Texto com contorno preto para ler em qualquer fundo
    cv2.putText(vis, texto, pos, cv2.FONT_HERSHEY_SIMPLEX, escala, (0, 0, 0), esp + 3, cv2.LINE_AA)
    cv2.putText(vis, texto, pos, cv2.FONT_HERSHEY_SIMPLEX, escala, cor, esp, cv2.LINE_AA)

def nome_valor(rotulo):
    valor = VALOR_POR_ROTULO.get(str(rotulo))
    if valor is None:
        return str(rotulo)
    return "R$1" if valor == 1.0 else f"{int(round(valor * 100))}c"

# Desenha cada moeda com o que a CNN achou: verde = aceito, vermelho = incerto
def desenhar_anotada(imagem, moedas):
    vis = imagem.copy()
    escala = max(0.6, min(vis.shape[:2]) / 900)
    esp = max(2, int(round(escala * 2)))
    for m in moedas:
        centro = (int(round(m["cx"])), int(round(m["cy"])))
        raio = max(1, int(round(m["raio"])))
        conf = m.get("confianca")
        if m["rotulo"] is not None:
            cor = (0, 220, 0)
            texto = f"{nome_valor(m['rotulo'])} ({conf:.2f})"
        else:
            cor = (0, 0, 255)
            if m.get("palpite") is None:
                texto = "?"
            else:
                texto = f"{nome_valor(m['palpite'])}? ({conf:.2f})"
        cv2.circle(vis, centro, raio, cor, esp)
        (lt, at), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, escala, esp)
        escrever(vis, texto, (centro[0] - lt // 2, centro[1] - raio - 10), escala, cor, esp)

    total, incertas = somar_parcial(moedas)
    titulo = f"{len(moedas)} moedas | total R$ {total:.2f}".replace(".", ",")
    if incertas:
        titulo += f" | {incertas} incerta(s)"
    escrever(vis, titulo, (16, int(45 * escala)), escala * 1.2, (255, 255, 255), esp)
    return vis

# Salva a mascara, a foto anotada e os recortes 128x128
def salvar_saidas(pasta, nome_base, imagem, mascara, moedas):
    destino = Path(pasta) / nome_base
    (destino / "recortes").mkdir(parents=True, exist_ok=True)
    
    cv2.imwrite(str(destino / "mascara.png"), mascara)
    cv2.imwrite(str(destino / "anotada.png"), desenhar_anotada(imagem, moedas))
    
    for m in moedas:
        caminho = destino / "recortes" / f"moeda_{m['id']:02d}.png"
        cv2.imwrite(str(caminho), m["recorte"])
        
    return destino
