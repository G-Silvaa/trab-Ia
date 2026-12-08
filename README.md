# Trabalho de IA: K-Médias

Apresentação sobre o algoritmo **K-Médias (K-Means)** para a nota 4 da disciplina de Inteligência Artificial.

## Slides

### 1. K-Médias

![Slide 1: K-Médias](figuras/slides/01_capa.png)

### 2. Como agrupar dados sem saber os rótulos?

![Slide 2: Como agrupar dados sem saber os rótulos?](figuras/slides/02_problema.png)

### 3. Onde o K-Médias se encaixa

![Slide 3: Onde o K-Médias se encaixa](figuras/slides/03_tipos.png)

### 4. A ideia central

![Slide 4: A ideia central](figuras/slides/04_ideia.png)

### 5. O algoritmo em quatro passos

![Slide 5: O algoritmo em quatro passos](figuras/slides/05_algoritmo.png)

### 6. Passo a passo

![Slide 6: Passo a passo](figuras/slides/06_passos.png)

### 7. Vendo o algoritmo rodar

![Slide 7: Vendo o algoritmo rodar](figuras/slides/07_animacao.png)

### 8. O que o algoritmo minimiza

![Slide 8: O que o algoritmo minimiza](figuras/slides/08_matematica.png)

### 9. O começo muda o final

![Slide 9: O começo muda o final](figuras/slides/09_inicializacao.png)

### 10. Como escolher o K?

![Slide 10: Como escolher o K?](figuras/slides/10_escolha-k.png)

### 11. Onde o K-Médias falha

![Slide 11: Onde o K-Médias falha](figuras/slides/11_limitacoes.png)

### 12. Alternativas para esses casos

![Slide 12: Alternativas para esses casos](figuras/slides/12_alternativas.png)

### 13. Comprimindo uma imagem com K-Médias

![Slide 13: Comprimindo uma imagem com K-Médias](figuras/slides/13_compressao.png)

### 14. O que levar desta apresentação

![Slide 14: O que levar desta apresentação](figuras/slides/14_resumo.png)

### 15. Perguntas?

![Slide 15: Perguntas?](figuras/slides/15_perguntas.png)

> No slide 7 a figura é animada: veja o GIF em [`figuras/slide06_animacao.gif`](figuras/slide06_animacao.gif).

## Conteúdo

| Caminho | O que é |
|---|---|
| [`relatorio.md`](relatorio.md) | Relatório curto sobre o tema |
| [`gerar_figuras.py`](gerar_figuras.py) | Script que gera todas as figuras da apresentação e do relatório |
| [`figuras/`](figuras/) | Figuras geradas (PNG e GIF) |
| [`slides/`](slides/) | Código-fonte dos slides (HTML/CSS) |
| [`figuras/slides/`](figuras/slides/) | Slides exportados como imagem (PNG) |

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
