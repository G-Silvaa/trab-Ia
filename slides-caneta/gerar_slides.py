"""Gera os slides no estilo caneta/tablet. Uso: python gerar_slides.py Caveat.ttf [url_simulador url_foto_original url_foto_16_cores]"""
import json, math, random, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

random.seed(7)
OUT = Path(__file__).parent / "project"
IMG = sys.argv[2] if len(sys.argv) > 2 else "simulador.png"
FOTO1, FOTO2 = sys.argv[3:5] if len(sys.argv) > 4 else ("foto_original.png", "foto_16_cores.png")
font = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": 600})
GS, CMAP, UPM = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
INK, AZ, VM, VD = "#1F2A44", "#2456C9", "#C8322B", "#2E7D32"
COR = [AZ, VM, VD]
P = [(2,10),(2,5),(8,4),(5,8),(7,5),(6,4),(1,2),(4,9)]
C = [P[0], P[3], P[6]]

def larg(t, s): return sum(GS[CMAP[ord(c)]].width for c in t) * s / UPM
def txt(x, y, t, s, cor=INK, anc="start"):
    """Texto manuscrito convertido em contorno (nao depende da fonte instalada)."""
    if anc == "middle": x -= larg(t, s) / 2
    if anc == "end": x -= larg(t, s)
    k, d = s / UPM, ""
    for c in t:
        g = GS[CMAP[ord(c)]]; pen = SVGPathPen(GS, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y + random.uniform(-.02, .02) * s))); d += pen.getCommands(); x += g.width * k
    return f'<path fill="{cor}" d="{d}"/>'
def curva(pts, cor, w, extra=""):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for a, b in zip(pts[1:-1], pts[2:]): d += f"Q{a[0]:.1f} {a[1]:.1f} {(a[0]+b[0])/2:.1f} {(a[1]+b[1])/2:.1f}"
    d += f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
def risco(x1, y1, x2, y2, cor=INK, w=4, t=1.6):
    n = max(3, int(math.hypot(x2-x1, y2-y1) / 45))
    return curva([(x1+(x2-x1)*i/n+random.uniform(-t,t), y1+(y2-y1)*i/n+random.uniform(-t,t)) for i in range(n+1)], cor, w)
def volta(cx, cy, rx, ry, cor, w=4):
    a0 = random.uniform(-2.4, -1.8)
    return curva([(cx+rx*(1+.05*math.sin(i*.9)+i*.003)*math.cos(a0+i*.36), cy+ry*(1+.05*math.cos(i*.7)+i*.003)*math.sin(a0+i*.36)) for i in range(20)], cor, w)
def bola(x, y, r=9, cor=INK): return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{cor}"/>'
def xis(x, y, cor, r=17): return risco(x-r, y-r, x+r, y+r, cor, 8, 1) + risco(x+r, y-r, x-r, y+r, cor, 8, 1)
def svg(w, h, corpo, rot, est=""): return f'<svg aria-label="{rot}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;width:{w}px;height:{h}px;{est}">{corpo}</svg>'

grade = "".join(f"M{x} 0V1080" for x in range(40, 1920, 40)) + "".join(f"M0 {y}H1920" for y in range(40, 1080, 40))
PAPEL = svg(1920, 1080, f'<path d="{grade}" stroke="#DCE8F4" stroke-width="2" fill="none"/>', "Papel quadriculado", "left:0;top:0")
def slide(i, corpo, nota):
    assert all(len(v.split("</svg>")[0].encode()) < 51500 for v in corpo.split("<svg")[1:]), f"{i}: SVG acima do limite de 52 KB"
    (OUT / "slides" / f"{i}.html").write_text(f'<section id="{i}">\n{PAPEL}\n{corpo}\n<aside>{nota}</aside>\n</section>\n')
def titulo(t): return f'<h2 style="position:absolute;left:128px;top:104px;width:1660px">{t}</h2>'

# 1 capa
g = ""
for (cx, cy), cor in zip([(190,200),(520,230),(330,540)], COR):
    for k in range(9):
        a, r = k*.7+random.uniform(-.2,.2), random.uniform(58, 112)
        g += bola(cx+r*math.cos(a), cy+r*.85*math.sin(a), 11, cor)
    g += xis(cx, cy, cor, 22) + volta(cx, cy, 150, 130, cor, 5)
slide("capa", f'''<div style="position:absolute;left:128px;top:300px;width:900px;display:flex;flex-direction:column;gap:28px">
<p class="peq">Inteligência Artificial · Prof. Amauri</p>
<h1>K-Médias</h1>
<p class="sub">Agrupamento não supervisionado</p>
<p class="corpo">José Genilton · Aglis Silva</p>
<p class="peq">18 de dezembro de 2026</p>
</div>
{svg(700, 720, g, "Desenho à caneta: três grupos de pontos, azul, vermelho e verde, cada um circulado e com um X no centroide", "left:1090px;top:180px")}''',
"Olá, pessoal! Nosso tema é o K-Médias, ou K-Means: um algoritmo que junta dados parecidos em K grupos sem que ninguém diga antes qual é o grupo de cada um.")

# 2 site
slide("simulador", f'''{titulo("Vendo o K-Médias funcionar")}
<img src="{IMG}" alt="Tela do simulador com 8 pontos separados em 3 clusters, cada um ligado ao seu centroide" width="1174" height="660" style="position:absolute;left:128px;top:228px;width:1174px;height:660px;object-fit:contain;border:3px solid {INK}">
<div style="position:absolute;left:1362px;top:228px;width:430px;display:flex;flex-direction:column;gap:30px">
<p class="sub" style="color:{AZ}">1. Os pontos</p>
<p class="sub" style="color:{VM}">2. Cada um vai para o centroide mais perto</p>
<p class="sub" style="color:{VD}">3. O centroide anda para a média</p>
<p class="sub">4. Repete até parar</p>
</div>
<p class="corpo" style="position:absolute;left:128px;top:912px;width:1660px">Acesse: <a href="https://trab-ia-site.vercel.app/" style="color:{AZ};font-weight:700">trab-ia-site.vercel.app</a></p>''',
"Abrir o simulador e ir clicando em Passo. Usar 8 pontos, 3 clusters e Centros iniciais em Pontos sorteados. Depois digitar 60 pontos para mostrar que funciona igual com mais dados.")

# 3 plano
W, H, ox, oy, u = 1120, 760, 70, 700, 60
X, Y = lambda v: ox+v*u*1.45, lambda v: oy-v*u
g = risco(ox, oy+8, ox, 14) + risco(ox-12, 32, ox, 12) + risco(ox+12, 32, ox, 12)
g += risco(ox-8, oy, 1010, oy) + risco(992, oy-12, 1012, oy) + risco(992, oy+12, 1012, oy) + txt(1030, oy+12, "x", 46) + txt(24, 40, "y", 46)
for v in range(1, 11):
    g += risco(X(v), oy-7, X(v), oy+7, w=3, t=.5) + txt(X(v), oy+44, str(v), 36, anc="middle")
    g += risco(ox-7, Y(v), ox+7, Y(v), w=3, t=.5) + txt(ox-16, Y(v)+11, str(v), 36, anc="end")
eixos, pontos, cents = g, "", ""
for i, (x, y) in enumerate(P):
    if (x, y) in C:
        k = C.index((x, y)); cents += xis(X(x), Y(y), COR[k]) + volta(X(x), Y(y), 34, 30, COR[k]) + txt(X(x)+46, Y(y)+12, f"C{k+1} ({x}, {y})", 46, COR[k])
    else:
        pontos += bola(X(x), Y(y)) + (txt(X(x)-8, Y(y)+42, f"P{i+1} ({x}, {y})", 36, anc="middle") if i == 5 else txt(X(x)+18, Y(y)+10, f"P{i+1} ({x}, {y})", 36))
