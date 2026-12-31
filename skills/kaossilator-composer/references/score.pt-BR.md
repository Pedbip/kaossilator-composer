# Partitura XY

Um toque usa uma posição constante ou uma curva linear por trechos. O exemplo produz quatro voltas de quatro tempos. Para renderizá-lo salve como toque.json.

~~~json
{
  "bpm": 112, "scale": "MIP", "key": "D4", "loop": 4, "repeat": 4,
  "tracks": [
    {"name": "Baixo", "program": "b.43", "gain": 0.65, "gate": 1,
     "events": [{"at": 0, "dur": 4, "xy": [[0,0,0.3],[2,0.3,0.7],[4,0,0.4]]}]},
    {"name": "Solo", "program": "L.00",
     "events": [{"at": 0.5, "dur": 1, "x": 0.3, "y": 0.58},
                {"at": 2, "dur": 1.5, "xy": [[0,0.4,0.35],[1,0.5,0.72]]}]}
  ]
}
~~~

- `at` e `dur` são início e duração em tempos. `xy` contém trios de tempo relativo, X e Y. O primeiro tempo é zero. Posições ficam entre 0 e 1. X cresce para a direita e Y para cima. A última posição é mantida até o fim do toque.
- `key` aceita C4, F#3 ou Bb4. `scale` usa os códigos de --scales. OFF percorre duas oitavas sem degraus. O registro padrão de baixo, tímpano e padrões com baixo desce duas oitavas. Acordes descem uma. A extensão é uma escolha de modelagem. Acordes usam aberturas próprias e a escala seleciona a fundamental.
- `program` aceita código, nome ou inteiro. `gate` usa 0 a 49 ou null. `program`, `gate` e `bank` podem mudar por evento. `key` e `scale` podem mudar por pista ou evento. `gain` da pista multiplica o ganho de cada evento.
- O modo livre aceita cenas longas. Para uma frase em loop escolha 1/16, 1/8, 1/4, 1/2, 1, 2, 4 ou 8 tempos em número decimal. A duração efetiva cai pela metade abaixo de 75 BPM e para um quarto abaixo de 37,5 BPM. O evento deve caber na frase. `repeat` define as voltas. Cada volta reinterpreta os gestos, inclusive o ruído sintetizado.
- `tail` reserva segundos após o final da partitura. `seed` controla a sequência de ruído. `normalize` aplica um ganho global comum ao mix e às pistas separadas. WAV em 24 bits a 44,1 ou 48 kHz. MIDI representa gestos com notas, program change, CC16 para X, CC74 para Y e pitch bend em OFF com faixa de dois semitons. Timbres, ritmos internos e notas de voicings precisam do áudio ou do motor Python.
- O botão JSON do painel exporta quatro voltas da gravação. Cada gesto vira uma pista própria. Para sobrepor camadas no navegador, clique em Gravar a cada nova volta. Fixar guarda uma versão em memória. Cancelar recupera essa versão ou remove as camadas quando nenhuma estiver fixada. Baixe o JSON antes de fechar a janela.
