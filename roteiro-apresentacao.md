# Roteiro da apresentação: K-Médias

Minha parte: slides 1 a 12 (o que é o K-Médias, simulador e exemplo feito à mão).
Parte da dupla: slides 13 a 16 (K-means++). Combinar quem apresenta os slides 17 a 20 (escolha do K, limites, usos e resumo).

---

## 1. Conceitos para ter na ponta da língua

### O que é o K
O **K é o número de grupos** que a gente quer formar. Quem escolhe é a gente, antes de rodar o algoritmo.
No exemplo, **K = 3**, por isso temos 3 centroides: C1, C2 e C3.

> "O K é quantos grupos a gente quer. Aqui o K é 3, então são 3 grupos e 3 centroides."

Não confundir com o KNN: lá o K é o número de **vizinhos**; aqui é o número de **grupos**.

### O que é o centroide
O **centroide é o centro do grupo**, o X no desenho. Ele serve para duas coisas:
1. **Decidir o grupo de cada ponto:** cada ponto vai para o centroide mais perto.
2. **Resumir o grupo:** ele fica na média dos pontos do grupo, como um "ponto típico".

> "O centroide é o centro de cada grupo. Cada ponto vai para o centroide mais perto, e o centroide fica na média dos pontos do grupo. Por isso o nome é K-Médias."

### Aprendizado não supervisionado
Explicar comparando com o supervisionado:

> "Até agora na disciplina vimos muito aprendizado supervisionado: o modelo aprende com exemplos que já vêm com a resposta certa, como e-mails marcados como spam ou não spam. No K-Médias a gente só tem os dados, sem resposta nenhuma, e o algoritmo descobre sozinho quais são parecidos. Isso é o aprendizado não supervisionado."

Exemplo da loja: "É como uma loja que tem os dados de compra dos clientes, mas ninguém separou eles em perfis. O K-Médias encontra esses perfis sozinho."

### Por que os centroides começam sorteados
Porque **o algoritmo ainda não sabe onde estão os grupos**. Ele precisa de um ponto de partida e depois vai corrigindo a cada iteração.

> "No começo o algoritmo não sabe onde ficam os grupos. Então ele chuta uma posição para os centroides, sorteando alguns pontos. Não precisa ser uma posição boa, porque a cada iteração os centroides vão andando para a média até chegar no lugar certo."

Por que sortear entre os próprios pontos: assim o centroide já começa onde estão os dados, e não num lugar vazio.

### O que é uma iteração
**Cada rodada é uma iteração.** Uma rodada tem dois passos:
1. **Atribuição:** calcula as distâncias e cada ponto vai para o centroide mais perto.
2. **Atualização:** cada centroide vai para a média do seu grupo.

Toda iteração começa calculando as distâncias. É nesse cálculo que a gente descobre se precisa continuar:
- **Algum ponto mudou de grupo?** Recalcula as médias e faz mais uma iteração.
- **Ninguém mudou?** Para: o algoritmo **convergiu**.

| Iteração | O que aconteceu |
|---|---|
| 1 | Primeira divisão dos grupos; os centroides vão para a média |
| 2 | O **P8 mudou** de grupo, então continua |
| 3 | O **P4 mudou** de grupo, então continua |
| 4 | **Ninguém mudou**, então parou |

A iteração 4 também conta: é nela que a gente confere que acabou.

> "Cada iteração é uma rodada: calcula as distâncias e depois recalcula as médias. Se algum ponto mudou de grupo, faz outra rodada. Quando ninguém muda, para."

---

## 2. Roteiro slide por slide

### Slide 1: Capa
> "Olá, pessoal! Nosso tema é o K-Médias, ou K-Means em inglês. É um algoritmo que junta dados parecidos em grupos, sem ninguém dizer antes qual é o grupo de cada um."

Apresentar rapidamente a dupla.

### Slide 2: O que é o K-Médias?
> "Do lado esquerdo temos só os pontos. Ninguém disse a qual grupo cada um pertence. O K-Médias olha esses pontos e separa em grupos, que é o que aparece do lado direito.
>
> Isso se chama aprendizado não supervisionado: não existe resposta certa antes. Se tivéssemos e-mails já marcados como spam, aí seria supervisionado.
>
> O K é quantos grupos a gente quer, e quem escolhe somos nós. Aqui o K é 3. O 'Médias' vem do centroide, esse X, que é o centro do grupo e fica na média dos pontos dele.
>
> Só um cuidado: não confundam com o KNN. Ele também tem K no nome, mas é supervisionado."

### Slide 3: Simulador
> "Antes das contas, vou mostrar o algoritmo funcionando."

Abrir o simulador (trab-ia-site.vercel.app) com **8 pontos**, **3 clusters** e "Centros iniciais" em **Pontos sorteados**. Ir clicando em **Passo**:
> "Cada ponto vai para o centroide mais perto… agora o centroide anda para o meio dos pontos dele… repete… e parou, porque ninguém mudou mais de grupo."