lado = "".join(f'<p class="sub" style="color:{COR[k]}">C{k+1} = ({x}, {y})</p>\n' for k, (x, y) in enumerate(C))
slide("plano", f'''{titulo("8 pontos e 3 centroides")}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, pontos, "Pontos P2 (2, 5), P3 (8, 4), P5 (7, 5), P6 (6, 4) e P8 (4, 9)", "left:128px;top:208px")}
{svg(W, H, cents, "Centroides C1 em (2, 10), C2 em (5, 8) e C3 em (1, 2), marcados com X", "left:128px;top:208px")}
<div style="position:absolute;left:1340px;top:290px;width:452px;display:flex;flex-direction:column;gap:24px">
<h3>Centroides sorteados</h3>
{lado}<p class="corpo" style="padding-top:24px">Sorteamos 3 dos 8 pontos para começar: P1, P4 e P7.</p>
</div>''',
"Temos 8 pontos, cada um com x e y. Como K é 3, sorteamos 3 desses pontos para serem os centroides iniciais: P1 virou C1, P4 virou C2 e P7 virou C3. Agora precisamos saber de qual centroide cada ponto está mais perto.")

# 4 formulas de distancia
def escrita(partes, s, w, h, rot, est, raiz=False):
    """Escreve uma formula; "_2" vira indice e "^2" vira expoente."""
    b, x, g = h*.68, 4, ""
    for t in partes:
        if t == "RAIZ": ini = x; x += s*.5; continue
        sz, dy, esp = (s*.54, s*.18, s*.06) if t[0] == "_" else (s*.54, -s*.44, s*.08) if t[0] == "^" else (s, 0, s*(.16 if t in "=+-" else .04))
        t = t.lstrip("_^")
        if t in "=+-": x += s*.1
        if t == "|": g += risco(x+s*.08, b-s*.62, x+s*.08, b+s*.16, w=s*.045, t=.6); x += s*.2; continue
        g += txt(x, b, t, sz) if not dy else txt(x, b+dy, t, sz); x += larg(t, sz) + esp
    if raiz: g += curva([(ini,b-s*.18),(ini+s*.12,b-s*.26),(ini+s*.14,b-s*.24),(ini+s*.27,b+s*.2),(ini+s*.28,b+s*.2),(ini+s*.45,b-s*.8),(ini+s*.47,b-s*.82),(ini+s*3,b-s*.84),(x-s,b-s*.82),(x,b-s*.84)], INK, s*.05)
    assert x <= w, (rot, x, w)
    return svg(w, h, g, rot, est)
def dif(v): return [v, "_2", "-", v, "_1"]
eu = ["d", "=", "RAIZ", "(", *dif("x"), ")", "^2", "+", "(", *dif("y"), ")", "^2"]
ma = ["d", "=", "|", *dif("x"), "|", "+", "|", *dif("y"), "|"]
ch = ["d", "=", "max(", "|", *dif("x"), "|", ",", "|", *dif("y"), "|", ")"]
def mini(tipo, cor):
    a, b = (150, 40), (330, 280)   # C2 em cima a esquerda, P3 embaixo a direita
    q = (a[0], b[1]); fraco = "#9AA5B8"
    g = ""
    if tipo == 0: g += risco(*a, *b, cor, 7)
    if tipo: g += risco(*a, *q, cor, 7) + txt(116, 175, "4", 50, cor, "middle")
    if tipo: g += risco(*q, *b, cor if tipo == 1 else fraco, 7 if tipo == 1 else 4) + txt(240, 322, "3", 50, cor if tipo == 1 else fraco, "middle")
    return g + xis(*a, VM, 14) + bola(*b, 12) + txt(176, 50, "C2", 46, VM) + txt(352, 292, "P3", 46)
col = ""
for i, (nome, partes, rot, resumo, conta, cor) in enumerate([
    ("Euclidiana", eu, "d é a raiz de x2 menos x1 ao quadrado mais y2 menos y1 ao quadrado", "Linha reta", "√(3² + 4²) = √25 = <b>5</b>", VD),
    ("Manhattan", ma, "d é o módulo de x2 menos x1 mais o módulo de y2 menos y1", "Anda como em quarteirões", "3 + 4 = <b>7</b>", INK),
    ("Chebyshev", ch, "d é o maior entre o módulo de x2 menos x1 e o módulo de y2 menos y1", "Só conta o maior lado", "max(3, 4) = <b>4</b>", INK)]):
    x = 152 + i*560; cx = f"position:absolute;left:{x}px;width:500px"
    col += f'''<h3 style="{cx};top:236px;color:{cor}">{nome}</h3>
<p class="corpo" style="{cx};top:302px">{resumo}</p>
{svg(500, 330, mini(i, cor), f"Desenho do caminho entre C2 e P3 na distância {nome}", f"left:{x}px;top:364px")}
{escrita(partes, 56, 500, 100, rot, f"left:{x}px;top:692px", raiz=i == 0)}
<p class="sub" style="{cx};top:800px;color:{cor}">{conta}</p>
'''
q = [(128,222),(380,217),(636,221),(652,236),(655,540),(651,866),(636,880),(380,883),(142,879),(128,864),(124,540),(127,240),(140,219),(170,214)]
quadro = svg(1920, 1080, curva(q, VD, 6), "Quadro à caneta destacando a distância euclidiana", "left:0;top:0")
slide("distancias", f'''{titulo("Como medir a distância de P3 até C2?")}
{quadro}
{col}<p class="corpo" style="position:absolute;left:128px;top:916px;width:1664px"><b style="color:{VD}">Vamos usar a euclidiana:</b> é a do K-Médias padrão, porque combina com a média.</p>''',
"Para saber qual centroide está mais perto, precisamos medir distância, e existe mais de uma fórmula. Usamos o mesmo exemplo nas três: P3 (8, 4) até C2 (5, 8), que dá 3 de diferença em x e 4 em y. A euclidiana é a linha reta: raiz de 9 mais 16, que é 5. A Manhattan anda como num quarteirão, somando os lados: 7. A Chebyshev pega só o maior lado: 4. Vamos usar a euclidiana, que é a do K-Médias padrão, porque a média é o ponto que deixa a soma das distâncias euclidianas ao quadrado a menor possível. Com Manhattan, o centro certo seria a mediana, e o método se chama K-Medianas. Na próxima tabela, todas as contas são com a euclidiana; esse 5,00 do P3 até o C2 aparece lá.")

# 5 tabela
RH, TOP, cols = 60, 216, [130,110,110,170,170,170,220]
br = lambda v: f"{v:.2f}".replace(".", ",")
def tabela(x0, cols, cab, colunas, cor_cab="#EEF4FB"):
    """Linhas em SVG e uma caixa de texto por coluna: tudo em posicao fixa, sem depender de <table>."""
    n, w = len(colunas[0]) + 1, sum(cols)
    d = f'<path d="M2 2H{w-2}V{RH*n-2}H2Z" fill="#FFFFFF"/><path d="M2 2H{w-2}V{RH}H2Z" fill="{cor_cab}"/>'
    d += "".join(risco(2, min(max(RH*i, 2), RH*n-2), w-2, min(max(RH*i, 2), RH*n-2), "#7C879B", 2.5, .8) for i in range(n+1))
    xs = [sum(cols[:i]) for i in range(len(cols)+1)]
    d += "".join(risco(min(max(x, 2), w-2), 2, min(max(x, 2), w-2), RH*n-2, "#7C879B", 2.5, .8) for x in xs)
    h = svg(w, RH*n, d, "Linhas da tabela", f"left:{x0}px;top:{TOP}px")
    for x, cw, t, col in zip(xs, cols, cab, colunas):
        caixa = f"position:absolute;left:{x0+x}px;width:{cw}px;text-align:center;white-space:nowrap"
        h += f'\n<p class="cab" style="{caixa};top:{TOP}px">{t}</p>\n<p class="cel" style="{caixa};top:{TOP+RH}px">' + "<br>".join(col) + "</p>"
    return h
