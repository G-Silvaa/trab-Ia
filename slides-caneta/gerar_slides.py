"""Gera os slides no estilo caneta/tablet. Uso: python gerar_slides.py Caveat.ttf [url_da_imagem]"""
import json, math, random, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

random.seed(7)
OUT = Path(__file__).parent / "project"
IMG = sys.argv[2] if len(sys.argv) > 2 else "simulador.png"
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
def slide(i, corpo, nota): (OUT / "slides" / f"{i}.html").write_text(f'<section id="{i}">\n{PAPEL}\n{corpo}\n<aside>{nota}</aside>\n</section>\n')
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
"Bom dia! Nosso tema é o K-Médias, ou K-Means: um algoritmo que junta dados parecidos em K grupos sem que ninguém diga antes qual é o grupo de cada um.")

# 2 site
slide("simulador", f'''{titulo("Vendo o K-Médias funcionar")}
<img src="{IMG}" alt="Tela do simulador com 8 pontos separados em 3 clusters, cada um ligado ao seu centroide" width="1174" height="660" style="position:absolute;left:128px;top:228px;width:1174px;height:660px;object-fit:contain;border:3px solid {INK}">
<div style="position:absolute;left:1362px;top:228px;width:430px;display:flex;flex-direction:column;gap:30px">
<p class="sub" style="color:{AZ}">1. Os pontos</p>
<p class="sub" style="color:{VM}">2. Cada um vai para o centroide mais perto</p>
<p class="sub" style="color:{VD}">3. O centroide anda para a média</p>
<p class="sub">4. Repete até parar</p>
</div>
<p class="corpo" style="position:absolute;left:128px;top:912px;width:1660px">Acesse: <b>[link da Vercel]</b></p>''',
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

# 6 media
def seta(a, b, cor):
    t = math.atan2(b[1]-a[1], b[0]-a[0]); a = (a[0]+20*math.cos(t), a[1]+20*math.sin(t)); b = (b[0]-26*math.cos(t), b[1]-26*math.sin(t))
    return risco(*a, *b, cor, 5, 1) + "".join(risco(*b, b[0]-20*math.cos(t+q), b[1]-20*math.sin(t+q), cor, 5, .5) for q in (.5, -.5))
novo, k1 = rodadas[1]["c"], rodadas[0]["k"]
pts = "".join(bola(X(x), Y(y), 11, COR[k1[i]]) for i, (x, y) in enumerate(P))
for i, (dx, dy) in enumerate([(-24,12),(18,10),(18,10),(20,-6),(18,10),(18,20),(20,20),(-18,-4)]):
    pts += txt(X(P[i][0])+dx, Y(P[i][1])+dy, f"P{i+1}", 38, COR[k1[i]], "end" if dx < 0 else "start")
mov = xis(X(2), Y(10), AZ) + txt(X(2)+32, Y(10)+12, "C1 (2, 10)", 46, AZ)
for j in (1, 2):
    a, b = (X(C[j][0]), Y(C[j][1])), (X(novo[j][0]), Y(novo[j][1]))
    mov += seta(a, b, COR[j]) + xis(*b, COR[j]) + volta(*b, 34, 30, COR[j]) + txt(b[0]+46, b[1]+12, f"C{j+1} {par(novo[j])}", 46, COR[j])
g2 = [P[i] for i in range(8) if k1[i] == 1]
conta = lambda e: "(" + " + ".join(str(p[e]) for p in g2) + f") ÷ {len(g2)} = <b>{num(novo[1][e])}</b>"
slide("media", f'''{titulo("O centroide anda para a média")}
{svg(W, H, eixos, "Eixos x e y desenhados à caneta, de 0 a 10", "left:128px;top:208px")}
{svg(W, H, pts, "Os 8 pontos na cor do seu grupo: P1 azul; P3, P4, P5, P6 e P8 vermelhos; P2 e P7 verdes", "left:128px;top:208px")}
{svg(W, H, mov, "Setas: C2 vai de (5, 8) para (6, 6) e C3 vai de (1, 2) para (1,5; 3,5). C1 fica em (2, 10)", "left:128px;top:208px")}
<div style="position:absolute;left:1270px;top:262px;width:522px;display:flex;flex-direction:column;gap:14px">
<h3 style="color:{VM}">C2: média de 5 pontos</h3>
<p class="corpo">P3, P4, P5, P6 e P8</p>
<p class="conta">x = {conta(0)}</p>
<p class="conta">y = {conta(1)}</p>
<p class="sub" style="color:{VM}">(5, 8) → {par(novo[1])}</p>
<h3 style="color:{VD};padding-top:28px">C3: média de P2 e P7</h3>
<p class="sub" style="color:{VD}">(1, 2) → {par(novo[2])}</p>
<h3 style="color:{AZ};padding-top:28px">C1: só tem o P1</h3>
<p class="sub" style="color:{AZ}">(2, 10), não muda</p>
</div>''',
"Agora cada centroide vai para a média dos pontos do seu grupo. O C2 ficou com cinco pontos: somamos os x e dividimos por 5, dá 6; somamos os y e dividimos por 5, também dá 6. Então ele sai de (5, 8) e vai para (6, 6). O C3 vai para o meio entre P2 e P7. O C1 só tem o P1, então não sai do lugar. Reparem que agora o centroide não precisa mais estar em cima de um ponto.")

# 7 recalcula
R = rodadas[1]
tab2 = tabela(128, cols, ["Ponto","x","y","DC1","DC2","DC3","Mais perto"],
    [[f"P{i+1}" for i in range(8)], [str(p[0]) for p in P], [str(p[1]) for p in P]]
    + [[pinta(br(d[j]), j) if R["k"][i] == j else br(d[j]) for i, d in enumerate(R["d"])] for j in range(3)]
    + [[pinta(f"C{k+1}", k) for k in R["k"]]])
L = sum(cols)
marca = "".join(volta(L-cols[-1]/2, RH*(i+1.5), 40, 24, COR[k], 3.5) for i, k in enumerate(R["k"]))
yl = RH*8
marca += curva([(20,yl-6),(L/2,yl-8),(L+2,yl-6),(L+12,yl+6),(L+13,yl+RH/2),(L+12,yl+RH-4),(L+2,yl+RH+8),(L/2,yl+RH+10),(0,yl+RH+8),(-11,yl+RH-4),(-13,yl+RH/2),(-11,yl+6),(2,yl-7),(40,yl-10)], "#D9660A", 6)
marca = f'<g transform="translate(20 0)">{marca}</g>'
cen2 = tabela(1300, [232,130,130], ["Centroide","x","y"], [[pinta(f"C{k+1}", k) for k in range(3)], [num(c[0]) for c in R["c"]], [num(c[1]) for c in R["c"]]])
a, b = rodadas[0]["d"][7], R["d"][7]
slide("recalcula", f'''{titulo("Iteração 2: recalcula, e o P8 muda")}
{tab2}
{svg(L+60, RH*9+40, marca, "Círculos no centroide mais perto de cada ponto e destaque na linha do P8, que mudou de grupo", f"left:108px;top:{TOP}px")}
{cen2}
<div style="position:absolute;left:1300px;top:500px;width:492px;display:flex;flex-direction:column;gap:10px">
<h3 style="color:#B4530A">P8 (4, 9)</h3>
<p class="corpo">Antes: C2 estava a {br(a[1])}</p>
<p class="corpo">Agora: C2 está a {br(b[1])}</p>
<p class="corpo">C1 continua a {br(b[0])}</p>
<p class="sub">P8 vai para o <span style="color:{AZ}">C1</span></p>
</div>
<p class="sub" style="position:absolute;left:128px;top:842px;width:1664px">Algum ponto mudou? <span style="color:#B4530A">Sim.</span> Então faz mais uma iteração.</p>''',
"Como os centroides mudaram de lugar, todas as distâncias precisam ser recalculadas com a mesma fórmula. Quase tudo ficou igual, mas olhem o P8: antes o C2 estava a 1,41 dele; agora que o C2 foi para (6, 6), está a 3,61. O C1 continua a 2,24, então o P8 troca do C2 para o C1. Como um ponto mudou de grupo, as médias mudam de novo e precisamos de mais uma iteração.")

# 8 repete
MU, MX, MY = 33, lambda v: 26+v*33, lambda v: 384-v*33
blocos = ""
for n, q in enumerate(rodadas):
    g = risco(26, 390, 26, 14, w=3.5) + risco(20, 384, 392, 384, w=3.5)
    g += "".join(risco(MX(p[0]), MY(p[1]), MX(q["c"][k][0]), MY(q["c"][k][1]), COR[k], 2.5, .8) for p, k in zip(P, q["k"]) if math.dist(p, q["c"][k]) > .1)
    g += "".join(bola(MX(p[0]), MY(p[1]), 9, COR[k]) for p, k in zip(P, q["k"]))
    g += "".join(xis(MX(c[0]), MY(c[1]), COR[j], 12) for j, c in enumerate(q["c"]))
    for i in q["mudou"]:
        g += volta(MX(P[i][0]), MY(P[i][1]), 25, 23, "#D9660A", 5) + txt(MX(P[i][0])+30, MY(P[i][1])-14, f"P{i+1}", 42, "#B4530A")
    t = "Primeiros grupos" if n == 0 else f"P{q['mudou'][0]+1} foi para o C1" if q["mudou"] else "Ninguém mudou: parou!"
    x = 128 + n*421; cx = f"position:absolute;left:{x}px;width:400px;white-space:nowrap"
    blocos += f'''<h3 style="{cx};top:232px">Iteração {n+1}</h3>
{svg(400, 400, g, f"Iteração {n+1}: {t}", f"left:{x}px;top:304px")}
<p class="conta" style="{cx};top:716px;color:{VD if n == 3 else "#B4530A" if n else INK}">{t}</p>
'''
F = rodadas[-1]
fim = "".join(f'<p class="conta" style="position:absolute;left:{128+j*561}px;top:876px;width:540px;color:{COR[j]}"><b>C{j+1} {par(F["c"][j])}:</b> ' + ", ".join(f"P{i+1}" for i in range(8) if F["k"][i] == j) + "</p>\n" for j in range(3))
slide("repete", f'''{titulo("Repete até ninguém mudar")}
{blocos}<p class="corpo" style="position:absolute;left:128px;top:812px;width:1664px"><b>Grupos finais</b></p>
{fim}''',
"Cada quadro é uma iteração. Na 1, os primeiros grupos. Na 2, o P8 trocou para o C1. As médias mudaram de novo e, na 3, o P4 também trocou para o C1. Recalculamos mais uma vez e, na 4, nenhum ponto mudou de grupo. Se ninguém muda, as médias também não mudam, então o algoritmo convergiu e para.")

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
ids = ["capa", "simulador", "plano", "distancias", "tabela", "media", "recalcula", "repete"]
(OUT / "deck.json").write_text(json.dumps({"v":5,"attachments":{},"createdOnFiles":{"v":1,"at":"2026-12-16T16:11:18Z"},"lists":"css","format":{"v":1,"shared":["project/deck.css"]},"title":"K-Médias na caneta","order":ids,"cover":"capa",
 "sections":{"s1":{"description":"Abertura e demonstração no simulador.","start":"capa"},"s2":{"before":None,"description":"Exemplo feito à mão com 8 pontos e 3 centroides.","start":"plano"}},
 "faces":{"caveat":{"family":"Caveat","href":"https://fonts.googleapis.com/css2?family=Caveat:wght@400..700&display=swap"},"nunito-sans":{"family":"Nunito Sans","href":"https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;600;700&display=swap"}},"designSystems":[]}, ensure_ascii=False))
