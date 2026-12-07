# K-Médias: Agrupamento Não Supervisionado

**Disciplina:** Inteligência Artificial · **Professor:** Amauri
**Equipe:** José Genilton e Aglis Silva
**Data da apresentação:** 18 de dezembro de 2026

---

## 1. Introdução

Em muitos problemas reais temos dados, mas não temos rótulos que digam a qual categoria cada exemplo pertence. Uma loja conhece o histórico de compras dos clientes, mas ninguém classificou esses clientes em perfis. Nesses casos usamos **aprendizado não supervisionado**: o algoritmo procura sozinho uma estrutura nos dados.

O **K-Médias** (*K-Means*) é o algoritmo de agrupamento (*clustering*) mais conhecido. Ele divide um conjunto de pontos em **K grupos**, de forma que pontos do mesmo grupo fiquem próximos entre si. Cada grupo é representado pelo seu **centroide**, que é a média dos pontos do grupo, e daí vem o nome do método.

É importante não confundir K-Médias com KNN (*K-Nearest Neighbors*). O KNN é um método **supervisionado** de classificação, que usa exemplos rotulados. O K-Médias é **não supervisionado** e não usa rótulo nenhum.

![Dados sem rótulo e grupos encontrados pelo K-Médias](figuras/slide02_problema.png)

## 2. O algoritmo

O algoritmo clássico, conhecido como **algoritmo de Lloyd**, segue quatro passos:

1. **Inicializar:** escolher K centroides iniciais.
2. **Atribuir:** associar cada ponto ao centroide mais próximo, pela distância euclidiana.
3. **Atualizar:** recalcular cada centroide como a média dos pontos atribuídos a ele.
4. **Repetir** os passos 2 e 3 até que nenhum ponto mude de grupo.

A figura abaixo mostra o algoritmo partindo de centroides mal posicionados, todos no canto superior esquerdo. A cada iteração eles se deslocam em direção aos grupos, e o algoritmo converge na quarta iteração.

![Iterações do K-Médias](figuras/slide06_passo_a_passo.png)

## 3. Formulação matemática e convergência

Dado um conjunto de pontos e K grupos $C_1, \dots, C_K$ com centroides $\mu_1, \dots, \mu_K$, o K-Médias minimiza a **inércia**, também chamada de soma dos quadrados intra-grupo (WCSS):

$$
J = \sum_{k=1}^{K} \sum_{x \in C_k} \lVert x - \mu_k \rVert^2
$$

Os dois passos do algoritmo nunca aumentam $J$:

- No passo de **atribuição**, cada ponto passa para o centroide mais próximo, o que só pode diminuir a sua parcela em $J$.
- No passo de **atualização**, a média é exatamente o ponto que minimiza a soma das distâncias ao quadrado de um conjunto de pontos.

Como $J$ nunca aumenta e existe um número finito de formas de dividir $n$ pontos em K grupos, o algoritmo **sempre converge**. Porém ele converge para um **mínimo local**, que não é necessariamente o melhor agrupamento possível. Encontrar o mínimo global é um problema NP-difícil.

O custo de cada iteração é $O(n \cdot K \cdot d)$, em que $n$ é o número de pontos e $d$ o número de dimensões. Com $t$ iterações, o custo total é $O(n \cdot K \cdot d \cdot t)$. Por ser linear em $n$, o método escala bem para bases grandes.

## 4. Inicialização e K-means++

Como o algoritmo para num mínimo local, o resultado depende de onde os centroides começam. Na figura abaixo, à esquerda, dois centroides começam no mesmo grupo: o algoritmo converge, mas divide um grupo ao meio e une outros dois, com inércia de 5.938. À direita, com a inicialização K-means++, os quatro grupos são encontrados corretamente, com inércia de 1.136.

![Inicialização ruim comparada com K-means++](figuras/slide08_inicializacao.png)

O **K-means++** (Arthur e Vassilvitskii, 2007) escolhe o primeiro centroide ao acaso entre os pontos. Cada centroide seguinte é sorteado com probabilidade proporcional ao quadrado da distância até o centroide mais próximo já escolhido, o que tende a espalhar os centroides iniciais. Na prática também se roda o algoritmo várias vezes e se fica com o resultado de menor inércia (parâmetro `n_init` no scikit-learn).