pinta = lambda t, k: f'<span style="color:{COR[k]};font-weight:700">{t}</span>'
D = [[math.dist(p, c) for c in C] for p in P]
K = [d.index(min(d)) for d in D]
tab = tabela(128, cols, ["Ponto","x","y","DC1","DC2","DC3","Mais perto"],
    [[f"P{i+1}" for i in range(8)], [str(p[0]) for p in P], [str(p[1]) for p in P]]
    + [[pinta(br(d[j]), j) if K[i] == j else br(d[j]) for i, d in enumerate(D)] for j in range(3)]
    + [[pinta(f"C{k+1}", k) for k in K]])
circ = "".join(volta(sum(cols)-cols[-1]/2, RH*(i+1.5), 40, 24, COR[k], 3.5) for i, k in enumerate(K))
cen = tabela(1300, [232,130,130], ["Centroide","x","y"], [[pinta(f"C{k+1}", k) for k in range(3)], [str(c[0]) for c in C], [str(c[1]) for c in C]])
def formula():
    s, b, x, g = 100, 92, 6, ""
    def pe(t, sz=s, dy=0, esp=4):
        nonlocal x, g
        g += txt(x, b+dy, t, sz); x += larg(t, sz) + esp
    pe("d", esp=20); pe("=", esp=26); ini = x; x += 52
    for n, v in enumerate("xy"):
        pe("("); pe(v); pe("2", 54, 18, 12); pe("-", esp=12); pe(v); pe("1", 54, 18, 6); pe(")"); pe("2", 54, -44, 16)
        if n == 0: pe("+", esp=16)
    g += curva([(ini,74),(ini+12,66),(ini+14,68),(ini+28,112),(ini+29,112),(ini+48,12),(ini+50,11),(ini+300,9),(x-150,12),(x,9)], INK, 5)
    return g, int(x+12)
g, w = formula()
slide("tabela", f'''{titulo("Distância de cada ponto até os centroides")}
{tab}
{svg(sum(cols), RH*9, circ, "Círculos à caneta em volta do centroide mais perto de cada ponto", f"left:128px;top:{TOP}px")}
{cen}
<div style="position:absolute;left:1300px;top:510px;width:492px;display:flex;flex-direction:column;gap:8px">
<p class="corpo">Exemplo: P3 até C1</p>
<p class="sub">(2 − 8)² + (10 − 4)²</p>
<p class="sub">= 36 + 36 = 72</p>
<p class="sub">√72 ≈ <b>8,49</b></p>
</div>
{svg(w, 136, g, "Distância euclidiana: d é a raiz quadrada de x2 menos x1 ao quadrado mais y2 menos y1 ao quadrado", "left:128px;top:806px")}''',
"DC1 é a distância do ponto até o centroide 1, DC2 até o 2 e DC3 até o 3. Na fórmula, x1 e y1 são do ponto e x2 e y2 são do centroide. Exemplo: P3 é (8, 4) e C1 é (2, 10). Dá 36 mais 36, que é 72, e a raiz é cerca de 8,49. Depois é só olhar qual das três distâncias é a menor: no P3 é 5,00, então ele fica com o C2.")

# rodadas do algoritmo, calculadas de verdade
rodadas, cs = [], [tuple(map(float, c)) for c in C]
while True:
    ds = [[math.dist(p, c) for c in cs] for p in P]; ks = [d.index(min(d)) for d in ds]
    mudou = [i for i in range(8) if rodadas and rodadas[-1]["k"][i] != ks[i]]
    rodadas.append({"c": cs, "d": ds, "k": ks, "mudou": mudou})
    if len(rodadas) > 1 and not mudou: break
    cs = [tuple(sum(P[i][e] for i in range(8) if ks[i] == j) / ks.count(j) for e in (0, 1)) for j in range(3)]
num = lambda v: f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
par = lambda c: f"({num(c[0])}; {num(c[1])})" if any(v % 1 for v in c) else f"({num(c[0])}, {num(c[1])})"
assert [[i+1 for i in q["mudou"]] for q in rodadas] == [[], [8], [4], []]

# 6 a 11: para cada iteracao, um slide da media e um da tabela recalculada
LAR, LAT = "#D9660A", "#B4530A"
CINZA = "#A3ACBC"
def seta(a, b, cor):
    t, dist = math.atan2(b[1]-a[1], b[0]-a[0]), math.dist(a, b)
    i, f = (20, 26) if dist > 100 else (14, 22)
    a = (a[0]+i*math.cos(t), a[1]+i*math.sin(t)); b = (b[0]-f*math.cos(t), b[1]-f*math.sin(t)); q = min(20, dist*.2)
    return risco(*a, *b, cor, 5, 1) + "".join(risco(*b, b[0]-q*math.cos(t+w), b[1]-q*math.sin(t+w), cor, 5, .5) for w in (.5, -.5))
lista = lambda v: ", ".join(v[:-1]) + " e " + v[-1] if len(v) > 1 else v[0]
ROT = [(-24,12),(18,10),(18,10),(20,-6),(18,10),(18,20),(20,20),(-18,-4)]        # rotulos dos pontos
CROT = [{0:(32,12),1:(46,12),2:(46,12)}, {0:(14,-42),1:(30,-40),2:(46,12)}, {0:(6,-36),1:(-50,88),2:(46,12)}]
def slide_media(n, id_, nota):
    q, novo = rodadas[n], rodadas[n+1]["c"]
    rot = dict(enumerate(ROT))
    if n: rot[7] = (18, 14); rot[5] = (-18, 22)
    pts = ""
    for i, (x, y) in enumerate(P):
        dx, dy = rot[i]; cor = COR[q["k"][i]]
        pts += bola(X(x), Y(y), 11, cor) + txt(X(x)+dx, Y(y)+dy, f"P{i+1}", 38, cor, "end" if dx < 0 else "start")
    mov, lado = "", ["", ""]
    for j in range(3):
        ant, dep = q["c"][j], novo[j]; a, b = (X(ant[0]), Y(ant[1])), (X(dep[0]), Y(dep[1])); g = [P[i] for i in range(8) if q["k"][i] == j]
        andou = math.dist(ant, dep) > 1e-9
        if andou:
            if ant not in [tuple(map(float, p)) for p in P]: mov += xis(*a, CINZA, 11)
            mov += seta(a, b, COR[j])
        mov += xis(*b, COR[j])
        if andou and min(math.dist(b, (X(p[0]), Y(p[1]))) for p in P) > 45: mov += volta(*b, 34, 30, COR[j])
        dx, dy = CROT[n][j]; mov += txt(b[0]+dx, b[1]+dy, f"C{j+1} {par(dep)}", 46, COR[j])
        if andou:
            t = f"C{j+1}: {par(ant)} → {par(dep)}"
            ig = lambda v: "=" if abs(v*100-round(v*100)) < 1e-6 else "≈"
            soma = lambda e: "(" + " + ".join(str(p[e]) for p in g) + f") ÷ {len(g)} {ig(dep[e])} <b>{num(dep[e])}</b>"
            lado[0] += f'''<h3 style="color:{COR[j]};white-space:nowrap">{t}</h3>
<p class="corpo">Média de {lista([f"P{i+1}" for i in range(8) if q["k"][i] == j])}</p>
<p class="conta">x = {soma(0)}</p>
<p class="conta" style="padding-bottom:30px">y = {soma(1)}</p>
'''
        else: lado[1] += f'<h3 style="color:{COR[j]};white-space:nowrap">C{j+1}: {par(dep)}, não muda</h3>\n'
    tit = "O centroide anda para a média" if n == 0 else f"Nova média depois da iteração {n+1}"
    slide(id_, f'''{titulo(tit)}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, pts, "Os 8 pontos na cor do seu grupo", "left:128px;top:208px")}
{svg(W, H, mov, "Centroides novos: " + "; ".join(f"C{j+1} em {par(novo[j])}" for j in range(3)), "left:128px;top:208px")}
<div style="position:absolute;left:1260px;top:236px;width:540px;display:flex;flex-direction:column;gap:8px">
{lado[0]}{lado[1]}</div>''', nota)

