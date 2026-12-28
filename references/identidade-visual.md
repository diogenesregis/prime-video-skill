# Identidade visual da Prime nos vídeos (medidas)

Tudo em 1080x1920 a 29,97 qps. Os números foram tirados dos vídeos aprovados. O código que desenha cada elemento está em `scripts/compoe.py`.

## Marca
- Azul Prime `#00509F`, azul-claro `#96BAE4`, cinza-claro `#F5F5F5` e quase preto `#0B0B0B`.
- Marinho dos fundos `#06213F`. O logo é navy `#062541` com o check verde.
- Logo branco para fundo escuro: `fonts/logo_branco.png`. Logo colorido: `fonts/logo_cor.png`.
- Fontes do Figma da agência: Inter e Syncopate. Nos scripts, a Inter é a **Inter Tight** (variável, `set_variation_by_axes([peso])`).
  - Pesos usados: 300 (texto), 450 (cargo), 500 (@), 600 (legenda) e 700 (destaque).
- Destaque azul: degradê vertical de `#8FC1FF` (topo) a `#3A86F0` (base) na palavra-chave, sempre em Inter Tight 700. O resto da linha vai em Inter Tight 300 branco.
- Instagram: @primeparacartorios. Assinatura do fim: "Tecnologia que entende / a rotina do cartório."

## Elementos (posição, tamanho, animação)

**Começo.** O 1º quadro já é a pessoa falando, em M ou C, com a legenda da 1ª palavra e a trilha num bumbo.
- Não tem título, vinheta, logo nem plano da sede antes da fala. O bloco `hook` do motor existe só para abrir projeto antigo.
- A 1ª palavra soa até 0,25 s depois do 1º quadro. Corte o respiro e o estalo de boca antes dela.
- O texto da CAPA fica na imagem de capa.

**Legenda.**
- Inter Tight 600, 46 px, branca, contorno preto de 2 px e sombra (raio 9, força 0,55).
- Até 2 linhas, linha de 56 px, centralizada, largura ≤780 px, base da última linha em y 1490.
- Entra em 4 quadros (sobe 8 px).
- **A palavra que está sendo falada fica em `#8FC1FF`**: mesma fonte e mesmo lugar, nada pula.
- Quebra por oração (vírgula e ponto), com até ~4,4 s por legenda.
- Linha não termina em artigo, preposição nem em "própria", "nossa" (lista `CURTAS`).
- A legenda começa no início do bloco da 1ª palavra, nunca no último quadro do plano anterior.

**Lower third (1ª aparição de quem fala, ~5,8 s).**
- Sombra escura suave atrás, em y 1080–1380, mais forte à esquerda.
- Linha azul-claro de 2 px em y 1236, que cresce até 320 px.
- Nome em Syncopate Bold 30 px, caixa alta, espaçamento 3, em y 1182.
- Cargo em Inter Tight 450, 32 px, em y 1250.
- Nome e cargo entram nos quadros 4 e 7 e saem a partir do quadro 160 (`LT_FIM`).
- Se a 1ª aparição durar menos de 2 s, use `LT_PLANO = 1`: o nome entra na 2ª, com tempo de ler. Nunca junto de uma tipografia.

**Placa de lugar (super).**
- Marinho `#06213F` com alfa 215 e barra azul-claro de 3 px à esquerda.
- Syncopate Bold 26 px, espaçamento 4, ex.: "GOIÂNIA · 2001".
- Fica em x 80, y 1190 (ou mais baixo, se cobrir algo). Entra crescendo da esquerda.

**Cartela de pergunta (só entrevista).**
- Fundo: o 1º quadro do plano seguinte, desfocado, escurecido e puxado pro marinho, com brilho azul embaixo à direita e um empurrão lento de 1,00 a 1,035.
- No topo, linha fina branca em y 300 (x 80, até 360 px) e "PRIME TECNOLOGIA" em Syncopate Bold 19 px, espaçamento 4, alinhado a x 1000.
- Pergunta em Inter Tight 74 px, linha de 90 px, x 80, centrada em y 860.
- Fica no ar o tempo de ler duas vezes: 1,6 s + 0,22 s por palavra, entre 3 e 4,2 s. A fala volta logo depois (≤0,2 s).

**Tipografia em tela cheia** (3 a 4 por minuto; `projeto.TIPOS`).
- **Fundo:** o próprio quadro, reduzido para 135x240, desfocado e ampliado, a 30%, somado a 35% de marinho, com vinheta e brilho azul.
- **Entrada:** o quadro escurece em 5 quadros. Se começa num corte, já entra desfocado.
- **Conteúdo:** só o FOCO da frase; o resto fica na legenda. Palavra curta que sobraria antes ou depois ("Tudo de forma", "Aqui,") entra na própria tipografia, senão pisca uma legenda de 0,2 s.
- **Tamanhos:** texto de apoio em Inter Tight 300, 72 px; palavra grande em 700 azul, 136–200 px. Altura da linha = 1,14 × tamanho, bloco centrado em y 880, x 80.
- **Animação:**
  - cada palavra entra no ataque da sílaba na voz (`tipos.py`);
  - palavra com "|" entra sílaba por sílaba;
  - "texto que salta": sobe 22 px com sobra ("back ease", 5 quadros).
