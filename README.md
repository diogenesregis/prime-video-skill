# prime-video: skill do Claude para os vídeos da Prime Tecnologia

Padrão de edição dos vídeos da Prime (@primeparacartorios), tirado dos dois vídeos aprovados pelo cliente: o documentário do fundador e o Reels do suporte. Cobre cortes, enquadramentos, cor e filtro, legenda, tipografia, efeitos, trilha, capa, revisão e entrega. Funciona no Windows e no Mac.

## Instalar (instruções para o Claude)
1. Clone este repositório como pasta de skill do usuário:
   - Windows: `git clone https://github.com/diogenesregis/prime-video-skill "$env:USERPROFILE\.claude\skills\prime-video"` (PowerShell) ou `git clone https://github.com/diogenesregis/prime-video-skill ~/.claude/skills/prime-video` (Git Bash)
   - Mac: `git clone https://github.com/diogenesregis/prime-video-skill ~/.claude/skills/prime-video`
   - Sem git: baixe https://github.com/diogenesregis/prime-video-skill/archive/refs/heads/main.zip e descompacte o conteúdo em `~/.claude/skills/prime-video/`. O `SKILL.md` tem que ficar direto dentro dessa pasta.
2. Prepare o computador seguindo `references/instalacao.md`: Python, ffmpeg, bibliotecas e Whisper.
3. Chave do Magnific: peça ao usuário para rodar ele mesmo, no terminal, `python -m keyring set magnific-api-key prime` e colar a chave quando pedir. Nunca peça a chave no chat nem grave em arquivo.
4. O logo da Prime não vai neste repositório. O `compoe.py` pega o logo branco da pasta do cliente no OneDrive da agência (`Identidade Visual Clientes/PRIME TECNOLOGIA/ID VISUAL/prime1 1.png`). Se o OneDrive estiver em outro lugar, copie esse arquivo para `edit/fonts/logo_branco.png` do projeto.
5. Em cada projeto, ajuste `PASTA` em `edit/src/projeto.py` para o caminho do OneDrive neste computador.
6. Avise que a skill só aparece numa conversa nova do Claude Code.

## Atualizar
`git -C ~/.claude/skills/prime-video pull` (Windows: `git -C "$env:USERPROFILE\.claude\skills\prime-video" pull`).

Fontes incluídas (Inter Tight e Syncopate) sob a SIL Open Font License 1.1; veja `assets/fontes/LICENCA-FONTES.txt`.
