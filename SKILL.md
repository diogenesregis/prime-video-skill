---
name: prime-video
description: "Edição de vídeos da Prime Tecnologia (@primeparacartorios, sistema para cartórios, Uberlândia) no padrão aprovado pelo cliente: Reels de entrevista com cara de documentário e Reels falados (monólogo), sempre começando com a pessoa falando, sem introdução. Cobre card do Trello, brutos Sony deitados, conserto de gaguejo e de voz estourada, enquadramentos L/M/C a cada emenda, B-roll da sede com dado borrado na tela, cor casada e filtro elegante, legenda com a palavra falada em azul, tipografia em tela cheia, ilustração em colagem de papel que explica o que é dito, efeitos de CapCut, trilha e efeitos do banco grátis do Magnific, capa, revisão obrigatória com revisor independente e entrega na pasta POSTAR. Use SEMPRE que o pedido envolver vídeo, Reels, corte, capa, legenda, trilha ou ilustração da Prime, mesmo sem citar a skill, inclusive pra refazer a edição de outro editor da agência ou transformar o card da Prime em vídeo."
---

# Vídeos da Prime Tecnologia

A Prime é um cliente estratégico, e esta skill existe para que **todos os vídeos dela saiam com o mesmo padrão**, não importa quem edite. Tudo aqui foi medido e aprovado em entregas reais:
- o documentário do fundador Bierley ("Foi assim que um cafezinho se transformou em um sistema de cartório", dez/2026, "super aprovado");
- o Reels do suporte ("O seu cartório nunca mais vai ficar sem retorno", dez/2026, aprovado na v4);
- o Reels de 28/12/2026 ("ficou muito bom"), que trouxe o começo sem introdução e a ilustração em colagem de papel.

Siga o padrão na forma. Ponha a criatividade na escolha das falas, das imagens e do foco das tipografias.

**Não pode ter "cara de Claude".** Isso quer dizer: nada de ícone, selo, caixinha de interface inventada ou card genérico (cartões de "chamado #2481", "atendimento humanizado ●●●"); isso não faz parte do padrão. O que dá vida é o real: o rosto, a sede, o time trabalhando, a tela do sistema. Quando a fala explica algo que nenhuma câmera filmou, a saída é a ilustração em colagem de papel (passo 6), nunca um gráfico genérico. Por cima vêm os efeitos que o público já conhece do CapCut, sempre com parcimônia.

Os scripts rodam no Mac e no Windows. Instalação, uma vez só: `references/instalacao.md`.

## Fluxo de trabalho

Rode tudo de dentro da pasta `edit/` do projeto. No Windows troque `python3` por `python`. Para o Whisper no Mac, use o python do ambiente que tem `mlx-whisper`.

**0. Card do Trello.** O card fica no quadro de audiovisual da agência, com título "PRIME TECNOLOGIA - <semana> - P<n>". Leia pelo navegador do usuário e pegue estes campos:
- FORMATO;
- TEMA;
- VÍDEO (pasta dos brutos);
- CAPA (texto da imagem de capa; ele não abre mais o vídeo);
- LEGENDA (vai sem mudar uma vírgula).

Se houver uma montagem anterior anexada, assista para entender o pedido, mas refaça do bruto no padrão desta skill.

**1. Projeto novo.** Rode `python3 <skill>/scripts/projeto_novo.py "<pasta do projeto>"`. Ele cria `edit/` com os scripts em `edit/src`, as fontes, o logo e a referência de cor, além da pasta `POSTAR/`. Também baixa do banco grátis os 5 efeitos sonoros do padrão e a trilha Dominion. O arquivo de decisões é `edit/src/projeto.py`; ele já vem preenchido com o Reels do suporte como exemplo. Num projeto antigo, o mesmo comando troca o motor e não mexe nas decisões.