Depois trocar para **60 pontos**:
> "Com mais dados funciona do mesmo jeito."

**Gancho para voltar aos slides** (deixar o simulador em 8 pontos e 3 clusters antes de sair):
> "No simulador o computador fez tudo rápido, e a gente só viu os pontos mudando de cor. Agora vamos fazer a mesma coisa à mão, com os mesmos 8 pontos e 3 grupos, para entender as contas que ele faz por trás."

### Slide 4: 8 pontos e 3 centroides
> "Aqui temos 8 pontos, cada um com x e y. Como queremos 3 grupos, sorteamos 3 desses pontos para serem os centroides iniciais: o P1 virou o C1, o P4 virou o C2 e o P7 virou o C3.
>
> Agora precisamos descobrir de qual centroide cada ponto está mais perto. Para isso, precisamos medir distância."

### Slide 5: Como medir a distância?
> "Para saber de qual centroide cada ponto está mais perto, a gente precisa medir a distância. E existe mais de uma forma de medir.
>
> Vou usar o mesmo exemplo nas três: do P3, que é (8, 4), até o C2, que é (5, 8). De um para o outro, andamos 3 no x e 4 no y."

Apontar para cada desenho:
> "A **euclidiana** é a linha reta, o caminho mais curto: 3² é 9, 4² é 16, somando dá 25, e a raiz de 25 é **5**.
>
> A **Manhattan** é como andar na cidade, pelos quarteirões. Não dá para cortar na diagonal, então soma os lados: 3 mais 4, **7**.
>
> A **Chebyshev** pega só o maior lado: entre 3 e 4, fica o **4**.
>
> No K-Médias usamos a euclidiana, porque ela combina com a média. Daqui para frente, todas as contas são com ela."

Se perguntarem "e se usar a Manhattan?":
> "Aí o centro certo deixa de ser a média e passa a ser a mediana. O método vira o K-Medianas."

### Slide 6: Tabela de distâncias (iteração 1)
> "Aqui está a distância de cada ponto até cada centroide. DC1 é a distância até o C1, DC2 até o C2 e DC3 até o C3.
>
> Um exemplo: o P3 é (8, 4) e o C1 é (2, 10). A conta dá 36 mais 36, que é 72, e a raiz de 72 é mais ou menos 8,49. Ou seja, o P3 está a 8,49 de distância do C1.
>
> Do C2 ele está a 5,00 e do C3 a 7,28. A menor é 5,00, então o P3 fica no grupo do C2. A última linha mostra o grupo de cada ponto."

Apontar a coluna do P3 na tabela enquanto fala.

### Slide 7: O centroide anda para a média
> "Agora cada centroide vai para a média dos pontos do seu grupo.
>
> O C2 ficou com 5 pontos. Somamos os x e dividimos por 5: dá 6. Somamos os y e dividimos por 5: também dá 6. Então o C2 sai de (5, 8) e vai para (6, 6).
>
> O C3 vai para o meio entre o P2 e o P7: (1,5; 3,5). O C1 só tem o P1, então não sai do lugar.
>
> Reparem que agora o centroide não precisa estar em cima de um ponto."

### Slide 8: Iteração 2, o P8 muda
> "Como os centroides mudaram de lugar, recalculamos todas as distâncias com a mesma fórmula.
>
> Olhem o P8: antes o C2 estava a 1,41 dele, mas agora que o C2 foi para (6, 6), está a 3,61. O C1 continua a 2,24, então o P8 troca do C2 para o C1.
>
> Um ponto mudou de grupo, então ainda não acabou: fazemos mais uma iteração."

### Slide 9: Nova média depois da iteração 2
> "Com o P8 no grupo do C1, as médias mudam. O C1 agora é a média de P1 e P8 e vai para (3; 9,5). O C2 perdeu o P8 e vai para (6,5; 5,25). O C3 ficou com os mesmos pontos, então não se mexe.
>
> O X cinza mostra onde o centroide estava antes."

### Slide 10: Iteração 3, o P4 muda
> "Recalculamos de novo, e desta vez quem muda é o P4. O C2 se afastou dele, de 2,24 para 3,13, e o C1 chegou mais perto, de 3,61 para 2,50. Então o P4 troca para o C1.
>
> Mudou um ponto, então fazemos mais uma iteração."

### Slide 11: Nova média depois da iteração 3
> "Agora o C1 é a média de P1, P4 e P8, e fica em (3,67; 9). O C2 ficou com P3, P5 e P6, e fica em (7; 4,33). O C3 continua igual.
>
> O 3,67 e o 4,33 estão arredondados, porque 11 dividido por 3 e 13 dividido por 3 não dão exato."

