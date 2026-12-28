# Voz: tratar, achar tropeço e consertar

O Diógenes pega gaguejo no ouvido, e a transcrição não mostra: o Whisper "corrige" a fala. Por isso a voz é ouvida, medida e resolvida **antes** de montar.

Ordem: `trata_voz.py` → `frases.py` → `palavras.py` → `espectro.py` → (se precisar) `limpa_cliques.py` e `conserta_fala.py`.

## 1. Tratar o take
```
python3 src/trata_voz.py C0011        # mistura do isolador: 50 (padrao)
python3 src/trata_voz.py C0011 80     # limpa mais, mas a voz pode ficar metalica
```
Ele mostra quantas amostras estouraram e o nível da pausa e da voz. Refaz o pico cortado e, no Mac, passa o isolador de voz da Apple. Não gasta crédito.
- O original fica em `audio/<take>_48k_crua.wav`. Pode rodar de novo com outra mistura: ele sempre parte do original.
- A voz tratada é gravada em 32 bits, porque o pico refeito passa de 0 dBFS. Em 24 bits ele cortaria de novo.
- **No Windows** não existe o isolador: o script só refaz o pico. Se sobrar eco ou ruído, use o "limpar fala" do Magnific (`magnific.md`), com o custo dito antes.
- Compare uma frase antes e depois. "Metálico" é pior que um pouco de ruído.

## 2. Achar o gaguejo
1. `revisa.py` (ou `python3 src/repete.py`) acusa som quase igual duas vezes seguidas.
2. Olhe o trecho no espectrograma:
   ```
   python3 src/espectro.py verify/e.jpg bloco s7                          # com as palavras por cima
   python3 src/espectro.py verify/e.jpg audio/C0011_48k.wav 12.0 14.4     # qualquer trecho do take
   ```
   Como ler: "s" e "f" são nuvens no alto; "p", "t" e "k" começam numa coluna fina depois de um vazio; vogal são listras no pé. Sílaba dita duas vezes aparece como dois desenhos iguais.
3. Procure o **segundo**: onde há um tropeço costuma haver outro na mesma frase.
4. Desconfie de palavra comprida demais (0,6 s para uma palavra curta) e de pausa no meio da oração.

## 3. Consertar, do mais simples ao mais trabalhoso
1. **Outro take** da mesma frase. Quase sempre há dois.
2. **Cortar num silêncio** entre duas palavras: dois blocos, com outra imagem na emenda.
3. **Juntar os pedaços bons** do próprio take, em `projeto.CONSERTOS`:
   ```
   CONSERTOS = {'C0011F': dict(take='C0011', pedacos=[(70.900, 71.080), (71.622, 76.420), (78.050, 79.640)])}
   ```
   Rode `conserta_fala.py` e use o bloco com `a=('C0011F', 0.03, 6.52)`. A emenda tem 8 ms e fica **dentro de um "s" ou de um silêncio**, nunca no meio de vogal. O começo da palavra e o fim dela podem vir de lugares diferentes, desde que o som na emenda seja o mesmo.
4. **Reescrever a frase com voz de IA:** só se o Diógenes pedir.

**Fala consertada nunca vai com a boca dele na tela.** Cubra o bloco com B-roll, banco, ilustração ou tipografia; o `linha.py` para se você esquecer. Depois de consertar, veja o espectrograma da voz pronta e ouça a frase inteira.

## 4. Clique, estalo e apito
`projeto.LIMPEZA` + `limpa_cliques.py`, antes do `conserta_fala.py`. O buraco recebe som de sala do próprio take, então o tempo não muda. Se o som anterior estiver soando, dê a ele 6 a 30 ms para sumir.

## 5. Tempo exato de cada palavra
Legenda azul, tipografia e ilustração dependem do começo real da palavra. O Whisper erra em dois casos: puxa pra dentro da pausa a palavra que vem depois dela e adianta palavra que começa com "s" ou "f".
```
python3 src/palavras.py --marcas s7 s10       # cria src/tempos_palavras.json com os tempos de agora
python3 src/espectro.py verify/e.jpg bloco s7 # corrija na tabela o que nao bate com o desenho
python3 src/palavras.py --so-marcas s7 s10    # aplica sem rodar o Whisper de novo
```
Confira sempre as palavras que disparam tipografia, som ou movimento da ilustração.
