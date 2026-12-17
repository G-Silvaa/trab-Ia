# Trabalho de IA: K-Médias

Apresentação sobre o algoritmo **K-Médias (K-Means)** para a nota 4 da disciplina de Inteligência Artificial.

## Slides

📄 **[Ver a apresentação em PDF](slides-caneta.pdf)** (20 páginas; abre no navegador e dá para baixar)

## Simulador

[`site/index.html`](site/index.html) mostra o K-Médias passo a passo: dá para escolher quantos pontos e quantos clusters.

🔗 **[Abrir o simulador](https://trab-ia-site.vercel.app/)**

![Tela do simulador](slides-caneta/simulador.png)

## Conteúdo

| Caminho | O que é |
|---|---|
| [`overleaf/`](overleaf/) | Relatório em LaTeX (`main.tex` + figuras) para compilar no Overleaf |
| [`relatorio-overleaf.zip`](relatorio-overleaf.zip) | A pasta `overleaf/` compactada, para subir no Overleaf em *New Project > Upload Project* |
| [`nota-de-aula.pdf`](nota-de-aula.pdf) | Versão do relatório em HTML/PDF |
| [`nota-de-aula.html`](nota-de-aula.html) | Código-fonte da nota de aula (o PDF é gerado a partir dele pelo Chrome) |
| [`relatorio.md`](relatorio.md) | Primeira versão do relatório, mais curta |
| [`gerar_figuras.py`](gerar_figuras.py) | Script que gera todas as figuras da apresentação e do relatório |
| [`figuras/`](figuras/) | Figuras geradas (PNG e GIF) |
| [`slides-caneta.pdf`](slides-caneta.pdf) | Apresentação em PDF |
| [`slides-caneta/`](slides-caneta/) | Código-fonte da apresentação e o script que a gera |
| [`site/`](site/) | Simulador interativo do K-Médias |
| [`slides/`](slides/) | Código-fonte da primeira versão dos slides |
| [`slides.pdf`](slides.pdf) | Primeira versão dos slides em PDF |

## Como gerar as figuras

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python gerar_figuras.py                # usa a foto de exemplo do scikit-learn
.venv/bin/python gerar_figuras.py minha_foto.jpg # usa uma foto sua na compressão
```

As figuras são salvas em `figuras/`.

## Equipe

- José Genilton
- Aglis Silva