def slide_tabela(n, id_, nota):
    q, ant = rodadas[n], rodadas[n-1]; L = sum(cols)
    t = tabela(128, cols, ["Ponto","x","y","DC1","DC2","DC3","Mais perto"],
        [[f"P{i+1}" for i in range(8)], [str(p[0]) for p in P], [str(p[1]) for p in P]]
        + [[pinta(br(d[j]), j) if q["k"][i] == j else br(d[j]) for i, d in enumerate(q["d"])] for j in range(3)]
        + [[pinta(f"C{k+1}", k) for k in q["k"]]])
    m = "".join(volta(L-cols[-1]/2, RH*(i+1.5), 40, 24, COR[k], 3.5) for i, k in enumerate(q["k"]))
    for i in q["mudou"]:
        yl = RH*(i+1)
        m += curva([(20,yl-6),(L/2,yl-8),(L+2,yl-6),(L+12,yl+6),(L+13,yl+RH/2),(L+12,yl+RH-4),(L+2,yl+RH+8),(L/2,yl+RH+10),(0,yl+RH+8),(-11,yl+RH-4),(-13,yl+RH/2),(-11,yl+6),(2,yl-7),(40,yl-10)], LAR, 6)
    c = tabela(1300, [232,130,130], ["Centroide","x","y"], [[pinta(f"C{k+1}", k) for k in range(3)], [num(v[0]) for v in q["c"]], [num(v[1]) for v in q["c"]]])
    if q["mudou"]:
        i = q["mudou"][0]; de, para = ant["k"][i], q["k"][i]
        tit = f"Iteração {n+1}: recalcula, e o P{i+1} muda"
        lado = f'<h3 style="color:{LAT}">P{i+1} ({P[i][0]}, {P[i][1]})</h3>\n' + "".join(f'<p class="conta">Até o {pinta(f"C{j+1}", j)}: era {br(ant["d"][i][j])}, agora {br(q["d"][i][j])}</p>\n' for j in (de, para)) + f'<p class="sub">P{i+1} vai para o {pinta(f"C{para+1}", para)}</p>'
        fim = f'Algum ponto mudou? <span style="color:{LAT}">Sim.</span> Então faz mais uma iteração.'
    else:
        tit = f"Iteração {n+1}: ninguém muda, parou!"
        lado = "<h3>Grupos finais</h3>\n" + "".join(f'<p class="sub" style="color:{COR[j]}">C{j+1}: {lista([f"P{i+1}" for i in range(8) if q["k"][i] == j])}</p>\n' for j in range(3))
        fim = f'Algum ponto mudou? <span style="color:{VD}">Não.</span> Então convergiu, em {n+1} iterações.'
    slide(id_, f'''{titulo(tit)}
{t}
{svg(L+60, RH*9+40, f'<g transform="translate(20 0)">{m}</g>', "Círculos à caneta no centroide mais perto de cada ponto", f"left:108px;top:{TOP}px")}
{c}
<div style="position:absolute;left:1300px;top:500px;width:492px;display:flex;flex-direction:column;gap:12px">
{lado}
</div>
<p class="sub" style="position:absolute;left:128px;top:842px;width:1664px">{fim}</p>''', nota)

slide_media(0, "media", "Agora cada centroide vai para a média dos pontos do seu grupo. O C2 ficou com cinco pontos: somamos os x e dividimos por 5, dá 6; somamos os y e dividimos por 5, também dá 6. Então ele sai de (5, 8) e vai para (6, 6). O C3 vai para o meio entre P2 e P7. O C1 só tem o P1, então não sai do lugar. Reparem que agora o centroide não precisa mais estar em cima de um ponto.")
slide_tabela(1, "recalcula", "Como os centroides mudaram de lugar, recalculamos todas as distâncias com a mesma fórmula. Olhem o P8: antes o C2 estava a 1,41 dele; agora que o C2 foi para (6, 6), está a 3,61. O C1 continua a 2,24, então o P8 troca do C2 para o C1. Um ponto mudou de grupo, então precisamos de mais uma iteração.")
slide_media(1, "media2", "Com o P8 no grupo do C1, as médias mudam. O C1 agora é a média de P1 e P8 e vai para (3; 9,5). O C2 perdeu o P8 e vai para (6,5; 5,25). O C3 continua com os mesmos pontos, então não sai do lugar. O X cinza é onde o centroide estava antes.")
slide_tabela(2, "recalcula2", "Recalculamos de novo. Desta vez quem muda é o P4: o C2 se afastou dele, de 2,24 para 3,13, e o C1 chegou mais perto, de 3,61 para 2,50. Então o P4 troca para o C1. Mudou um ponto, então mais uma iteração.")
slide_media(2, "media3", "Agora o C1 é a média de P1, P4 e P8: (3,67; 9). O C2 ficou com P3, P5 e P6: (7; 4,33). O C3 continua igual. O 3,67 e o 4,33 são arredondados, porque 11 dividido por 3 e 13 dividido por 3 não dão exato.")
slide_tabela(3, "recalcula3", "Recalculamos mais uma vez e nenhum ponto trocou de grupo. Se ninguém troca, as médias também não mudam, então não adianta continuar: o algoritmo convergiu. Foram 4 iterações. Grupos finais: C1 com P1, P4 e P8; C2 com P3, P5 e P6; C3 com P2 e P7.")

# 12 a 14: K-means++, com os mesmos 8 pontos
from itertools import combinations
def roda(ini):
    c, k, n = [tuple(map(float, P[i])) for i in ini], None, 0
    while True:
        n += 1; novo = [min(range(3), key=lambda j: math.dist(p, c[j])) for p in P]
        if novo == k: return {"c": c, "k": k, "n": n, "J": sum(math.dist(p, c[j])**2 for p, j in zip(P, k))}
        k = novo; c = [tuple(sum(P[i][e] for i in range(8) if k[i] == j)/k.count(j) for e in (0, 1)) for j in range(3)]
def d2(esc): return [min((P[i][0]-P[j][0])**2 + (P[i][1]-P[j][1])**2 for j in esc) for i in range(8)]
otimo = min(roda(t)["J"] for t in combinations(range(8), 3))
bom = lambda t: roda(t)["J"] < otimo + 1e-6
comum = sum(map(bom, combinations(range(8), 3))) / 56
pp = sum(d2([a])[b]/sum(d2([a]))/8 * d2([a, b])[c]/sum(d2([a, b])) for a in range(8) for b in range(8) if b != a for c in range(8) if c not in (a, b) and bom((a, b, c)))

