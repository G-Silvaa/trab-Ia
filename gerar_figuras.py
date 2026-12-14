"""
Gera todas as figuras da apresentação de K-Médias.

Uso:
    .venv/bin/python gerar_figuras.py                  # usa a foto de exemplo do scikit-learn
    .venv/bin/python gerar_figuras.py minha_foto.jpg   # usa uma foto sua na compressão

As figuras são salvas na pasta "figuras/".
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from PIL import Image
from sklearn.cluster import KMeans, DBSCAN
from sklearn.datasets import load_sample_image, make_blobs, make_circles, make_moons
from sklearn.metrics import silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

SAIDA = Path(__file__).parent / "figuras"
SAIDA.mkdir(exist_ok=True)

# Estilo pensado para slides: fontes grandes, fundo branco, sem poluição
CORES = ["#2563eb", "#e11d48", "#16a34a", "#f59e0b", "#7c3aed", "#0891b2"]
plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 13,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def cores_de(rotulos):
    return [CORES[r % len(CORES)] if r >= 0 else "#9ca3af" for r in rotulos]


def limpar_eixos(ax):
    ax.set_xticks([])
    ax.set_yticks([])


def salvar(fig, nome):
    caminho = SAIDA / nome
    fig.savefig(caminho, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  ok  {caminho.name}")


# ---------------------------------------------------------------------------
# K-Médias implementado "na mão", guardando o histórico de cada iteração.
# Serve para desenhar o passo a passo (o scikit-learn não expõe isso).
# ---------------------------------------------------------------------------
def kmeans_com_historico(X, centroides_iniciais, max_iter=50):
    centroides = np.array(centroides_iniciais, dtype=float)
    historico = []  # lista de (centroides, rotulos)
    for _ in range(max_iter):
        # Passo de ATRIBUIÇÃO: cada ponto vai para o centroide mais próximo
        distancias = np.linalg.norm(X[:, None, :] - centroides[None, :, :], axis=2)
        rotulos = distancias.argmin(axis=1)
        historico.append((centroides.copy(), rotulos.copy()))
        # Passo de ATUALIZAÇÃO: centroide = média dos pontos do grupo
        novos = np.array([
            X[rotulos == k].mean(axis=0) if np.any(rotulos == k) else centroides[k]
            for k in range(len(centroides))
        ])
        if np.allclose(novos, centroides):
            break
        centroides = novos
    return historico


def inercia(X, centroides, rotulos):
    return float(((X - centroides[rotulos]) ** 2).sum())


# ---------------------------------------------------------------------------
# Slide 2 — o problema: pontos sem rótulo -> pontos agrupados
# ---------------------------------------------------------------------------
def fig_problema():
    X, _ = make_blobs(n_samples=300, centers=3, cluster_std=1.0, random_state=7)
    km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    axes[0].scatter(X[:, 0], X[:, 1], c="#6b7280", s=22, alpha=0.8)
    axes[0].set_title("Dados sem rótulo")
    axes[1].scatter(X[:, 0], X[:, 1], c=cores_de(km.labels_), s=22, alpha=0.8)
    axes[1].scatter(*km.cluster_centers_.T, c="black", marker="X", s=220,
                    edgecolors="white", linewidths=1.5)
    axes[1].set_title("Grupos encontrados pelo K-Médias")
    for ax in axes:
        limpar_eixos(ax)
    salvar(fig, "slide02_problema.png")


# ---------------------------------------------------------------------------
# Slide 6 — passo a passo (figura estática + animação GIF)
# ---------------------------------------------------------------------------
def dados_passo_a_passo():
    X, _ = make_blobs(n_samples=240, centers=[[-4, 0], [3, 4], [3, -3]],
                      cluster_std=1.1, random_state=3)
    # Centroides iniciais propositalmente ruins (todos de um lado),
    # para o movimento ficar bem visível ao longo das iterações.
    iniciais = [[-6, 5], [-5, 4], [-4, 6]]
    return X, kmeans_com_historico(X, iniciais)


def fig_passo_a_passo():
    X, hist = dados_passo_a_passo()
    n = len(hist)
    escolhidas = [0, 1, 2, n - 1] if n > 3 else list(range(n))
    titulos = {0: "Início", n - 1: f"Final (convergiu na iteração {n - 1})"}

    fig, axes = plt.subplots(1, len(escolhidas), figsize=(4.4 * len(escolhidas), 4.6))
    for ax, i in zip(axes, escolhidas):
        centroides, rotulos = hist[i]
        ax.scatter(X[:, 0], X[:, 1], c=cores_de(rotulos), s=16, alpha=0.65)
        # rastro dos centroides até essa iteração
        trilha = np.array([h[0] for h in hist[: i + 1]])
        for k in range(trilha.shape[1]):
            ax.plot(trilha[:, k, 0], trilha[:, k, 1], "--", color="black", lw=1, alpha=0.6)
        ax.scatter(*centroides.T, c=CORES[: len(centroides)], marker="X", s=260,
                   edgecolors="black", linewidths=1.8, zorder=5)
        ax.set_title(titulos.get(i, f"Iteração {i}"))
        limpar_eixos(ax)
    salvar(fig, "slide06_passo_a_passo.png")
    print(f"      (o algoritmo levou {n - 1} iterações)")


def gif_passo_a_passo():
    """Alterna as duas etapas: ATRIBUIR pontos e MOVER centroides."""
    X, hist = dados_passo_a_passo()
    quadros = []  # (centroides, rotulos, texto)
    quadros.append((hist[0][0], None, "Início: K = 3 centroides aleatórios"))
    for i, (c, r) in enumerate(hist):
        quadros.append((c, r, f"Iteração {i + 1}: cada ponto vai para o centroide mais próximo"))
        if i + 1 < len(hist):
            quadros.append((hist[i + 1][0], r, f"Iteração {i + 1}: centroides vão para a média do grupo"))
    quadros.append((hist[-1][0], hist[-1][1], "Convergiu: nada mais muda"))

    fig, ax = plt.subplots(figsize=(7, 6))

    def desenhar(j):
        ax.clear()
        c, r, texto = quadros[j]
        cores = "#9ca3af" if r is None else cores_de(r)
        ax.scatter(X[:, 0], X[:, 1], c=cores, s=20, alpha=0.7)
        ax.scatter(*c.T, c=CORES[: len(c)], marker="X", s=320,
                   edgecolors="black", linewidths=2, zorder=5)
        ax.set_title(texto, fontsize=12)
        ax.set_xlim(X[:, 0].min() - 3, X[:, 0].max() + 1.5)
        ax.set_ylim(X[:, 1].min() - 1.5, X[:, 1].max() + 2.5)
        limpar_eixos(ax)

    anim = FuncAnimation(fig, desenhar, frames=len(quadros))
    caminho = SAIDA / "slide06_animacao.gif"
    anim.save(caminho, writer=PillowWriter(fps=1))
    plt.close(fig)
    print(f"  ok  {caminho.name}")


# ---------------------------------------------------------------------------
# Slide 8 — inicialização ruim vs K-means++
# ---------------------------------------------------------------------------
def fig_inicializacao():
    X, _ = make_blobs(n_samples=400, centers=[[-5, 5], [5, 5], [-5, -5], [5, -5]],
                      cluster_std=1.2, random_state=1)
    # Inicialização ruim: dois centroides no mesmo grupo, nenhum em outro
    ruim = [[-6, 5], [-4, 5], [5, 5], [0, -5]]
    hist_ruim = kmeans_com_historico(X, ruim)
    c_ruim, r_ruim = hist_ruim[-1]

    km = KMeans(n_clusters=4, init="k-means++", n_init=1, random_state=0).fit(X)

    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    paineis = [
        (axes[0], c_ruim, r_ruim, "Inicialização ruim", inercia(X, c_ruim, r_ruim), np.array(ruim)),
        (axes[1], km.cluster_centers_, km.labels_, "K-means++", km.inertia_, None),
    ]
    for ax, c, r, nome, J, iniciais in paineis:
        ax.scatter(X[:, 0], X[:, 1], c=cores_de(r), s=16, alpha=0.65)
        if iniciais is not None:
            ax.scatter(*iniciais.T, facecolors="none", edgecolors="black", s=200,
                       linewidths=1.5, label="centroides iniciais")
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), fontsize=11, frameon=False)
        ax.scatter(*c.T, c="black", marker="X", s=240, edgecolors="white", linewidths=1.5)
        ax.set_title(f"{nome}\ninércia = {J:,.0f}".replace(",", "."))
        limpar_eixos(ax)
    salvar(fig, "slide08_inicializacao.png")


# ---------------------------------------------------------------------------
# Slide 9 — como escolher K: cotovelo e silhueta
# ---------------------------------------------------------------------------
def fig_escolha_k():
    X, _ = make_blobs(n_samples=500, centers=4, cluster_std=1.0, random_state=42)
    ks = list(range(1, 11))
    inercias, silhuetas = [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(X)
        inercias.append(km.inertia_)
        silhuetas.append(silhouette_score(X, km.labels_) if k > 1 else np.nan)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.6))
    axes[0].scatter(X[:, 0], X[:, 1], c="#6b7280", s=12, alpha=0.7)
    axes[0].set_title("Dados (quantos grupos?)")
    limpar_eixos(axes[0])

    axes[1].plot(ks, inercias, "o-", color=CORES[0], lw=2.5, ms=8)
    axes[1].plot(4, inercias[3], "o", ms=20, mfc="none", mec=CORES[1], mew=2.5)
    axes[1].annotate("cotovelo\n(K = 4)", (4, inercias[3]), xytext=(6, inercias[1]),
                     arrowprops=dict(arrowstyle="->", color=CORES[1], lw=2),
                     color=CORES[1], fontweight="bold")
    axes[1].set_title("Método do cotovelo")
    axes[1].set_xlabel("K (número de grupos)")
    axes[1].set_ylabel("Inércia")
    axes[1].set_xticks(ks)

    axes[2].plot(ks, silhuetas, "o-", color=CORES[2], lw=2.5, ms=8)
    melhor = int(np.nanargmax(silhuetas))
    axes[2].plot(ks[melhor], silhuetas[melhor], "o", ms=20, mfc="none", mec=CORES[1], mew=2.5)
    axes[2].annotate(f"maior silhueta\n(K = {ks[melhor]})", (ks[melhor], silhuetas[melhor]),
                     xytext=(ks[melhor] + 2, silhuetas[melhor] - 0.12),
                     arrowprops=dict(arrowstyle="->", color=CORES[1], lw=2),
                     color=CORES[1], fontweight="bold")
    axes[2].set_title("Coeficiente de silhueta")
    axes[2].set_xlabel("K (número de grupos)")
    axes[2].set_ylabel("Silhueta média")
    axes[2].set_xticks(ks)
    salvar(fig, "slide09_escolha_k.png")


# ---------------------------------------------------------------------------
# Slides 10 e 11 — limitações e alternativas
# ---------------------------------------------------------------------------
def conjuntos_dificeis():
    luas, _ = make_moons(n_samples=400, noise=0.06, random_state=0)
    aneis, _ = make_circles(n_samples=400, factor=0.45, noise=0.05, random_state=0)
    X, _ = make_blobs(n_samples=400, centers=3, random_state=170)
    elipses = X @ np.array([[0.6, -0.64], [-0.4, 0.85]])  # estica os grupos
    return luas, aneis, elipses


def fig_limitacoes():
    luas, aneis, elipses = conjuntos_dificeis()
    casos = [(luas, 2, "Formato de lua"), (aneis, 2, "Anéis"), (elipses, 3, "Grupos alongados")]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    for ax, (X, k, nome) in zip(axes, casos):
        km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(X)
        ax.scatter(X[:, 0], X[:, 1], c=cores_de(km.labels_), s=16, alpha=0.75)
        ax.scatter(*km.cluster_centers_.T, c="black", marker="X", s=200,
                   edgecolors="white", linewidths=1.5)
        ax.set_title(f"{nome}: K-Médias erra")
        limpar_eixos(ax)
    salvar(fig, "slide10_limitacoes.png")


def fig_alternativas():
    luas, _, elipses = conjuntos_dificeis()
    luas_esc = StandardScaler().fit_transform(luas)

    linhas = [
        ("Luas", luas,
         ("K-Médias", KMeans(n_clusters=2, n_init=10, random_state=0).fit_predict(luas)),
         ("DBSCAN", DBSCAN(eps=0.3, min_samples=5).fit_predict(luas_esc))),
        ("Alongados", elipses,
         ("K-Médias", KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(elipses)),
         ("GMM", GaussianMixture(n_components=3, covariance_type="full",
                                 random_state=0).fit_predict(elipses))),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 9))
    for i, (nome, X, (n1, r1), (n2, r2)) in enumerate(linhas):
        for j, (metodo, r) in enumerate([(n1, r1), (n2, r2)]):
            ax = axes[i, j]
            ax.scatter(X[:, 0], X[:, 1], c=cores_de(r), s=14, alpha=0.75)
            marca = "  ✗" if j == 0 else "  ✓"
            ax.set_title(f"{metodo}{marca}", color="#b91c1c" if j == 0 else "#15803d")
            limpar_eixos(ax)
        axes[i, 0].set_ylabel(nome, fontsize=14, fontweight="bold")
    salvar(fig, "slide11_alternativas.png")


# ---------------------------------------------------------------------------
# Slide 12 — compressão de imagem
# ---------------------------------------------------------------------------
def carregar_imagem(caminho=None, lado_max=640):
    if caminho:
        img = Image.open(caminho).convert("RGB")
        img.thumbnail((lado_max, lado_max))
        return np.asarray(img)
    return load_sample_image("china.jpg")


def fig_compressao(caminho=None):
    img = carregar_imagem(caminho)
    pixels = img.reshape(-1, 3).astype(float) / 255.0
    rng = np.random.default_rng(0)
    amostra = pixels[rng.choice(len(pixels), size=min(10_000, len(pixels)), replace=False)]

    ks = [2, 8, 16]
    fig, axes = plt.subplots(1, len(ks) + 1, figsize=(18, 4.2))
    n_cores_orig = len(np.unique(img.reshape(-1, 3), axis=0))
    axes[0].imshow(img)
    axes[0].set_title(f"Original\n({n_cores_orig:,} cores)".replace(",", "."))
    for ax, k in zip(axes[1:], ks):
        km = KMeans(n_clusters=k, n_init=4, random_state=0).fit(amostra)
        rotulos = km.predict(pixels)
        comprimida = km.cluster_centers_[rotulos].reshape(img.shape)
        ax.imshow(comprimida)
        ax.set_title(f"K = {k}\n({k} cores)")
    for ax in axes:
        ax.axis("off")
    salvar(fig, "slide12_compressao.png")


# ---------------------------------------------------------------------------
# Exemplo feito "na mão": 8 pontos, K = 3, distância euclidiana
# ---------------------------------------------------------------------------
PONTOS_EXEMPLO = np.array([[2, 10], [2, 5], [8, 4], [5, 8], [7, 5], [6, 4], [1, 2], [4, 9]], dtype=float)
CENTROIDES_EXEMPLO = [[2, 10], [5, 8], [1, 2]]  # sorteados: P1, P4 e P7


def _plano(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_xticks(range(0, 11))
    ax.set_yticks(range(0, 12))
    ax.grid(True, color="#e5e7eb", lw=1)
    ax.set_axisbelow(True)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_aspect("equal")


def _rotular(ax, deslocamento=(0.25, 0.25)):
    for i, (x, y) in enumerate(PONTOS_EXEMPLO):
        ax.annotate(f"P{i + 1}", (x, y), xytext=(x + deslocamento[0], y + deslocamento[1]),
                    fontsize=12, fontweight="bold", color="#374151")


def fig_exemplo_manual():
    X = PONTOS_EXEMPLO
    hist = kmeans_com_historico(X, CENTROIDES_EXEMPLO)

    # Início: pontos cinza e os 3 centroides sorteados
    fig, ax = plt.subplots(figsize=(6.2, 6.6))
    _plano(ax)
    ax.scatter(X[:, 0], X[:, 1], c="#6b7280", s=90, zorder=3)
    c0 = np.array(CENTROIDES_EXEMPLO)
    ax.scatter(*c0.T, c=CORES[:3], marker="X", s=420, edgecolors="black", linewidths=1.8, zorder=4)
    for k, (x, y) in enumerate(c0):
        ax.annotate(f"C{k + 1}", (x, y), xytext=(x - 0.95, y - 0.75), fontsize=13,
                    fontweight="bold", color=CORES[k])
    _rotular(ax)
    ax.set_title("Início: 8 pontos e 3 centroides sorteados")
    salvar(fig, "exemplo_inicio.png")

    # Final: clusters coloridos, centroides na média e o caminho percorrido
    centroides, rotulos = hist[-1]
    fig, ax = plt.subplots(figsize=(6.2, 6.6))
    _plano(ax)
    ax.scatter(X[:, 0], X[:, 1], c=cores_de(rotulos), s=90, zorder=3)
    trilha = np.array([h[0] for h in hist])
    for k in range(3):
        ax.plot(trilha[:, k, 0], trilha[:, k, 1], "--", color=CORES[k], lw=1.5, alpha=0.8, zorder=2)
    ax.scatter(*centroides.T, c=CORES[:3], marker="X", s=420, edgecolors="black", linewidths=1.8, zorder=4)
    _rotular(ax)
    ax.set_title(f"Final: convergiu na iteração {len(hist)}")
    salvar(fig, "exemplo_final.png")


if __name__ == "__main__":
    foto = sys.argv[1] if len(sys.argv) > 1 else None
    print(f"Gerando figuras em {SAIDA}/")
    fig_problema()
    fig_passo_a_passo()
    gif_passo_a_passo()
    fig_inicializacao()
    fig_escolha_k()
    fig_limitacoes()
    fig_alternativas()
    fig_compressao(foto)
    fig_exemplo_manual()
    print("Pronto!")