### Slide 12: Iteração 4, ninguém muda, parou!
> "Recalculamos mais uma vez e nenhum ponto trocou de grupo. Se ninguém troca, as médias também não mudam, então não adianta continuar. Dizemos que o algoritmo convergiu, e foram 4 iterações.
>
> Os grupos finais ficaram assim: C1 com P1, P4 e P8; C2 com P3, P5 e P6; e C3 com P2 e P7."

**Passagem para a dupla:**
> "Só que os centroides iniciais foram sorteados. E se o sorteio tivesse sido ruim? Isso quem vai mostrar é o/a [nome da dupla]."

**Dica:** nos slides de tabela (6, 8, 10 e 12), apontar na tela o ponto que está mudando.

---

## 3. Possíveis perguntas

### Sobre o conceito

**1. Qual a diferença entre K-Médias e KNN?**
O KNN é supervisionado: classifica um ponto novo olhando os rótulos dos vizinhos. O K-Médias é não supervisionado e não usa rótulo nenhum. No KNN o K é o número de vizinhos; no K-Médias, é o número de grupos.

**2. Por que é aprendizado não supervisionado?**
Porque os dados não têm resposta certa. Ninguém disse o grupo de cada ponto, e o algoritmo descobre sozinho.

**3. Quem escolhe o K?**
Nós, antes de rodar o algoritmo. Para ajudar a escolher existem o método do cotovelo e a silhueta, que estão na parte da minha dupla.

**4. Por que o nome é "Médias"?**
Porque o centroide de cada grupo é a média dos pontos dele.

### Sobre o algoritmo

**5. Por que os centroides começam sorteados?**
Porque no começo o algoritmo não sabe onde estão os grupos. Ele precisa de um ponto de partida, e depois vai corrigindo a cada iteração.

**6. O que é uma iteração?**
É uma rodada completa: calcula as distâncias, coloca cada ponto no grupo do centroide mais perto e move os centroides para a média.

**7. Quando o algoritmo para?**
Quando, numa iteração, nenhum ponto muda de grupo. Aí as médias também não mudam, e dizemos que ele convergiu.

**8. Ele sempre para?**
Sim, sempre converge. Mas pode parar num resultado que não é o melhor, dependendo do sorteio inicial. Isso a minha dupla mostra no K-means++.

**9. Por que o centroide pode ficar num lugar onde não tem ponto?**
Porque ele é a média dos pontos do grupo, e a média pode cair entre os pontos, como o (6, 6) do C2.

### Sobre a distância

**10. Por que usar a euclidiana e não a Manhattan?**
Porque ela combina com a média: a média é o ponto que deixa a soma das distâncias euclidianas ao quadrado a menor possível. Com a Manhattan, o centro certo seria a mediana, e o método vira o K-Medianas.

**11. Como você calculou o 8,49?**
É a distância do P3 (8, 4) até o C1 (2, 10): (2 − 8)² + (10 − 4)² = 36 + 36 = 72, e a raiz de 72 é mais ou menos 8,49.

**12. E se um ponto estiver à mesma distância de dois centroides?**
É raro acontecer. Quando acontece, o algoritmo escolhe um dos dois por uma regra fixa, normalmente o primeiro, e segue normalmente.

### Sobre o exemplo

**13. Por que o P8 mudou de grupo na iteração 2?**
Porque o C2 andou para (6, 6) e se afastou dele: a distância foi de 1,41 para 3,61. O C1 ficou mais perto, a 2,24.

**14. Por que o C1 não se mexeu na primeira iteração?**
Porque ele só tinha o P1 no grupo, e a média de um ponto só é o próprio ponto.

**15. Quantas iterações foram e quais os grupos finais?**
Foram 4 iterações. Os grupos ficaram C1 com P1, P4 e P8; C2 com P3, P5 e P6; e C3 com P2 e P7.

**Se cair uma pergunta que eu não sei:** não precisa inventar.
> "Boa pergunta. Isso a gente não aprofundou, mas acho que é [palpite]."

Ou passar para a dupla, se for sobre K-means++, escolha do K ou limitações.

---

## 4. Links e arquivos

- **Vídeo em português que usei como base** (João Henrique Gião Borges): https://www.youtube.com/watch?v=KN44-5oXZ7w
- **Aula original da Shokoufeh Mirzaei** (está nas referências): https://www.youtube.com/watch?v=_S5tvagaQRU
- **Simulador:** https://trab-ia-site.vercel.app
- **Slides:** `slides-caneta.pdf`
- **Relatório para o Overleaf:** `relatorio-overleaf.zip` (no Overleaf: New Project → Upload Project → Recompile → baixar o PDF)

## 5. Checklist antes de apresentar

- [ ] Deixar o simulador aberto numa aba antes de começar
- [ ] Combinar com a dupla quem apresenta os slides 17 a 20
- [ ] Ler a nota de aula (inércia, convergência e GMM) para as perguntas
- [ ] Gerar o PDF do relatório no Overleaf e enviar como o professor pedir
