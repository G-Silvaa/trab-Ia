# Trabalho de IA: K-Médias

Apresentação sobre o algoritmo **K-Médias (K-Means)** para a nota 4 da disciplina de Inteligência Artificial.

## Slides

[![Capa dos slides: K-Médias, agrupamento não supervisionado](figuras/slides_capa.png)](slides.pdf)

📄 **[Ver os slides em PDF](slides.pdf)** (15 páginas; abre no navegador e dá para baixar)

## Conteúdo

| Caminho | O que é |
|---|---|
| [`relatorio.md`](relatorio.md) | Relatório curto sobre o tema |
| [`gerar_figuras.py`](gerar_figuras.py) | Script que gera todas as figuras da apresentação e do relatório |
| [`figuras/`](figuras/) | Figuras geradas (PNG e GIF) |
| [`slides/`](slides/) | Código-fonte dos slides (HTML/CSS) |
| [`slides.pdf`](slides.pdf) | Slides exportados em PDF |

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