**2. Material.**
- **Onde fica:** `Identidade Visual Clientes/PRIME TECNOLOGIA/AUDIOVISUAL/<ano>/<MÊS>/ROTEIRO <n>`. Os B-rolls da sede ficam em `B - Rolls`; o catálogo está em `references/brolls-sede.md`.
- **Baixar:** muitos arquivos ficam "só online" no OneDrive e o ffmpeg trava esperando. Rode `python3 src/baixa_nuvem.py` (ou com `todos`).
- **Orientação:** a câmera Sony grava em pé mas salva **deitado, sem metadado**. A fala gira com `transpose=1` e o B-roll com `transpose=2`. Confira no 1º quadro.
- **Transcrever:** `python3 src/transcreve.py C0010 C0011`. Quase sempre há 2 takes do roteiro. Escolha **frase a frase** o take mais fluente e sem tropeço ("como a gente conhece" < "como conhecemos"; plural errado; palavra repetida).
- **Enquadrar:** `python3 src/rosto.py C0011 20` mede onde fica o rosto. Ajuste `ROSTO_FONTE` e os recortes M e C no `projeto.py`.
- **B-roll:** `python3 src/folha_broll.py` monta as folhas de contato. Depois, `python3 src/sonda.py 2 C0032 C0046` acha a janela estável de cada clipe.
- **Tela do sistema:** se der pra ler número, nome ou endereço no celular, o plano só entra borrado: `python3 src/borra_tela.py c30` (as telas da sede já estão marcadas em `src/telas_sede.py`). O `linha.py` avisa quando um B-roll pede isso ou não deve ser usado.
- **Voz:** ouça e meça o take antes de cortar. Pico estourado, ruído, eco e gaguejo se resolvem agora, não depois do vídeo pronto (passo 5).

**3. Decisões (`src/projeto.py`).** Preencha estes campos:
- `FRASES`: frase do roteiro, take e texto exato. Depois rode `python3 src/frases.py` e acerte as pontas em `FIXO` olhando o perfil de energia.
- `BLOCOS`: a linha do tempo, com um bloco por frase. O primeiro abre com `('int', ...)`: a pessoa já falando no 1º quadro.
- `CAPA`: o quadro e o texto da imagem de capa;
- `TIPOS` (3 a 4 tipografias por minuto) e `BATIDA` (o golpe principal);
- `NOME`/`CARGO` (lower third), `CARDS` (só em entrevista), `SUPERS` (placa de lugar) e `MUSICA`.

As regras de montagem estão abaixo. **Nome no lower third só confirmado com o Diógenes**: o Whisper erra nome ("Bieri" era BIERLEY).

**4. Render.**
```
python3 src/linha.py              # edl.json: blocos, planos, audio (confira duracao, avisos e cada troca de plano)
python3 src/cor.py                # LUT da fala (jeito da cor do Bierley) e de cada B-roll (casado com a fala)
python3 src/pecas.py              # cada plano em pe, enquadrado e com cor -> _render/base.mov
python3 src/palavras.py           # Whisper por bloco -> palavras.json (confere se algum corte comeu palavra)
python3 src/audio.py --so-voz     # voz pronta (as tipografias e os efeitos se alinham nela)
python3 src/tipos.py              # cada palavra das tipografias no ataque da silaba
python3 src/sfx.py                # efeitos sonoros (whoosh, pop, impacto, ding) -> sfx.json
python3 src/audio.py              # mix: voz -16 LUFS, trilha 15-18 LU abaixo, efeitos, master -14 LUFS / -1 dBTP
python3 src/compoe.py --png 30,160,335 verify/frames.jpg   # olhe alguns quadros antes do render inteiro
python3 src/compoe_paralelo.py _render/v1.mp4              # render em 2 partes ao mesmo tempo; confere se cada plano caiu no lugar
```
- O `compoe.py` para com erro se uma tipografia passar da borda ou da faixa dos ícones do Reels. Quebre a linha ou diminua o tamanho.
- **Mudou pouca coisa?** `python3 src/pecas.py --so 4,7` refaz só esses planos e `compoe_paralelo.py v2.mp4 --so 300-420` só o pedaço do vídeo que mudou. Se mudou apenas o som, use `--junta`.
- **Memória:** cada render usa de 1 a 1,5 GB. O padrão é 2 por vez. Com mais que isso o computador de quem edita trava; só suba (`PRIME_PARALELO=3`) se houver folga de verdade.

**5. Voz e gaguejo** (`references/fala.md`).
- **Estourada, com ruído ou eco:** `python3 src/trata_voz.py C0011`, grátis, antes do `frases.py`. Refaz o pico cortado e, no Mac, usa o isolador de voz da Apple. Se ainda tiver eco, use o "limpar fala" do Magnific (~2 créditos por segundo: **diga o custo e espere o OK**; `references/magnific.md`).
- **Gaguejo:** o Whisper esconde. O `revisa.py` acusa sílaba repetida e o `espectro.py` mostra onde ela está. Troque de take, corte num silêncio ou junte os pedaços bons com `conserta_fala.py`. Fala consertada nunca vai com a boca dele na tela.

