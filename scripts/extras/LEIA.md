# extras: retoques de imagem e som (referência)

O `isola_voz.swift` é usado pelo `trata_voz.py` e não precisa de ajuste. Os outros três têm coordenadas de um vídeo específico: use como ponto de partida, não rodam direto num projeto novo.

- `isola_voz.swift`: isolador de voz da Apple (só Mac). O som sai 2704 amostras atrasado; o `trata_voz.py` mede e tira o atraso.
- `limpa_parede.py`: tira da borda do quadro um objeto desfocado que está na frente de uma parede lisa (a armação dos óculos no C0030).

Do documentário do Bierley (02/12/2026; C0003, C0050 e C0067):

- `retoque.py`: tira objeto da cena preenchendo o buraco com o próprio quadro. A técnica: fundo empurrado a partir da borda + textura fina de um pedaço da mesma parede, quadro a quadro, acompanhando a câmera.
  - Já tirou: a tomada caída na parede atrás do Bierley, a mancha amarela da persiana (C0050), a placa da BORBA e as placas de ramal, e o reflexo delas no vidro da porta da fachada.
- `estabiliza.py`: trava a fachada feita na mão (C0067) rastreando o letreiro e re-renderiza do 4K. Sobra menos de 2 px.

Para usar: copie a função que precisa para `src/`, ajuste as coordenadas no quadro novo (`src/rosto.py` ajuda a medir) e chame antes de qualquer gráfico, como o `RT.aplica` do `compoe.py`.