- **Fim:** a tipografia não passa do fim do seu bloco.
- **Borda:** nenhuma linha passa de x 930 na faixa y 950–1536 nem de x 1000 fora dela. O `compoe.py` para se passar.

**Encerramento (5 s).**
- O último quadro da fala (já com filtro e zoom) desfoca e escurece pro marinho em 18 quadros.
- Logo branco com 460 px de largura em y 760, no quadro 14.
- "Tecnologia que entende / a rotina do cartório." em Inter Tight 300, 44 px, em y 1000, no quadro 20.
- "@primeparacartorios" em 500, 32 px, azul-claro, em y 1150, no quadro 24.
- Escurece no fim nos últimos 18 quadros.

## Cor e filtro
1. **Cor de documentário** (ffmpeg): `eq=contrast=1.08:saturation=0.87:gamma=0.965`, `colorbalance=rs=-0.04:bs=0.05:rm=-0.015:bm=0.02` e `curves m 0/0.015 0.5/0.49 1/0.985`.
2. **LUT da fala** (`cor.py`, `PERFIL_INT`): leva o *jeito* da entrevista do Bierley, com tom a/b a 60% e contraste. A exposição vai só 30% do caminho, porque sala clara e camisa branca não podem virar cinza.
3. **LUT de cada B-roll:** casada com a fala já graduada (média e desvio de L, a/b a 75%, croma). O joelho em L 76 evita estouro.
4. **Filtro elegante** (`filtro.py`, por cima de tudo, também na capa):
   - luz suave de +6% no rosto;
   - verde da planta mais oliva;
   - cenário a 80% de saturação, com a pele preservada;
   - sombra puxada pro petróleo e altos quentes;
   - S suave nos meios (0,34) e preto a 0,02;
   - branco com teto em 0,93 a partir de 0,66;
   - brilho quente nos altos;
   - vinheta de 0,55;
   - grão fino de 0,010.

   Meta: o 98º percentil de L abaixo de 92 em todo plano.
5. **Acerto de um plano só:** `CLAREIA` levanta plano escuro demais pro celular; `NEUTRO` tira o lilás ou o amarelo da camisa branca sem tocar na pele.

## Movimento e transição
- **Zoom lento:** 1,00 → 1,035 ao longo de cada plano (dele ou B-roll), centrado no rosto (L, M e C calculados de `ROSTO_FONTE`). Se um objeto encosta na borda, passe o `centro` do plano em cima dele, senão o zoom o corta.
- **Entrada do B-roll:** 5 quadros de "zoom com desfoque".
  - Zoom extra: +0,03, +0,07, +0,08, +0,04 e +0,015.
  - Desfoque: 2, 5, 5,5, 3 e 1,2 px.
  - Vem com whoosh rápido. A volta pro rosto é corte seco.
- **Batida principal** (`projeto.BATIDA`, uma por vídeo): flash branco de 0,42 caindo em 5 quadros, tremor de ±11/9 px em 7 quadros e impacto grave.

## Ilustração
Colagem de papel sobre o azul da marca (`references/ilustracao.md`). Já sai pronta: não recebe filtro, zoom lento nem o desfoque de entrada. O corte pra ela e o da volta são secos.

## Enquadramento
- **Recortes do 4K girado (2160x3840):**
  - L = quadro inteiro;
  - M = 1728x3072 (80%);
  - C = 1350x2400 (62,5%).
  - O rosto fica a ~1/3 da altura e centrado.
  - Exemplo do rapaz do suporte, rosto em (1200, 1440): M (336, 426), C (525, 600).
- **Sequência:** alterne L/M/C a cada emenda. Aproxime (C) na frase de peso e na piada; abra (L) para respirar.
- **Plano novo:** começa com o assunto inteiro. Personagem dos pés à cabeça ou da cintura pra cima; placa, logo e tela inteiros.

## Capa
- **Fundo:** quadro do close C de quem fala, com a mesma cor e o mesmo filtro. Boca fechada, olhando pra câmera; procure nas pausas entre frases.
- **Escurecimento:** no topo, até 22% da altura, e do meio pra baixo (46% → 76%), puxado pro marinho, porque a camisa branca apaga o texto.
- **Topo:** linha fina + "PRIME TECNOLOGIA".
- **Texto da CAPA:** Inter Tight 78 px, linha de 96 px, x 80, a partir de y 1150, com a palavra-chave em azul.
- **Limites:** dentro da grade 4:5 do perfil (y 285–1635) e fora da faixa dos ícones (x ≤ 930).
