# Ilustração em colagem de papel

Para quando ele **explica** algo que a câmera não filmou: uma diferença, um processo, o antes e o depois. Aprovada em 28/12/2026 ("ficou muito bom"). Não é enfeite: se um B-roll mostra o que ele diz, use o B-roll.

## A ideia vem antes do desenho
1. Escreva a frase dele e, embaixo, **o que quem assiste precisa ver** para entender sem o som.
2. Escolha **um objeto só**, do mundo real de quem assiste, que se transforma do começo ao fim. Trocar de objeto a cada frase vira apresentação de slides.
3. Mostre a **consequência**: o que muda na vida de quem assiste quando o objeto termina de se transformar.
4. Cada movimento cai **na palavra** que o descreve. Entre um movimento e outro, a cena quase para, com uma câmera lenta.
5. O 1º quadro já mostra o objeto inteiro. Nada entra pela metade nem sai cortado pela borda.

O que dá "cara de Claude" e foi evitado: ícone, seta, caixinha, texto explicativo em volta, brilho, degradê roxo, boneco, tela de aplicativo inventada, tudo entrando com a mesma animação.

## A arte
- **Colagem de papel sobre o azul da marca:** retícula de impressão, papel com textura, borda rasgada, sombra de verdade, letra de mão no que foi escrito à mão.
- **Peças do banco do Magnific** (vetor e foto), baixadas com a chave de quem edita. Buscar é grátis:
  ```
  python3 src/busca_arte.py vector stock/arte "old paper texture" "engraving border"
  ```
  Passe tudo pelo mesmo tratamento (`duotom`, `reticula`, `recorta_branco`), senão cada peça parece de um lugar diferente. Vetor de fundo branco sai com `recorta_branco`.
- **Texto da arte em português e coerente:** nome, número e data batem entre um papel e outro, e são inventados. Nunca dado de cliente.
- **Nada escrito atrás da legenda** (y 1290 a 1500). O pé escuro (`fazPe`) garante a leitura.
- **Tudo legível no celular:** se um texto importa, ele tem 60 px ou mais. Se não importa, é textura.

## Como se faz
O kit fica em `edit/ilustra/` e já vem com um exemplo pequeno, que funciona: a linha "café" sai da lista de compras, vira etiqueta de preço no ar e encaixa na prateleira.

Uma vez por computador: `python <skill>/scripts/prepara_pc.py --ilustra` (Node.js e o Chrome ou o Edge que já existe).

1. **Blocos.** No `projeto.py`, os blocos daquele trecho usam `('arte', 'ilustra', 0)`; ela segue de um bloco pro outro. Rode `linha.py` e `palavras.py`.
2. **Tempos.** `python3 src/ilustra.py tempos` mostra quando cada palavra é dita, contado do 1º quadro da ilustração. Corrija antes as palavras que disparam movimento (`fala.md`, item 5).
3. **Arte.** Em `ilustra/arte.py`, uma função por peça; ela grava em `ilustra/tex/` e anota em `tex/medidas.json` os retângulos que a cena recorta. Rode `python3 ilustra/arte.py` (ou só `arte.py lista`).
4. **Cena.** Em `ilustra/cena/cena.js`:
   - `T('café', 1.7)` = o instante em que ele diz "café" (o número só vale enquanto não há fala);
   - `Folha` é o papel que pode ser recortado; `Tira` é o pedaço que dobra e vira, com frente e verso;
   - `an`, `kf` e `mola` são as curvas de movimento;
   - no fim, a lista `sons` prende cada som ao instante dele.
5. **Olhar.** `python3 src/ilustra.py ver 0.5,1.2,3` gera `verify/ilustra.jpg`. Veja também o meio dos movimentos, não só as poses.
6. **Render.** `python3 src/ilustra.py render --rascunho` para sentir o ritmo; sem `--rascunho` no final. Depois `pecas.py`, `sfx.py`, `audio.py` e o render do vídeo, como sempre.

Sons do kit (banco grátis): `python3 src/ilustra.py sons` baixa papel, rasgo, gaveta, tecla, telefone e obturador. Som real e baixo, entre −20 e −28 dBFS, sempre abaixo da voz.

## Medidas que funcionaram
| O que | Quanto |
|---|---|
| Duração | 15 a 25 s, no máximo um terço do vídeo |
| Entrada de uma peça | 0,45 a 0,7 s, curva `o4` |
| Virar a tira no ar | 0,4 s, curva `io`, subindo ~46 px |
| Encaixe | mola curta (3,5%, 4 Hz) e o som de tecla no mesmo quadro |
| Câmera parada | aproxima 3 a 4% até o fim do trecho |
| Acabamento | desenho em 2x e média de 8 subquadros (o borrado do movimento) |

## Duas versões, sempre
Ilustração é aposta: se ela não agradar, a versão sem ela já está pronta. Entregue o vídeo **com** e **sem**.
1. No `projeto.py`, deixe os dois jeitos daquele trecho (há um modelo no fim do arquivo) e escolha pela variável `ILUSTRA`.
2. Copie `edit/` para `edit_B/`, sem `_render/` e `versoes/`, e rode uma versão em cada pasta. Assim uma não apaga a outra.
3. Guarde as duas em `versoes/` até ele escolher.

## Antes de mostrar
- Passe as imagens a 1 quadro por segundo: dá pra entender a história **sem o som**?
- Cada movimento cai na palavra certa? (Compare com `ilustra.py tempos`.)
- Algum texto cortado, repetido ou incoerente entre dois papéis?
- Alguma peça parada mais de 3 s sem nada mudar?
- O revisor independente entendeu a ideia sem ninguém explicar?

Na cópia da agência, a pasta `interno/` guarda a cena aprovada inteira, para consulta. Não copie a ideia dela: cada vídeo pede o próprio objeto.
