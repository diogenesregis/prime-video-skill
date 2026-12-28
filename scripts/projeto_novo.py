# -*- coding: utf-8 -*-
"""Prepara um projeto novo de video da Prime:  python <pasta_da_skill>/scripts/projeto_novo.py "<pasta do projeto>"
Cria <projeto>/edit (src, fonts, audio, verify, transcripts, capa, versoes, stock) e <projeto>/POSTAR, copia os scripts,
as fontes, o logo e a referencia de cor, e baixa do banco GRATIS do Magnific os efeitos sonoros do padrao e a trilha
Dominion. Nunca apaga nada: o que e decisao do video so e criado se ainda nao existir (src/projeto.py, com o Reels do suporte
como exemplo, e em ilustra/ a cena, a arte e os sons); o motor e sempre atualizado. Serve pra atualizar um projeto antigo."""
import os, sys, shutil, subprocess

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proj = os.path.abspath(sys.argv[1])
ed = os.path.join(proj, 'edit')
for d in ('src', 'fonts', 'audio/musica', 'audio/sfx', 'audio/limpa', 'verify', 'transcripts', 'capa', 'versoes', 'stock'):
    os.makedirs(os.path.join(ed, d), exist_ok=True)
os.makedirs(os.path.join(proj, 'POSTAR'), exist_ok=True)
src = os.path.join(SK, 'scripts')
for n in os.listdir(src):
    a = os.path.join(src, n)
    if n in ('projeto_novo.py', 'prepara_pc.py', '__pycache__'):
        continue
    if n == 'ilustra':   # ilustracao em colagem de papel: vai pra edit/ilustra; o que e do video nunca e trocado
        for r, ds, fs in os.walk(a):
            ds[:] = [d for d in ds if d != '__pycache__']
            for f in fs:
                rel = os.path.join(os.path.relpath(r, a), f)
                b = os.path.join(ed, 'ilustra', rel)
                if os.path.exists(b) and f in ('cena.js', 'arte.py', 'index.html'):
                    continue
                os.makedirs(os.path.dirname(b), exist_ok=True)
                shutil.copy2(os.path.join(r, f), b)
        continue
    if n == 'projeto_modelo.py':
        b = os.path.join(ed, 'src', 'projeto.py')
        if not os.path.exists(b):
            shutil.copy2(a, b)
        continue
    b = os.path.join(ed, 'src', n)
    if os.path.isdir(a):
        shutil.copytree(a, b, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    else:
        shutil.copy2(a, b)
for pasta in ('fontes', 'marca'):   # 'marca' (logo do cliente) so existe na copia da agencia; sem ela o compoe acha o logo na pasta ID VISUAL
    if os.path.isdir(os.path.join(SK, 'assets', pasta)):
        for n in os.listdir(os.path.join(SK, 'assets', pasta)):
            shutil.copy2(os.path.join(SK, 'assets', pasta, n), os.path.join(ed, 'fonts', n))
shutil.copy2(os.path.join(SK, 'assets', 'ref_cor_bierley.json'), os.path.join(ed, 'ref_cor_bierley.json'))

# sons do padrao (banco gratis; buscar e baixar nao gasta credito)
SONS = {'whoosh_rapido': 499, 'whoosh_cine': 853, 'pop': 6061, 'impacto': 1301, 'ding': 305}
py = sys.executable
try:
    os.chdir(ed)
    faltam = [str(i) for n, i in SONS.items() if not os.path.exists(f'audio/sfx/{n}.mp3')]
    if faltam:
        subprocess.run([py, 'src/magnific.py', 'baixa-efeito'] + faltam, check=True)
        for n, i in SONS.items():
            if os.path.exists(f'audio/sfx/{i}.mp3') and not os.path.exists(f'audio/sfx/{n}.mp3'):
                os.replace(f'audio/sfx/{i}.mp3', f'audio/sfx/{n}.mp3')
    if not os.path.exists('audio/musica/3380.mp3'):
        subprocess.run([py, 'src/magnific.py', 'baixa-musica', '3380'], check=True)
except Exception as e:
    print('AVISO: nao baixei os sons do Magnific (%s). Rode depois, de dentro de edit/:' % e)
    print('   python src/magnific.py baixa-efeito 499 853 6061 1301 305   e renomeie para whoosh_rapido, whoosh_cine, pop, impacto, ding')
    print('   python src/magnific.py baixa-musica 3380')
print('projeto pronto em', ed)
print('proximo passo: cd "%s"  e seguir o fluxo do SKILL.md (projeto.py -> frases -> linha -> cor -> pecas -> audio -> compoe -> revisa)' % ed)