def plano2(ini, q):
    e = 43; mx, my = lambda v: 30+v*e, lambda v: 486-v*e
    g = risco(30, 494, 30, 14, w=4) + risco(22, 486, 500, 486, w=4)
    for p, k in zip(P, q["k"]):
        if math.dist(p, q["c"][k]) > .1: g += risco(mx(p[0]), my(p[1]), mx(q["c"][k][0]), my(q["c"][k][1]), COR[k], 3, .8)
    g += "".join(bola(mx(p[0]), my(p[1]), 10, COR[k]) for p, k in zip(P, q["k"])) + "".join(xis(mx(c[0]), my(c[1]), COR[j], 14) for j, c in enumerate(q["c"]))
    for i in ini:
        x, y = mx(P[i][0]), my(P[i][1])
        g += volta(x, y, 27, 25, LAR, 4.5) + (txt(x-32, y+8, f"P{i+1}", 40, LAT, "end") if i in (0, 7) and x > 80 and i == 0 else txt(x+34, y+(0 if i == 7 else 16), f"P{i+1}", 40, LAT))
    return g
meio = ""
for x, ini, nome, cor in [(128, (0, 3, 7), "Sorteio ruim: P1, P4 e P8", VM), (976, (0, 3, 6), "Sorteio bom: P1, P4 e P7", VD)]:
    q = roda(ini)
    meio += f'''<h3 style="position:absolute;left:{x}px;top:224px;width:800px;color:{cor}">{nome}</h3>
{svg(510, 510, plano2(ini, q), f"{nome}. Grupos finais ligados aos seus centroides", f"left:{x}px;top:300px")}
<div style="position:absolute;left:{x+530}px;top:420px;width:270px;display:flex;flex-direction:column;gap:8px">
<p class="corpo">Inércia final</p>
<p style="font-family:Caveat,cursive;font-size:96px;font-weight:700;line-height:1;color:{cor}">{br(q["J"])}</p>
<p class="corpo">{"Grupos ruins" if ini[2] == 7 else "Melhores grupos"}</p>
</div>
'''
slide("sorteio", f'''{titulo("E se o sorteio for ruim?")}
{meio}<p class="corpo" style="position:absolute;left:128px;top:838px;width:1664px"><b>Inércia:</b> soma das distâncias ao quadrado de cada ponto até o seu centroide. Quanto menor, melhor.<br><span style="color:{LAT}">Em laranja, os pontos sorteados.</span></p>''',
"Os centroides iniciais são sorteados, e o sorteio pode dar errado. São os mesmos 8 pontos. À esquerda, sorteamos P1, P4 e P8, que estão todos juntos em cima. O algoritmo convergiu, mas mal: dois centroides dividiram os pontos de cima e um só ficou com todos os de baixo. A inércia, que mede o quanto os pontos estão longe dos seus centroides, ficou em 45,80. À direita está o nosso exemplo: 14,33. Então convergir não garante o melhor resultado. Isso se chama mínimo local.")

D1 = d2([0]); S1 = sum(D1)
pc = lambda v: f"{v*100:.1f}".replace(".", ",") + "%"
halo = "".join(f'<circle cx="{X(P[i][0]):.0f}" cy="{Y(P[i][1]):.0f}" r="{6*math.sqrt(D1[i]):.0f}" fill="#F6C9A0" fill-opacity="0.7"/>' for i in range(1, 8))
for i, (x, y) in enumerate(P):
    if i: halo += bola(X(x), Y(y), 9) + txt(X(x)+15, Y(y)-8, f"P{i+1}", 40)
halo += xis(X(2), Y(10), AZ) + volta(X(2), Y(10), 34, 30, AZ) + txt(X(2)+46, Y(10)+4, "C1 = P1", 46, AZ)
forte = lambda t, i: f'<span style="color:{LAT};font-weight:700">{t}</span>' if D1[i] == max(D1) else t
tpp = tabela(1262, [130, 180, 220], ["Ponto", "D²", "Chance"], [[forte(f"P{i+1}", i) for i in range(8)], [forte(str(v), i) for i, v in enumerate(D1)], [forte(pc(v/S1), i) if v else "–" for i, v in enumerate(D1)]])
slide("kmeanspp", f'''{titulo("K-means++: sorteia longe do que já tem")}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, halo, "C1 em P1. Cada outro ponto tem um círculo laranja: quanto mais longe do C1, maior o círculo e maior a chance", "left:128px;top:208px")}
{tpp}
<div style="position:absolute;left:1262px;top:784px;width:530px;display:flex;flex-direction:column;gap:6px">
<p class="conta">Chance = D² ÷ soma dos D²</p>
<p class="conta">P3: 72 ÷ {S1} = <b style="color:{LAT}">{pc(72/S1)}</b></p>
<p class="corpo">D = distância até o C1</p>
</div>''',
"O K-means++ só muda o começo. O primeiro centroide é sorteado normalmente; aqui saiu o P1. Depois, para cada ponto, calculamos a distância até o centroide e elevamos ao quadrado. Essa é a chance de ele ser o próximo: quanto mais longe, maior. O P3 está a 72 e a soma é 282, então a chance dele é 25,5%. O P8, que está do lado do P1, só tem 1,8%. Para o terceiro centroide repetimos a conta, usando a distância até o centroide mais perto. Foi proposto por Arthur e Vassilvitskii em 2007.")

D2v = d2([0, 2]); S2 = sum(D2v); mx2 = max(D2v)
perto = [min((0, 1), key=lambda j: math.dist(P[i], P[(0, 2)[j]])) for i in range(8)]
h2 = "".join(f'<circle cx="{X(P[i][0]):.0f}" cy="{Y(P[i][1]):.0f}" r="{6*math.sqrt(D2v[i]):.0f}" fill="#F6C9A0" fill-opacity="0.7"/>' for i in range(8) if D2v[i])
for i, (x, y) in enumerate(P):
    if not D2v[i]: continue
    a = P[(0, 2)[perto[i]]]
    h2 += risco(X(x), Y(y), X(a[0]), Y(a[1]), COR[perto[i]], 2.5, .8)
for i, (x, y) in enumerate(P):
    if D2v[i]: h2 += bola(X(x), Y(y), 9) + (txt(X(x)-16, Y(y)+34, f"P{i+1}", 40, anc="end") if i in (5, 1) else txt(X(x)+15, Y(y)-10, f"P{i+1}", 40))
