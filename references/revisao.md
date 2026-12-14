# Revisão obrigatória (antes de mostrar qualquer versão)

O Diógenes pega no ouvido e no olho o que número não pega. A regra dele, desde 01/12/2026: **revisar é obrigatório**. Rode os scripts, **abra as folhas** e assista como espectador.

## 1. Scripts
```
python3 src/revisa.py _render/v1.mp4      # imprime os problemas e gera as folhas em verify/
python3 src/confere_fala.py               # (python com Whisper) legenda x fala do video final
```
O `revisa.py` confere:
- número de quadros igual ao da linha do tempo;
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

## 2. O que procurar nas folhas
- **Emendas:** a legenda nova não pode aparecer no último quadro do plano anterior. A tipografia não pode cobrir os primeiros quadros do plano seguinte. O B-roll não pode começar em parede, cadeira vazia ou mochila.
- **Área segura:** nenhum texto no vermelho. Nada abaixo de y 1536, nem em x > 930 entre y 950 e 1536.
- **Borda:** texto de fundo, placa e logo aparecem inteiros ou não aparecem.
- **Cor:** todos os planos no mesmo tom. Branco da camisa e da janela sem estourar. Rosto quente, não laranja.
- **Rosto:** olhando pra câmera. Se olha pra cima, faz careta ou tropeça, troque de take ou cubra com tipografia.
- **Boca:** nenhuma boca mexendo sem a fala dele. B-roll de pessoa falando do time não pode cair por cima de fala.

## 3. Ouvir (ou medir, se não der pra ouvir)
- **Voz:** sem eco nem "metálico". Se o take tem eco de sala, use o "limpar fala" do Magnific (com OK do custo).
- **Gaguejo:** o Whisper no arquivo inteiro esconde gaguejo e hesitação. Transcreva **cada frase isolada** do começo dela até a próxima e procure sílaba ou palavra a mais. Veja também a energia: pausa de 0,3 s no meio de "Agora... que" é hesitação.
- **Trilha:** 15–18 LU abaixo da voz sob a fala (o `audio.py` imprime). Nunca triste ou "de elevador".
- **Efeitos:** abaixo da voz. O impacto que cai em cima de palavra fica só no grave.

## 4. Ler o vídeo como história
- Cada ideia e cada lista vão inteiras.
- Nenhuma frase picotada no meio.
- Nenhuma palavra-chave repetida em frases seguidas.
- O gancho faz sentido com a 1ª fala ("O seu cartório nunca mais vai ficar sem retorno." → "É isso que acontece por aqui...").
- Nenhum plano volta no tempo.

## 5. Entrega
- Cópia leve pro celular, abaixo de 30 MB.
- Versão cheia em `POSTAR/`. A anterior vai pra `edit/versoes/`.
- Em `project.md`: o que mudou e o porquê.