**6. Trecho difícil de entender: ilustração** (`references/ilustracao.md`). Quando ele explica uma diferença, um processo ou algo que não dá pra filmar, um objeto real de papel se transforma na frente de quem assiste, no ritmo das palavras. Kit pronto em `edit/ilustra/` e `src/ilustra.py`. Entregue também a versão sem ela, pra ele escolher.

**7. Revisão obrigatória** (`references/revisao.md`). Rode `python3 src/revisa.py _render/v1.mp4` e `confere_fala.py`, abra as folhas e leia o vídeo como história. Depois passe pelo **revisor independente**: um agente que não editou nada. Só mostre depois disso.

**8. Capa e entrega.**
- Capa: `python3 src/capa.py`, com um quadro dele de boca fechada olhando para a câmera (`projeto.CAPA`). Olhe `capa/_previa.jpg`.
- Na pasta `POSTAR/`:
  - `PRIME - <ENTREGA> - REELS.mp4`
  - `PRIME - <ENTREGA> - CAPA (REELS).png`
  - `PRIME - <ENTREGA> - LEGENDA.txt`, com a legenda do card sem mudar nada.
- Mande uma cópia leve (menos de 30 MB, 2,6 Mbps em 2 passadas) para ver no celular. Guarde as versões em `edit/versoes/`.

## Identidade visual (resumo; números completos em `references/identidade-visual.md`)

| Elemento | Padrão Prime |
|---|---|
| Cores | azul `#00509F`, azul-claro `#96BAE4`, marinho `#06213F` nos fundos, quase preto `#0B0B0B` |
| Fontes | Inter Tight (texto, legenda, tipografia) e Syncopate (rótulos em caixa alta espaçada) |
| Destaque | palavra-chave em Inter Tight Bold com degradê azul (`#8FC1FF` → `#3A86F0`); o resto em Inter Tight Light branco |
| Começo | a pessoa falando no 1º quadro, em M ou C, com legenda e trilha já no ritmo. Sem título, vinheta ou plano da sede antes |
| Legenda | Inter Tight SemiBold 46 px, branca com contorno preto 2 px e sombra suave, até 2 linhas, ≤780 px, base em y 1490; **a palavra que está sendo falada fica azul** |
| Lower third | nome em Syncopate Bold 30 px espaçado + cargo em Inter 32 px, linha azul-claro, na 1ª aparição de quem fala (na 2ª, se a 1ª durar menos de 2 s) |
| Tipografia em tela cheia | o próprio quadro desfocado e puxado pro marinho; só o FOCO da frase; sílaba por sílaba no ritmo da fala; palavra grande em azul (136–200 px) |
| Cartela (só entrevista) | fundo do próximo plano desfocado, linha fina + "PRIME TECNOLOGIA" no topo, pergunta em 74 px com destaque azul, 3–4,2 s |
| Cor | cor de documentário + LUT casada com o jeito da entrevista do Bierley; por cima, o **filtro elegante** (`filtro.py`) |
| Ilustração | colagem de papel sobre o azul da marca, com retícula de impressão, sombra e movimento borrado; nada escrito atrás da legenda |
| Fim (5 s) | último quadro desfoca pro marinho, logo branco, "Tecnologia que entende / a rotina do cartório." e @primeparacartorios |
| Área segura | nada de texto em y > 1536; nada em x > 930 entre y 950 e 1536 |

## Regras de montagem (cada uma já voltou de revisão)