h2 += xis(X(2), Y(10), AZ) + volta(X(2), Y(10), 34, 30, AZ) + txt(X(2)+46, Y(10)-14, "C1 = P1", 46, AZ)
h2 += xis(X(8), Y(4), VM) + volta(X(8), Y(4), 34, 30, VM) + txt(X(8)+46, Y(4)+12, "C2 = P3", 46, VM)
f2 = lambda t, i: f'<span style="color:{LAT};font-weight:700">{t}</span>' if D2v[i] == mx2 else t
tp2 = tabela(1262, [110, 170, 100, 150], ["Ponto", "Mais perto", "D²", "Chance"], [[f2(f"P{i+1}", i) for i in range(8)], [pinta(f"C{j+1}", j) for j in perto], [f2(str(v), i) for i, v in enumerate(D2v)], [f2(pc(v/S2), i) if v else "–" for i, v in enumerate(D2v)]])
assert (D2v[6], S2) == (53, 102)
slide("kmeanspp2", f'''{titulo("O 3º centroide: longe dos dois")}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, h2, "C1 em P1 e C2 em P3. Cada ponto está ligado ao centroide mais perto, e o P7 tem o maior círculo laranja", "left:128px;top:208px")}
{tp2}
<div style="position:absolute;left:1262px;top:784px;width:530px;display:flex;flex-direction:column;gap:6px">
<p class="conta">P7: 53 ÷ {S2} = <b style="color:{LAT}">{pc(53/S2)}</b></p>
<p class="corpo">D = distância até o mais perto</p>
</div>''',
"Saiu o P3, que tinha a maior chance, e ele virou o C2. Para o terceiro, fazemos a mesma conta, mas agora cada ponto usa a distância até o centroide mais perto dele, C1 ou C2. P5 e P6 tinham chance alta antes, mas agora estão do lado do C2, então a chance deles quase some. O P7 está longe dos dois: 53 de 102, que dá 52%. O mais provável é sair o P7. Com três centroides escolhidos, o K-Médias roda igual ao que já vimos.")

esc = (0, 2, 6); q = roda(esc); assert q["J"] < otimo + 1e-6 and q["n"] == 2
D3 = d2([0, 2]); assert D3[6] == max(D3)
g = "".join(bola(X(x), Y(y), 11, COR[q["k"][i]]) for i, (x, y) in enumerate(P))
for i, (dx, dy) in enumerate([(-44,12),(18,10),(44,12),(22,12),(18,-4),(-18,22),(44,20),(18,14)]): g += txt(X(P[i][0])+dx, Y(P[i][1])+dy, f"P{i+1}", 38, COR[q["k"][i]], "end" if dx < 0 else "start")
for j, i in enumerate(esc):
    a, b = (X(P[i][0]), Y(P[i][1])), (X(q["c"][j][0]), Y(q["c"][j][1]))
    g += volta(*a, 32, 29, LAR, 5) + seta(a, b, COR[j]) + xis(*b, COR[j])
g += txt(X(3.67)+6, Y(9)-36, "C1", 46, AZ) + txt(X(7)-18, Y(4.33)+70, "C2", 46, VM) + txt(X(1.5)+30, Y(3.5)+12, "C3", 46, VD)
slide("resultado", f'''{titulo("Começando espalhado, acerta mais")}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, g, "Centroides iniciais em P1, P3 e P7, circulados em laranja, com setas até as médias finais dos três grupos", "left:128px;top:208px")}
<div style="position:absolute;left:1262px;top:236px;width:530px;display:flex;flex-direction:column;gap:10px">
<h3 style="color:{LAT}">Sorteou P1, P3 e P7</h3>
<p class="corpo">Um em cada canto do plano.</p>
<p class="sub">Convergiu em <b style="color:{VD}">{q["n"]} iterações</b></p>
<p class="corpo" style="padding-bottom:36px">Com P1, P4 e P7 foram {roda((0,3,6))["n"]}.</p>
<h3>Chance de achar os melhores grupos</h3>
<p class="sub" style="color:{VM}">Sorteio comum: {comum*100:.0f}%</p>
<p class="sub" style="color:{VD}">K-means++: {pp*100:.0f}%</p>
<p class="corpo">Nestes 8 pontos. Ainda é sorteio: pode errar, só que erra menos.</p>
</div>''',
"Um sorteio bem provável do K-means++ é P1, P3 e P7: depois de P1 e P3, o P7 é o mais longe dos dois e tem mais da metade da chance. Como cada centroide já começa perto de um grupo, o algoritmo chega ao mesmo resultado do nosso exemplo em 2 iterações, em vez de 4. Testamos todos os inícios possíveis com esses 8 pontos: o sorteio comum acha os melhores grupos em 82% das vezes, e o K-means++ em 92%. Ele não garante o melhor, porque ainda é sorteio, mas é o padrão do scikit-learn. Depois do começo, o K-Médias roda igual.")

# 16 a 18: escolha do K, limites e resumo
def km(pts, ini):
    c, k = [tuple(map(float, p)) for p in ini], None
    while True:
        n = [min(range(len(c)), key=lambda j: math.dist(p, c[j])) for p in pts]
        if n == k: return c, k, sum(math.dist(p, c[j])**2 for p, j in zip(pts, k))
        k = n; c = [tuple(sum(p[e] for p, j in zip(pts, k) if j == a)/k.count(a) for e in (0, 1)) for a in range(len(c))]
def silhueta(k):
    v = []
    for i, p in enumerate(P):
        m = {j: [math.dist(p, P[h]) for h in range(8) if k[h] == j and h != i] for j in set(k)}
        if not m[k[i]]: v.append(0); continue
        a = sum(m[k[i]])/len(m[k[i]]); b = min(sum(x)/len(x) for j, x in m.items() if j != k[i]); v.append((b-a)/max(a, b))
    return sum(v)/8
mk = {k: min((km(P, t) for t in combinations(P, k)), key=lambda z: z[2]) for k in range(1, 7)}
sil = {k: silhueta(mk[k][1]) for k in range(2, 7)}
assert max(sil, key=sil.get) == 3
ex, ey = lambda k: 90+(k-1)*150, lambda v: 600-v*5.2
g = risco(60, 610, 60, 24) + risco(48, 42, 60, 22) + risco(72, 42, 60, 22) + risco(52, 600, 930, 600) + risco(912, 588, 932, 600) + risco(912, 612, 932, 600)
g += txt(82, 44, "inércia", 44) + txt(948, 612, "K", 48)
for k in range(1, 6): g += risco(ex(k), ey(mk[k][2]), ex(k+1), ey(mk[k+1][2]), AZ, 6)
gk = ""
for k in range(1, 7):
    y = ey(mk[k][2]); g += bola(ex(k), y, 11, AZ) + txt(ex(k), 650, str(k), 44, anc="middle"); gk += txt(ex(k)+(24 if k < 3 else 0), y+(14 if k < 3 else 48 if k == 3 else -34), br(mk[k][2]), 40, anc="start" if k < 3 else "middle")
g += volta(ex(3), ey(mk[3][2])+10, 66, 54, LAR, 6) + txt(ex(3)+40, ey(mk[3][2])-150, "cotovelo: K = 3", 54, LAT) + risco(ex(3)+90, ey(mk[3][2])-134, ex(3)+42, ey(mk[3][2])-64, LAR, 4)
slide("escolhak", f'''{titulo("Como escolher o K?")}
{svg(1010, 680, g, "Gráfico à caneta da inércia para K de 1 a 6: cai muito até K igual a 3 e depois cai pouco", "left:128px;top:226px")}
{svg(1010, 680, gk, "Valores da inércia em cada K, com o cotovelo circulado em K igual a 3", "left:128px;top:226px")}
<div style="position:absolute;left:1210px;top:236px;width:582px;display:flex;flex-direction:column;gap:10px">
<h3 style="color:{LAT}">Método do cotovelo</h3>
<p class="corpo">Rodar com vários K e olhar a inércia. Ela sempre cai; o melhor K é onde ela para de cair rápido.</p>
<p class="conta" style="padding-bottom:30px">De 2 para 3: {br(mk[2][2])} → {br(mk[3][2])}</p>
<h3 style="color:{VD}">Silhueta</h3>
<p class="corpo">Vai de −1 a 1. Quanto maior, mais separados os grupos.</p>
<p class="conta">K = 2: {br(sil[2])}</p>
<p class="conta" style="color:{VD}"><b>K = 3: {br(sil[3])} (a maior)</b></p>
<p class="conta">K = 4: {br(sil[4])}</p>
</div>''',
"No K-Médias, quem escolhe o K somos nós. Mas como saber qual é bom? No método do cotovelo, rodamos com vários K e olhamos a inércia. Ela sempre cai quando o K aumenta, porque com um centroide por ponto ela seria zero. Por isso não adianta pegar a menor: procuramos onde a queda fica fraca, como a dobra de um braço. Com os nossos 8 pontos, de K 2 para 3 cai de 51,47 para 14,33, e depois cai pouco. A silhueta confirma: ela mede se cada ponto está bem dentro do seu grupo e longe dos outros, e a maior é com K igual a 3, 0,57.")