## 5. Como escolher o K

O valor de K precisa ser definido antes de rodar o algoritmo. Não basta escolher o K com menor inércia, porque ela sempre diminui quando K aumenta e chega a zero quando K é igual ao número de pontos. Dois métodos comuns são:

- **Método do cotovelo:** traça-se a inércia em função de K e escolhe-se o ponto em que ela para de cair rapidamente.
- **Coeficiente de silhueta:** para cada ponto, compara a distância média aos pontos do próprio grupo ($a$) com a distância média ao grupo vizinho mais próximo ($b$), pela fórmula $s = (b - a) / \max(a, b)$. O valor vai de −1 a 1, e quanto maior, mais bem separados estão os grupos.

No exemplo abaixo, gerado com quatro grupos, os dois métodos indicam K = 4.

![Método do cotovelo e coeficiente de silhueta](figuras/slide09_escolha_k.png)

## 6. Limitações e alternativas

Como cada ponto é atribuído ao centroide mais próximo, a fronteira entre dois grupos é sempre uma reta (um hiperplano). Por isso o K-Médias:

- só encontra bem grupos aproximadamente esféricos e de tamanhos parecidos;
- erra em dados com formatos não convexos, como luas ou anéis, e em grupos alongados;
- é sensível a *outliers*, que deslocam a média;
- é sensível à escala das variáveis, então os dados devem ser normalizados antes;
- exige que K seja definido previamente.

![Casos em que o K-Médias falha](figuras/slide10_limitacoes.png)

Para esses casos existem alternativas:

- **DBSCAN:** agrupa pontos em regiões densas. Encontra grupos de qualquer formato, não precisa de K e marca *outliers* como ruído.
- **Modelos de Mistura de Gaussianas (GMM):** modelam cada grupo como uma distribuição gaussiana com formato de elipse e dão a probabilidade de cada ponto pertencer a cada grupo. O K-Médias pode ser visto como um caso particular do GMM com grupos esféricos e de mesma variância.

![DBSCAN e GMM nos casos em que o K-Médias falha](figuras/slide11_alternativas.png)

## 7. Aplicação: compressão de imagens

Uma aplicação direta do K-Médias é a **quantização de cores**. Cada pixel de uma imagem tem três valores (vermelho, verde e azul) e pode ser visto como um ponto em três dimensões. Rodando o K-Médias sobre esses pontos, os K centroides são as K cores que melhor representam a imagem. Depois cada pixel é substituído pela cor do seu centroide.

Na figura abaixo, uma foto com 96.615 cores diferentes foi reduzida a 2, 8 e 16 cores. Com 16 cores a imagem continua reconhecível, e cada pixel pode ser armazenado com 4 bits em vez de 24.

![Compressão de imagem com K-Médias](figuras/slide12_compressao.png)

## 8. Conclusão

O K-Médias é um algoritmo simples, rápido e fácil de interpretar, o que explica o seu uso amplo em segmentação de clientes, compressão de imagens e como etapa de pré-processamento em outros métodos. Ele alterna dois passos, atribuir e atualizar, e sempre converge, mas para um mínimo local. Por isso convém usar a inicialização K-means++ e escolher K com critérios como o cotovelo e a silhueta. Suas principais limitações são a suposição de grupos esféricos e a sensibilidade a *outliers* e à escala. Nesses casos, métodos como DBSCAN e GMM são mais adequados.

Todas as figuras deste relatório foram geradas pela equipe com o script `gerar_figuras.py`, disponível no repositório.

## Referências

- ARTHUR, D.; VASSILVITSKII, S. k-means++: the advantages of careful seeding. In: *Proceedings of the 18th Annual ACM-SIAM Symposium on Discrete Algorithms (SODA)*, 2007.
- BISHOP, C. M. *Pattern Recognition and Machine Learning*. Springer, 2006. Capítulo 9.
- GÉRON, A. *Mãos à Obra: Aprendizado de Máquina com Scikit-Learn, Keras e TensorFlow*. Alta Books.
- LLOYD, S. Least squares quantization in PCM. *IEEE Transactions on Information Theory*, v. 28, n. 2, p. 129–137, 1982.
- SCIKIT-LEARN. Clustering: K-Means. Documentação oficial. Disponível em: https://scikit-learn.org/stable/modules/clustering.html#k-means
