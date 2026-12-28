# prime-video: skill do Claude para os vídeos da Prime Tecnologia

Padrão de edição dos vídeos da Prime (@primeparacartorios), tirado dos vídeos aprovados pelo cliente. Cobre voz, cortes, enquadramentos, cor e filtro, legenda, tipografia, ilustração em colagem de papel, efeitos, trilha, capa, revisão e entrega. Roda no **Windows** e no **Mac**, com ferramentas grátis.

## Instalar (instruções para o Claude)

O repositório é público: não precisa de login no GitHub.

**1. Baixe a skill direto na pasta de skills.** O `SKILL.md` tem que ficar direto dentro de `~/.claude/skills/prime-video/`.
- Windows (PowerShell): `git clone https://github.com/diogenesregis/prime-video-skill "$env:USERPROFILE\.claude\skills\prime-video"`
- Mac ou Git Bash: `git clone https://github.com/diogenesregis/prime-video-skill ~/.claude/skills/prime-video`

**2. Prepare o computador.** Siga `references/instalacao.md` (Python e ffmpeg) e rode `python scripts/prepara_pc.py`. Ele instala as bibliotecas que faltam e testa o ffmpeg, o Whisper (baixa o modelo na 1ª vez) e as fontes. Só siga quando terminar em `TUDO PRONTO`. Para a ilustração em papel, rode também `python scripts/prepara_pc.py --ilustra` (precisa do Node.js).

**3. Chaves nunca no chat nem em arquivo da skill.** A do Magnific fica no cofre do sistema. Peça ao usuário para rodar ele mesmo, no terminal, `python -m keyring set magnific-api-key prime` e colar a chave quando pedir.

**4. Logo.** O logo da Prime não vai neste repositório. O `compoe.py` pega o logo branco da pasta do cliente no OneDrive da agência (`Identidade Visual Clientes/PRIME TECNOLOGIA/ID VISUAL/prime1 1.png`). Se o OneDrive estiver em outro lugar, copie esse arquivo para `edit/fonts/logo_branco.png` do projeto. Os scripts acham essa pasta sozinhos; se não acharem, ponha o caminho dela na variável `PRIME_CLIENTE`.

**5. Use no mesmo chat.** Leia o `SKILL.md` inteiro logo depois de instalar ou atualizar e siga por ele. Não precisa abrir outra conversa.

## Atualizar (instruções para o Claude)

1. Dentro de `~/.claude/skills/prime-video`, rode `git pull`. Se acusar mudança local, guarde com `git stash` e puxe de novo. Se a pasta não veio do git, renomeie a antiga e clone de novo.
2. Rode `python scripts/prepara_pc.py` até dar `TUDO PRONTO`.
3. Leia o `SKILL.md` inteiro de novo: o que estava neste chat é da versão antiga.
4. Projeto começado na versão antiga: rode o `projeto_novo.py` na mesma pasta. Ele troca o motor em `edit/src` e não mexe no `projeto.py`.

Fontes incluídas (Inter Tight e Syncopate) sob a SIL Open Font License 1.1; veja `assets/fontes/LICENCA-FONTES.txt`. O three.js da ilustração vai sob a licença MIT; veja `scripts/ilustra/cena/lib/LICENSE-three.txt`.