anel = [(250+165*math.cos((t+.5)*.3927)+random.uniform(-6,6), 200+165*math.sin((t+.5)*.3927)+random.uniform(-6,6)) for t in range(16)]
miolo = [(250+q*math.cos((t+.5)*1.5708), 200+q*math.sin((t+.5)*1.5708)) for q in (22, 58) for t in range(4)]
ca, ka, _ = km(anel+miolo, [(90,200),(410,205)])
g1 = "".join(bola(*p, 10, [AZ, VM][k]) for p, k in zip(anel+miolo, ka)) + "".join(xis(*c, [AZ, VM][j], 17) for j, c in enumerate(ca))
gr = [(80,300),(110,262),(150,325),(95,350),(55,335)]; fora = (440, 60)
md = lambda v: (sum(p[0] for p in v)/len(v), sum(p[1] for p in v)/len(v))
m0, m1 = md(gr), md(gr+[fora])
g2 = "".join(bola(*p, 10) for p in gr) + bola(*fora, 12, LAT) + volta(*fora, 32, 29, LAR, 5) + txt(390, 70, "outlier", 46, LAT, "end") + xis(*m0, CINZA, 13) + seta(m0, m1, VM) + xis(*m1, VM) + txt(m1[0]+30, m1[1]+16, "centroide puxado", 42, VM)
cols3 = ""
for i, (nome, meio3, prob, saida) in enumerate([
    ("Grupos não redondos", svg(500, 400, g1, "Um miolo dentro de um anel: o K-Médias corta os dois ao meio em vez de separar miolo e anel", "left:128px;top:306px"), "Ele corta ao meio, em vez de separar o miolo do anel.", "Saída: DBSCAN"),
    ("Ponto muito fora", svg(500, 400, g2, "Cinco pontos juntos e um muito longe, que puxa o centroide para fora do grupo", "left:693px;top:306px"), "Um ponto só já puxa a média para longe do grupo.", "Saída: tirar o outlier"),
    ("Escalas diferentes", f'''<div style="position:absolute;left:1258px;top:326px;width:534px;display:flex;flex-direction:column;gap:12px">
<p class="conta" style="color:{AZ}">Ana: 20 anos, R$ 2.000</p>
<p class="conta" style="color:{VM}">Bia: 60 anos, R$ 2.100</p>
<p class="conta" style="padding-top:24px">d = √(40² + 100²)</p>
<p class="conta">d ≈ <b>{br(math.hypot(40, 100))}</b></p>
</div>''', "R$ 100 pesam mais que 40 anos de idade.", "Saída: normalizar")]):
    cx = f"position:absolute;left:{128+i*565}px;width:534px"
    cols3 += f'''<h3 style="{cx};top:228px">{nome}</h3>
{meio3}
<p class="corpo" style="{cx};top:726px">{prob}</p>
<p class="sub" style="{cx};top:846px;color:{VD}">{saida}</p>
'''
slide("limites", f'''{titulo("Onde o K-Médias falha")}
{cols3}''',
"O K-Médias não serve para tudo. Primeiro: ele procura grupos compactos, em volta de um centro. Num miolo dentro de um anel, ele corta tudo ao meio; o DBSCAN, que agrupa por densidade, resolve. Segundo: como usa a média, um ponto muito fora, o outlier, puxa o centroide. Dá para tirar esse ponto antes ou usar a mediana, no K-Medianas. Terceiro: a escala. Entre Ana e Bia são 40 anos de diferença e só 100 reais, mas na conta os 100 reais pesam mais. Por isso normalizamos, deixando todas as colunas na mesma escala. E, como vimos, ainda precisamos escolher o K antes.")

itens = [("Agrupa dados sem rótulo em K grupos", AZ), ("Distância, média, repete até ninguém mudar", VM), ("K-means++ começa com centroides espalhados", VD), ("Cotovelo e silhueta ajudam a escolher o K", LAT), ("Cuidado com formato, outlier e escala", INK)]
slide("resumo", f'''{titulo("Resumo")}
<div style="position:absolute;left:128px;top:250px;width:1000px;display:flex;flex-direction:column;gap:32px">
{"".join(f'<p class="sub" style="color:{c}">{i+1}. {t}</p>' for i, (t, c) in enumerate(itens))}
</div>
<p style="position:absolute;left:1200px;top:370px;width:560px;text-align:center;font-family:Caveat,cursive;font-size:112px;font-weight:700;line-height:1.1">Perguntas?</p>
{svg(700, 340, volta(350, 170, 300, 130, LAR, 6), "Círculo à caneta em volta da palavra Perguntas", "left:1130px;top:262px")}
<p class="peq" style="position:absolute;left:128px;top:800px;width:1664px;font-size:24px"><b>Referências:</b> Mirzaei, S. <i>Unsupervised Learning: K-Mean Clustering</i>. California State Polytechnic University. Videoaula, YouTube. · Arthur, D.; Vassilvitskii, S. <i>k-means++: the advantages of careful seeding</i>. SODA, 2007. · Documentação do scikit-learn: <i>Clustering, K-means</i>.</p>''',
"Resumindo: o K-Médias junta dados parecidos sem ninguém dar a resposta antes. Ele mede a distância, vai para a média e repete até ninguém mudar de grupo. O K-means++ melhora o começo. O cotovelo e a silhueta ajudam a escolher o K. E é preciso cuidado com grupos não redondos, outliers e escalas diferentes. Obrigado! Alguma pergunta?")

# abertura: o que e / fechamento: onde se usa
def nuvem(cx, cy, n, rx, ry):
    return [(cx+rx*math.sqrt((i+2)/(n+1))*math.cos(i*2.4)+random.uniform(-5, 5), cy+ry*math.sqrt((i+2)/(n+1))*math.sin(i*2.4)+random.uniform(-5, 5)) for i in range(n)]
def eixo2(w, h, nx="", ny=""):
    g = risco(40, h-50, 40, 16) + risco(28, 36, 40, 14) + risco(52, 36, 40, 14) + risco(32, h-58, w-30, h-58) + risco(w-48, h-70, w-28, h-58) + risco(w-48, h-46, w-28, h-58)
    return g + (txt(w-30, h-10, nx, 42, anc="end") if nx else "") + (txt(62, 42, ny, 42) if ny else "")
gps = [nuvem(190, 130, 9, 85, 65), nuvem(470, 150, 9, 85, 65), nuvem(330, 288, 9, 85, 55)]
antes = eixo2(640, 440) + "".join(bola(*p, 12, "#7A8499") for v in gps for p in v)
depois = eixo2(640, 440)
for v, cor in zip(gps, COR):
    c = md(v); depois += "".join(bola(*p, 12, cor) for p in v) + xis(*c, cor, 19) + volta(*c, 116, 84, cor, 4.5)
