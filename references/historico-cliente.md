# Histórico da Prime Tecnologia (o que aprovou e o que reprovou)

## Quem é
- Prime Tecnologia, sistema para cartórios, com sede em Uberlândia/MG. Instagram: @primeparacartorios.
- **Bierley Souza**, sócio-administrador e fundador. O nome foi confirmado; o Whisper ouve "Bieri", "Bierne".
- **Time de suporte:** o rapaz de óculos e fone que gravou o ROTEIRO 3. O nome dele ainda não foi confirmado, por isso a v4 do suporte saiu sem lower third.
- Cliente estratégico. Esta skill existe para que todos os vídeos da Prime saiam **com o mesmo padrão**, não importa quem edite.

## Card do Trello (como chega o pedido)
- Fica no quadro de audiovisual da agência, com título "PRIME TECNOLOGIA- <dd a dd/mm> - P<n>" e etiquetas CLIENTE ESTRATÉGICO, REELS, APROVADO IA e CAPA.
- Descrição:
  - `FORMATO: Reels`;
  - `TEMA`;
  - `VÍDEO: IDENTIDADE VISUAL CLIENTE > PRIME TECNOLOGIA > AUDIOVISUAL > 2026 > NOVEMBRO > ROTEIRO 03`;
  - `CAPA` (texto da imagem de capa);
  - `LEGENDA` (texto do post, com hashtags).
- Se já houver uma montagem anterior, ela vem como link do OneDrive da agência (pasta compartilhada de edição, por mês).
- A página do card só mostra o texto com JavaScript. Para ler a descrição inteira, use o `innerText` do bloco "Descrição".

## Material
- **Roteiros e takes:** `Identidade Visual Clientes/PRIME TECNOLOGIA/AUDIOVISUAL/2026/NOVEMBRO/ROTEIRO 1…8`.
  - ROTEIRO 1 = entrevista do Bierley (C0003, 4:54) e ele ao telefone (C0001/C0002, não usar).
  - ROTEIRO 3 = suporte (C0010 e C0011, dois takes do mesmo texto).
- **B-roll:** os da sede ficam em `B - Rolls` (C0025…C0068). O catálogo está em `brolls-sede.md`.
- **Câmera:** Sony a6500 4K 29,97. Grava em pé e salva deitado, sem metadado.
- **Áudio:** os dois canais são iguais, então não há lapela separada.
- **OneDrive:** devolve arquivo pra nuvem sozinho. Baixe antes (`baixa_nuvem.py`); um arquivo pode travar (o C0043 travou), e aí siga sem ele.
- **Fontes e Figma da agência:** `Identidade Visual Clientes/PRIME TECNOLOGIA/PADRÃO/*.fig`. Posts do feed: fundo escuro, linha fina + "PRIME TECNOLOGIA" e palavra-chave em azul.

## Documentário do Bierley ("Foi assim que um cafezinho se transformou em um sistema de cartório"), dez/2026: APROVADO
- **Formato:** entrevista com cara de documentário, 2:10.
- **Gancho:** banco do Magnific (café sendo servido) + título. Hoje não se usa mais: ver "Regras de 28/12/2026".
- **Lower third:** "BIERLEY SOUZA / Sócio-administrador da Prime Tecnologia".
- **Placas:** "GOIÂNIA · 2001" e "UBERLÂNDIA · 2026".
- **Cartelas:** as perguntas do entrevistador, no estilo do feed.
- **Tipografias:** "suporte mais humanizado.", "quem fez, quando fez, por que fez.", "o problema do cliente é problema nosso." e "empatia.".
- **Trilha:** Lyria 3 Pro (B), gerada pela API com 2 faixas por ~320 créditos. Ficou em `USE-VIDEO/PRIME CAFEZINHO/edit/audio/trilha/`.
- **Revisões que viraram regra:**
  - fala inteira (a ideia "suporte… ser um parceiro" e a lista dos casos);
  - cartela de 3–4 s;
  - fala logo depois da cartela;
  - fala a 1,2x;
  - tipografia só com o foco, sílaba por sílaba.
- **Ajustes do cliente (02/12),** feitos no `scripts/extras/retoque.py` e no `estabiliza.py`, com as coordenadas daquele vídeo:
  - sumir com a **tomada caída** na parede atrás dele (aparece em toda entrevista naquela sala);
  - tirar a **mancha da persiana** (C0050);
  - deixar a **fachada sem a placa da BORBA** (outra empresa do prédio), sem tremor e com o letreiro inteiro. A C0067 foi travada por rastreamento; os reflexos das placas no vidro também saíram.
  - Resposta do Diógenes: "tu fez foi milagre".
- **03/12:** o plano dele ao telefone saiu por "caretas". O fim ficou na própria entrevista, abrindo do close pro plano geral.

## Reels do suporte ("O seu cartório nunca mais vai ficar sem retorno"), dez/2026
- **1ª montagem (fora do padrão):** 50 s num plano só, cor crua, sem legenda, cartões de interface genéricos ("Novo chamado aberto #2481", checklist de chamado, "Tempo na fila: meses") e logo em fundo branco.
- **Revisão da v2 (pedidos do Diógenes, que viraram regra):**
  - voz com eco de sala: limpar;
  - trilha "triste": tem que ser dinâmica;
  - imagem com cara de "original": filtro mais elegante, luz estranha em vários lugares;
  - efeitos sonoros e visuais do CapCut, que o público conhece, sem sair do padrão;
  - no fim ele olha pra cima e hesita: trocar pelo outro take ou por tipografia.
- **v4/v5 (aprovada como referência desta skill):**
  - voz limpa no Magnific (138 créditos);
  - trilha Dominion;
  - filtro elegante;
  - zoom lento, entrada de B-roll com zoom e desfoque, texto que salta, legenda com a palavra falada em azul;
  - flash, tremor e impacto no "meses";
  - fim reconstruído: "Agora que você já sabe… suporte" virou tipografia e o convite veio do outro take, olhando pra câmera.
- **Legenda do post:** a do card, sem mudar nada.

## Regras de 28/12/2026 (Reels aprovado: "ficou muito bom")
- **Sem introdução.** "O início deve ser já entrando com ele falando, essa introdução diminui retenção." Vale para todo Reels da Prime.
- **Trecho difícil de entender vira ilustração**, com arte do banco do Magnific "pra não ficar com cara de Claude" (`ilustracao.md`). Entregue também a versão sem ela.
- **Tropeço de fala se conserta** no som e se cobre com outra imagem (`fala.md`).
- **Revisor independente** antes de mostrar (`revisao.md`, item 5).
- **Memória do computador:** no máximo 2 renders ao mesmo tempo.
- **Legenda do post:** se a edição mudar o sentido do vídeo, a sugestão de legenda vai no comentário do card, com o porquê em uma linha. A do card não muda sem a equipe aceitar.

## Projetos de referência (no computador do Diógenes)
- `USE-VIDEO/PRIME CAFEZINHO/`: o do Bierley. Scripts da 1ª geração e `project.md` com todas as revisões.
- `USE-VIDEO/PRIME SUPORTE/`: o do suporte. Os scripts desta skill saíram daqui; `edit/src/projeto.py` não existe lá, as decisões estão no `linha.py` antigo.
