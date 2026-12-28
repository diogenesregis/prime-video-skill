# Revisão obrigatória (antes de mostrar qualquer versão)

O Diógenes pega no ouvido e no olho o que número não pega. A regra dele, desde 01/12/2026: **revisar é obrigatório**. Rode os scripts, **abra as folhas** e assista como espectador.

## 1. Scripts
```
python3 src/revisa.py _render/v1.mp4      # imprime os problemas e gera as folhas em verify/
python3 src/confere_fala.py               # (python com Whisper) legenda x fala do video final
```
O `revisa.py` confere:
- número de quadros igual ao da linha do tempo;
- começo: o 1º plano é a pessoa falando e a 1ª palavra vem até 0,25 s;
- som quase igual duas vezes seguidas (gaguejo que o Whisper esconde);
- pontas das falas: termina em ponto ou interrogação e tem respiro antes do fim;
- o que foi tirado entre trechos do mesmo take (leia como história);
- tom de cada plano: L médio e altos (p98) acima de 92 = estouro;
- quadros repetidos;
- nível do áudio;
- `freezedetect` fora das tipografias e do logo: imagem parada no meio é câmera atrás de parede ou peça errada.
- cauda da última palavra: nos 40 ms finais de cada fala a voz já tem que estar abaixo de −38 dB. Se não estiver, a palavra está "cortando"; estenda o fim do bloco (com voz limpa, só até onde o trecho limpo vai).

Gera também estas folhas:
- `verify/rev_emendas_*.jpg`: 4 quadros em cada troca de plano;
- `verify/rev_varredura.jpg`: 1 quadro a cada 2 s;
- `verify/rev_area_segura.jpg`: as zonas da interface do Reels pintadas de vermelho.

O `confere_fala.py` lista o que está falado e não está na legenda. O que está só numa tipografia aparece como "insert" e está certo. Um "e aí" no fim, em silêncio, é alucinação do Whisper.

O `compoe_paralelo.py` já confere, no fim do render, se cada plano caiu no lugar.

## 2. O que procurar nas folhas
- **Emendas:** a legenda nova não pode aparecer no último quadro do plano anterior. A tipografia não pode cobrir os primeiros quadros do plano seguinte. O B-roll não pode começar em parede, cadeira vazia ou mochila.
- **Área segura:** nenhum texto no vermelho. Nada abaixo de y 1536, nem em x > 930 entre y 950 e 1536.
- **Borda:** texto de fundo, placa e logo aparecem inteiros ou não aparecem.
- **Cor:** todos os planos no mesmo tom. Branco da camisa e da janela sem estourar. Rosto quente, não laranja.
- **Rosto:** olhando pra câmera. Se olha pra cima, faz careta ou tropeça, troque de take ou cubra com tipografia.
- **Boca:** nenhuma boca mexendo sem a fala dele. B-roll de pessoa falando do time não pode cair por cima de fala.

## 3. Ouvir (ou medir, se não der pra ouvir)
- **Voz:** sem eco nem "metálico". Se o take tem eco de sala, use o "limpar fala" do Magnific (com OK do custo).
- **Gaguejo:** nenhuma transcrição mostra. Olhe **cada frase** no espectrograma (`python3 src/espectro.py verify/e.jpg bloco s1 s2`) e procure sílaba dita duas vezes, palavra comprida demais e pausa de 0,3 s no meio da oração. O passo a passo está em `references/fala.md`.
- **Trilha:** 15–18 LU abaixo da voz sob a fala (o `audio.py` imprime). Nunca triste ou "de elevador".
- **Efeitos:** abaixo da voz. O impacto que cai em cima de palavra fica só no grave.

## 4. Ler o vídeo como história
- Cada ideia e cada lista vão inteiras.
- Nenhuma frase picotada no meio.
- Nenhuma palavra-chave repetida em frases seguidas.
- A 1ª frase se sustenta sozinha, sem o texto da capa antes dela. Se ela depende de algo que ninguém ouviu, comece por outra.
- Data relativa ("este ano", "mês que vem") ainda vale no dia da postagem. Se não valer, avise a equipe.
- Dado de cliente legível em tela, papel ou placa: borre ou troque.
- Nenhum plano volta no tempo.

## 5. Revisor independente (obrigatório desde 28/12/2026)
O Diógenes não pode ser o primeiro a achar o defeito, e quem editou não enxerga mais o próprio erro. Peça a revisão a **um agente que não editou nada**, antes de mostrar ao Diógenes.

Entregue a ele:
- o pedido do Diógenes, com as palavras dele, e o texto do card;
- o vídeo, a capa e as folhas de `verify/`;
- o que ele já reprovou nos vídeos da Prime (`historico-cliente.md`) e as regras do `SKILL.md`.

**Não** entregue as suas conclusões ("a voz já está boa", "conferi as emendas"): ele tende a confirmar o que lê. Peça defeito com o tempo exato e a prova (quadro, medida ou espectrograma), do mais grave ao mais leve.

Corrija, refaça as folhas e passe de novo por ele o que mudou. O que você decidir não corrigir vai escrito na mensagem de entrega.

## 6. Entrega
- Cópia leve pro celular, abaixo de 30 MB.
- Versão cheia em `POSTAR/`. A anterior vai pra `edit/versoes/`.
- Em `project.md`: o que mudou e o porquê.
