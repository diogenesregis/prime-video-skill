# Instalação (uma vez por computador)

Peça ao Claude: "prepara meu computador pra skill prime-video". Ele segue esta lista. Tudo é gratuito.

## Windows 10/11
1. **Python 3.11 ou mais novo:** `winget install Python.Python.3.12`. Depois feche e abra o terminal.
2. **ffmpeg completo:** `winget install Gyan.FFmpeg`. Confira com `ffmpeg -version`; precisa ter `libx264`, `prores_ks` e `lut3d`.
3. **Bibliotecas:** `python -m pip install numpy scipy pillow opencv-python keyring faster-whisper`.
   - Com placa NVIDIA, o Whisper usa a placa sozinho. Sem ela, roda no processador; os trechos são curtos.
   - O modelo `large-v3` (~3 GB) baixa sozinho no primeiro uso.
4. **Chave do Magnific:** `python -m keyring set magnific-api-key prime` e cole a chave quando pedir. Ela fica no Gerenciador de Credenciais.
5. **Acentos no terminal:** se aparecer caractere estranho, rode `setx PYTHONUTF8 1` e abra o terminal de novo.
6. **OneDrive:** os brutos podem ficar "só online". Rode `python src/baixa_nuvem.py` antes de renderizar. A pasta da Prime é achada sozinha no OneDrive do computador; se não for, `setx PRIME_CLIENTE "C:\caminho\Identidade Visual Clientes\PRIME TECNOLOGIA"`.
7. **Ilustração (só quando for usar):** `winget install OpenJS.NodeJS.LTS`, feche e abra o terminal e rode `python scripts/prepara_pc.py --ilustra`. Ele usa o Edge ou o Chrome que já está instalado.

No Windows use `python`, não `python3`.

## Mac (Apple Silicon)
1. **ffmpeg:** `brew install ffmpeg`.
2. **Python do sistema:** `python3 -m pip install --user numpy scipy pillow opencv-python keyring`.
3. **Whisper rápido:** `python3 -m venv ~/whisper-venv && ~/whisper-venv/bin/pip install mlx-whisper numpy`. Rode `transcreve.py`, `palavras.py` e `confere_fala.py` com esse python.
4. **Chave do Magnific:** `python3 -m keyring set magnific-api-key prime`, ou o item `magnific-api-key` que já exista no Keychain.
5. **Isolador de voz da Apple** (`trata_voz.py`): precisa das ferramentas da Apple, `xcode-select --install`.
6. **Ilustração (só quando for usar):** `brew install node` e `python3 scripts/prepara_pc.py --ilustra`, com o Chrome instalado.

## Memória
Cada render usa de 1 a 1,5 GB. O padrão é 2 ao mesmo tempo. Computador com 8 GB: use 1 (`PRIME_PARALELO=1`; no Windows, `setx PRIME_PARALELO 1`). Um projeto por vez: dois vídeos renderizando juntos travam a máquina.

## Fontes
Inter Tight e Syncopate vêm na skill (`assets/fontes`, licença livre OFL). O `projeto_novo.py` copia para cada projeto; não precisa instalar no sistema. O logo da Prime só vem na cópia da agência; na pública, o motor usa o da pasta do cliente no OneDrive (veja o `README.md`).

## Preparar e testar de uma vez
`python scripts/prepara_pc.py` (de dentro da pasta da skill) confere o ffmpeg, instala o que faltar e testa o Whisper, as fontes e a chave. Tem que terminar em `TUDO PRONTO`. No Windows o Whisper é o faster-whisper; o som vai lido pelo ffmpeg (o faster-whisper 1.2.1 não abre arquivo com o PyAV 19), e se a placa NVIDIA não tiver as bibliotecas da CUDA ele passa sozinho para o processador.

## Teste rápido
```
python <pasta-da-skill>/scripts/projeto_novo.py "C:\Videos\PRIME TESTE"
cd "C:\Videos\PRIME TESTE\edit"
python -c "import sys; sys.path.insert(0,'src'); import comum, cv2; print('ok', comum.WIN)"
python src/magnific.py musica "corporate upbeat"
```
Se aparecerem os resultados da busca, está pronto.

**Mexeu nos scripts da skill?** `python tests/teste_sintetico.py` monta um vídeo inteiro com material inventado (3 a 6 minutos) e tem que terminar em `TESTE OK`. No Mac, rode com o python do `whisper-venv`.
