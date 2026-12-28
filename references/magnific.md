# Magnific: banco grátis primeiro, gastar só com OK

## Chave
A chave da API é da conta de quem edita. Ela nunca vai para arquivo do projeto, commit, chat ou log, e nunca se faz `echo` dela.

Os scripts (`comum.chave_magnific`) procuram nesta ordem:
1. a variável `MAGNIFIC_API_KEY`;
2. o cofre do sistema (`keyring`), no serviço `magnific-api-key`, usuário `prime` (ou `cab`);
3. no Mac, o item `magnific-api-key` do Keychain.

Para guardar uma vez só: `python -m keyring set magnific-api-key prime`. Quem edita roda e cola a chave.

## Grátis (buscar e baixar do banco)
```
python3 src/magnific.py musica "corporate upbeat" "electronic groovy"   # lista: id | titulo | duracao | generos | climas
python3 src/magnific.py baixa-musica 3380                              # audio/musica/3380.mp3
python3 src/magnific.py efeito "whoosh" "pop" "impact" "ding"
python3 src/magnific.py baixa-efeito 499 853                           # audio/sfx/<id>.mp3
python3 src/magnific.py video "office team laptop"                     # folha de miniaturas em stock/
python3 src/busca_arte.py vector stock/arte "old paper" "filing cabinet" # vetor ou foto (photo) pra ilustracao
```
Vídeo de banco com texto em inglês no papel: `python3 src/borra_texto.py` tira a leitura sem mexer no resto. Dinheiro, tela e placa têm que ser do Brasil.

Endpoints (base `https://api.magnific.com/v1`, cabeçalho `x-magnific-api-key`):
- música: `/music?q=` e `/music/{id}/download`;
- efeitos: `/sound-effects?q=` e `/sound-effects/{id}/download`;
- vídeo: `/videos?term=` e `/videos/{id}/download`.

O mapa completo está em `https://docs.magnific.com/llms-full.txt`.

## O que já funcionou na Prime
| ID | O que é | Uso |
|---|---|---|
| 3380 | "Dominion": pop/eletrônica/corporativa, animada, 103 BPM, 1:54 | trilha padrão, com `offset=3.0`: o vídeo já começa num bumbo, junto com a fala |
| 499 | Quick Swoosh | entrada de cada B-roll (`whoosh_rapido`) |
| 853 | Cinematic Whoosh Transition 2 | entrada das tipografias (`whoosh_cine`, cortado em 0,9 s) |
| 6061 | Bubble pop with tuned pitch | palavra grande da tipografia (`pop`) |
| 1301 | Deep Bass Impact Boom Resonance 2 | batida principal (`impacto`, só no grave) |
| 305 | Short Ding | logo do encerramento (`ding`) |
| 505, 942 | papel mexendo, papel rasgando | ilustração (`papel`, `rasga`) |
| 4974, 4988 | gaveta abrindo, gaveta fechando | ilustração (`gaveta_abre`, `gaveta_fecha`) |
| 3039, 665, 614 | tecla, telefone, obturador | ilustração (`tecla`, `fone`, `obturador`) |

Os sons da ilustração já saem cortados com `python3 src/ilustra.py sons`.

Outras trilhas animadas do banco, para variar entre vídeos sem perder o clima: 2458 "You Were Right" (synthwave), 881 "Rush", 4996 "Stay And Wander", 144 "Visionary Connection".

**Trilha de documentário (Lyria A/B, gerada para o Bierley):** está em `USE-VIDEO/PRIME CAFEZINHO/edit/audio/trilha/`. Serve para história de fundador. No suporte foi chamada de "triste", por isso não é a escolha padrão.

## Gasta crédito: diga o valor e espere o OK
- **Limpar fala** (tira eco de sala e ruído; ~2 créditos por segundo). Antes, tente o `trata_voz.py`, que é grátis (`fala.md`). Passos:
  1. `python3 src/limpa_prepara.py` junta só os trechos usados em `audio/limpa/voz_usada.wav`. Num Reels de 1 min, ficam ~69 s e ~138 créditos.
  2. Com o conector do Magnific: `creations_request_upload` → PUT do WAV → `creations_finalize_upload`. Depois `simulate_cost` (valor exato) → `audio_clean_speech` → `creations_wait`.
  3. Baixe o `.flac` como `audio/limpa/voz_limpa.flac`. O tempo do arquivo volta igual; confira a duração.
  4. Sem conector, faça pelo site do Magnific (Clean speech) com o mesmo WAV.
- **Gerar música** (Lyria 3 Pro, ~160 por faixa), **efeito** (~60) ou **imagem/vídeo**: só se o banco não tiver.

O Magnific pode devolver sugestões de compra ou de upgrade: nunca repasse.