ponte = risco(10, 60, 180, 60, INK, 7) + risco(150, 34, 182, 60, INK, 7) + risco(150, 86, 182, 60, INK, 7)
slide("oque", f'''{titulo("O que é o K-Médias?")}
<p class="sub" style="position:absolute;left:128px;top:214px;width:1664px">Um algoritmo que junta dados parecidos em <span style="color:{LAT}">K grupos</span>.</p>
<p class="corpo" style="position:absolute;left:128px;top:306px;width:640px"><b>Antes:</b> só os dados, sem rótulo</p>
<p class="corpo" style="position:absolute;left:1120px;top:306px;width:670px"><b>Depois:</b> 3 grupos (X = centroide)</p>
{svg(640, 440, antes, "Pontos cinza sem rótulo", "left:128px;top:356px")}
{svg(200, 120, ponte, "Seta do antes para o depois", "left:842px;top:500px")}
<p class="sub" style="position:absolute;left:822px;top:438px;width:240px;text-align:center">K = 3</p>
{svg(640, 440, depois, "Os mesmos pontos em três grupos, azul, vermelho e verde, cada um com seu centroide", "left:1120px;top:356px")}
<p class="corpo" style="position:absolute;left:128px;top:820px;width:1664px"><b style="color:{VD}">Aprendizado não supervisionado:</b> ninguém diz a resposta certa antes.<br><b>K</b> é quantos grupos queremos. <b>Médias</b>, porque o centro de cada grupo é a média dos seus pontos.</p>''',
"O K-Médias, ou K-Means, junta dados parecidos em grupos, que chamamos de clusters. À esquerda temos só os pontos: ninguém disse a qual grupo cada um pertence. Por isso é aprendizado não supervisionado. Se tivéssemos exemplos com a resposta certa, como e-mails já marcados como spam, seria supervisionado. O K é o número de grupos, e quem escolhe somos nós. O nome Médias vem do centroide, o centro do grupo, que é a média dos pontos dele. Cuidado para não confundir com o KNN, que é supervisionado.")

cl = [nuvem(170, 420, 9, 75, 55), nuvem(560, 400, 9, 85, 55), nuvem(520, 150, 8, 85, 60)]
gc, gt = eixo2(780, 560, "visitas por mês", "gasto"), ["", ""]
for v, cor, n, dx, dy in zip(cl, COR, ("vem pouco, gasta pouco", "vem muito, gasta pouco", "vem muito, gasta muito"), (-30, 0, 0), (-86, -86, 108)):
    c = md(v); gc += "".join(bola(*p, 11, cor) for p in v) + xis(*c, cor, 17); gt[cor == VD] += txt(c[0]+(40 if cor == VM else 0) if dx == 0 else 60, c[1]+dy, n, 42, cor, "middle" if dx == 0 else "start")
slide("usos", f'''{titulo("Onde se usa?")}
<h3 style="position:absolute;left:128px;top:228px;width:780px;color:{AZ}">Separar clientes por perfil</h3>
{svg(780, 560, gc, "Exemplo de clientes em três grupos: vem pouco e gasta pouco; vem muito e gasta pouco; vem muito e gasta muito", "left:128px;top:300px")}
{"".join(svg(780, 560, t, "Nomes dos grupos", "left:128px;top:300px") for t in gt)}
<p class="corpo" style="position:absolute;left:128px;top:872px;width:800px">A loja faz uma oferta para cada grupo.</p>
<h3 style="position:absolute;left:980px;top:228px;width:812px;color:{VM}">Diminuir as cores de uma imagem</h3>
<img src="{FOTO1}" alt="Foto original de um templo chinês à beira de um lago" width="396" height="263" style="position:absolute;left:980px;top:322px;width:396px;height:263px;object-fit:cover">
<img src="{FOTO2}" alt="A mesma foto com só 16 cores, ainda reconhecível" width="396" height="263" style="position:absolute;left:1396px;top:322px;width:396px;height:263px;object-fit:cover">
<p class="sub" style="position:absolute;left:980px;top:600px;width:396px;text-align:center">96.615 cores</p>
<p class="sub" style="position:absolute;left:1396px;top:600px;width:396px;text-align:center;color:{VM}">K = 16 cores</p>
<p class="corpo" style="position:absolute;left:980px;top:706px;width:812px">Cada pixel é um ponto: vermelho, verde e azul. O algoritmo acha as 16 cores centrais, e cada pixel recebe a cor do seu centroide.</p>
<p class="corpo" style="position:absolute;left:980px;top:872px;width:812px">De 24 bits para 4 bits por pixel.</p>''',
"Dois exemplos de uso. O primeiro é separar clientes: a loja sabe quantas vezes cada um vem e quanto gasta, mas ninguém deu um nome aos perfis. O K-Médias acha os grupos e a loja faz uma oferta para cada um. Esse desenho é só uma ilustração. O segundo fizemos de verdade: comprimir uma imagem. Cada pixel tem três números, vermelho, verde e azul, então é um ponto em três dimensões. Com K igual a 16, os 16 centroides viram as 16 cores da imagem. Saímos de 96.615 cores para 16, e a foto continua reconhecível. Para 16 cores bastam 4 bits por pixel, em vez de 24, mais a lista das 16 cores.")

(OUT / "deck.css").write_text(f'''section {{ padding: 128px; background: #FDFDFB; color: {INK}; font-family: 'Nunito Sans', Arial, sans-serif; }}
h1, h2, h3, .sub, .mao {{ font-family: 'Caveat', 'Brush Script MT', cursive; }}
h1 {{ font-size: 190px; font-weight: 700; line-height: 1; }}
h2 {{ font-size: 84px; font-weight: 700; line-height: 1.1; }}
h3 {{ font-size: 56px; font-weight: 700; line-height: 1.1; }}
.sub {{ font-size: 56px; font-weight: 600; line-height: 1.1; }}
.conta {{ font-family: 'Caveat', 'Brush Script MT', cursive; font-size: 46px; font-weight: 600; line-height: 1.15; }}
.corpo {{ font-size: 34px; line-height: 1.4; }}
.peq {{ font-size: 28px; line-height: 1.4; color: #47536B; }}
.cab {{ font-size: 32px; font-weight: 600; line-height: 60px; }}
.cel {{ font-family: 'Caveat', 'Brush Script MT', cursive; font-size: 46px; font-weight: 600; line-height: 60px; }}
''')
ids = ["capa", "oque", "simulador", "plano", "distancias", "tabela", "media", "recalcula", "media2", "recalcula2", "media3", "recalcula3", "sorteio", "kmeanspp", "kmeanspp2", "resultado", "escolhak", "limites", "usos", "resumo"]
(OUT / "deck.json").write_text(json.dumps({"v":5,"attachments":{},"createdOnFiles":{"v":1,"at":"2026-12-16T16:11:18Z"},"lists":"css","format":{"v":1,"shared":["project/deck.css"]},"title":"K-Médias na caneta","order":ids,"cover":"capa",
 "sections":{"s1":{"description":"O que é o K-Médias e demonstração no simulador.","start":"capa"},"s2":{"before":None,"description":"Exemplo feito à mão com 8 pontos e 3 centroides.","start":"plano"},"s3":{"description":"K-means++: como começar com centroides melhores.","start":"sorteio"},"s4":{"description":"Escolha do K, limites, usos e fechamento.","start":"escolhak"}},
 "faces":{"caveat":{"family":"Caveat","href":"https://fonts.googleapis.com/css2?family=Caveat:wght@400..700&display=swap"},"nunito-sans":{"family":"Nunito Sans","href":"https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;600;700&display=swap"}},"designSystems":[]}, ensure_ascii=False))
