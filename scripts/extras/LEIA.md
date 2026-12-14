# extras: retoques do documentário do Bierley (referência)

Estes dois scripts resolveram os pedidos do cliente no vídeo do Bierley (02/12/2026). As coordenadas são daquele vídeo (C0003, C0050, C0067). Use como ponto de partida, não rodam direto num projeto novo.

- `retoque.py`: tira objeto da cena preenchendo o buraco com o próprio quadro. A técnica: fundo empurrado a partir da borda + textura fina de um pedaço da mesma parede, quadro a quadro, acompanhando a câmera.
  - Já tirou: a tomada caída na parede atrás do Bierley, a mancha amarela da persiana (C0050), a placa da BORBA e as placas de ramal, e o reflexo delas no vidro da porta da fachada.
- `estabiliza.py`: trava a fachada feita na mão (C0067) rastreando o letreiro e re-renderiza do 4K. Sobra menos de 2 px.

Para usar: copie a função que precisa para `src/`, ajuste as coordenadas no quadro novo (`src/rosto.py` ajuda a medir) e chame antes de qualquer gráfico, como o `RT.aplica` do `compoe.py`.