- **Sem introdução.** O vídeo abre com a pessoa falando no 1º quadro; "essa introdução diminui retenção" (28/12/2026). O texto da CAPA fica só na imagem de capa. O `revisa.py` acusa se a 1ª palavra passar de 0,25 s.
- **Toda emenda troca o visual.** Entre duas frases, mude o enquadramento (L/M/C, do mesmo 4K) ou entre num B-roll. Cortar pausa no mesmo plano vira pulo.
- **Fala a 1,2x**, com áudio em atempo e imagem dele junto. B-roll fica em velocidade normal. Pausa de ~0,22 s entre frases.
- **Fala inteira.** Bloco termina em ponto ou interrogação; ideia e lista vão inteiras. Corte de áudio só em silêncio medido na energia, nunca no horário do Whisper, que adianta a 1ª palavra depois de pausa.
- **Olhar pra cima, careta, hesitação.** Troque pelo outro take daquele trecho ou cubra com tipografia, e corte a hesitação por baixo. Foi o fim do suporte ("Agora... que") e o plano do Bierley ao telefone, que saiu por "caretas".
- **B-roll começa inteiro e estável.** Nada de começar em parede, mochila ou cadeira vazia (use `sonda.py`). Placa e texto de fundo aparecem inteiros ou não aparecem.
- **Nome e cargo** só confirmados com o Diógenes. Na fachada não pode aparecer a placa da BORBA, a outra empresa do prédio (`scripts/extras/retoque.py`).
- **Monólogo não leva cartela de pergunta.** Entrevista leva a pergunta do entrevistador como cartela, da 2ª em diante: a 1ª seria introdução.
- **Dado de cliente nunca aparece legível** na tela do sistema: borre ou troque o plano.
- **Fim:** a última frase termina no rosto olhando pra câmera, e o encerramento nasce desse quadro.
- **A palavra morre inteira.** O áudio de cada fala vai até a cauda da última palavra cair a ~−45 dB, incluindo o soltar de ar do "-ção". Num corte feito à mão, não pare no fim que o Whisper marca. O `revisa.py` acusa quando a voz ainda está soando no fim do bloco: no suporte, o "solução" do fim saiu "cortando".

## Áudio

- **Voz:** cada frase no mesmo nível (±3 dB; `NIVEL_MAX` se ele varia muito), passa-alta 80 Hz, compressão leve, −16 LUFS. Com pico estourado, ruído ou eco, trate antes (`references/fala.md`).
- **Trilha animada e moderna, nunca triste.** A Lyria de documentário (A/B do Bierley) foi chamada de "triste" no suporte. Padrão: **Dominion** (banco grátis, 3380, 103 BPM), começando já num bumbo (`offset=3.0`), junto com a 1ª palavra.
- **Nível da trilha:** 15–18 LU abaixo da voz, descendo 0,25 s antes da fala e subindo 0,2 s depois, com recorte em 2,6 kHz.
- **Efeitos** (`sfx.py`, picos alinhados):
  - whoosh rápido na entrada de cada B-roll (−22 dBFS);
  - whoosh de cinema na entrada das tipografias (−27);
  - pop na palavra grande (−24);
  - impacto grave só na batida principal, passa-baixa 190 Hz (−13);
  - ding no logo (−20);
  - som preso a uma palavra (`SONS`) e os da ilustração, que a própria cena manda.
- **Master:** −14 LUFS, −1 dBTP, 48 kHz.

## Efeitos de CapCut (o que o público reconhece), sem sair do padrão

- **Zoom lento** de 1,00 a 1,035 em todo plano, centrado no rosto.
- **"Zoom com desfoque" de 5 quadros** só na entrada do B-roll; a volta pro rosto é corte seco.
- **Texto que salta:** entrada com leve sobra, em 5 quadros.
- **Legenda com a palavra falada em azul.**
- **Flash, tremor e impacto** uma vez por vídeo, na batida principal (ex.: "*meses*").

Mais que isso vira poluição. Contraste de ritmo vale mais que efeito.

## Magnific

A chave é pessoal: nunca vai pra arquivo, chat ou log. Os scripts leem da variável `MAGNIFIC_API_KEY` ou do cofre do sistema (serviço `magnific-api-key`).
- **Buscar e baixar** vídeo, música e efeito do banco é grátis: `python3 src/magnific.py musica "corporate upbeat"`, `baixa-musica ID`, `efeito`, `baixa-efeito`.
- **Gastam crédito:** limpar fala, gerar música (~160) e gerar efeito (~60). Avise o valor e espere o OK.

Veja `references/magnific.md`.

## Arquivos de referência

- `references/identidade-visual.md`: medidas, posições, animação, cor, filtro e efeitos, com os números.
- `references/fala.md`: voz estourada ou com ruído, gaguejo, clique e tempo exato de cada palavra.
- `references/ilustracao.md`: a ilustração em colagem de papel, da ideia ao render, e as duas versões.
- `references/revisao.md`: a revisão obrigatória passo a passo, o que procurar em cada folha e o revisor independente.
- `references/historico-cliente.md`: o que a Prime aprovou e reprovou, o card do Trello, as pessoas e o caminho do material.
- `references/brolls-sede.md`: o que tem em cada B-roll da sede e as janelas boas já usadas.
- `references/magnific.md`: banco grátis, IDs que funcionaram e "limpar fala".
- `references/instalacao.md`: Mac e Windows, uma vez só.
