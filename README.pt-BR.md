# Kaossilator Composer 1.5.0

[English](README.md) | [Paper Satellites](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mp3) | [Ensemble](README.md#play-all-nine-libraries-together) | [Chords](README.md#ten-chord-programs) | [Codex e Claude Code](README.md#get-started-with-an-ai-agent) | [ZIP da skill](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/kaossilator-composer-v1.5.0.zip)

[Ouvir Maré de Neon](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/mare-de-neon.mp3) | [Partitura](skills/kaossilator-composer/assets/mare-de-neon.json) | [MIDI](previews/mare-de-neon.mid)

[Comparar os agudos dos 100 timbres em HTML e Python](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Agudos.html) · [Ouvir seis exemplos antes e depois](previews/agudos.mp3)

[Histórico da calibração 1.3](https://github.com/Pedbip/kaossilator-composer/raw/refs/heads/main/Comparar.html) · [Ouvir dez dos novos ajustes em 40 segundos](previews/ko1-31-antes-depois.mp3) · [Ver os tempos das demonstrações](skills/kaossilator-composer/references/listening.csv)

Toque no [pad XY offline](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Kaossilator.html), grave camadas e exporte o gesto como JSON. O motor Python gera WAV estéreo de 24 bits, MP3, MIDI, CSV e pistas WAV separadas. Emulação independente do Korg Kaossilator amarelo de primeira geração, KO-1.

[Ouvir Prisma](previews/prisma.mp3) · [Editar a partitura](skills/kaossilator-composer/assets/prisma.json) · [Comparar a calibração](previews/antes-depois.mp3) · [Ler as medições](docs/calibration.pt-BR.md)

## Toque sem instalar

Abra Kaossilator.html em um navegador com Web Audio. Escolha programa, escala, tom e Gate Arp. Deslize em X e Y, seguindo os parâmetros abaixo do pad. Use Tap para marcar o andamento. Gravar captura uma volta e permite novas camadas. Fixar guarda o estado atual durante a sessão. Cancelar retorna a esse ponto. JSON salva os gestos para renderização ou edição.

Nos programas melódicos, o navegador seleciona amostras geradas pelo modelo em várias oitavas e faz uma transição curta ao trocar de registro. Para ouvir a versão 1.4, reabra o arquivo atualizado. No Python, os filtros acompanham a altura da nota e a correção aumenta gradualmente até duas oitavas acima da base de cada programa. Os 25 programas sem escala mantêm o comportamento original de X.

Os kits com sons diferentes à esquerda e à direita alternam no centro do pad. Em c.57, Y alterna entre menor e maior. Ritmos são transpostos a partir de 120 BPM. O motor Python calcula áudio e parâmetros ao longo da curva. Os dois modos podem soar diferentes. O painel oferece os 100 programas nas sete famílias, 31 escalas mais OFF e 50 padrões de gate. A resposta sonora, as extensões no pad e os grooves são aproximações. Todos os 100 programas têm ajustes individuais de 13 bandas. Os programas 01 a 99 usam a demonstração de Felix Hamburg e L.00 usa a de RegisCartoons. Os 31 modelos com perfis de amostras também receberam a calibração por vídeo. O tempo no visor abre o trecho de referência no YouTube. Fones ajusta somente o volume de escuta. A opção --calibration mostra a referência de cada timbre.

[Ouvir os acordes antes e depois](previews/acordes.mp3) · [Ajustes dos 71 programas](skills/kaossilator-composer/references/levels.csv)

A comparação de 12 segundos alterna o som antigo e o ajustado a cada três segundos. Primeiro vem c.51 Sine Chord, seguido de c.57 E.Piano Chord aos seis segundos. O banco local opcional inclui E01 de [electrafa](https://op1.fun/users/electrafa/patches/kaossilator1), com dados de origem e licença no [relatório](docs/calibration.pt-BR.md).

## Renderização

Com Python 3.10 ou mais recente, execute na raiz da biblioteca. A instalação cria um ambiente isolado. Depois da instalação a síntese funciona offline.

~~~sh
python setup.py --test
python compose.py --demo --out output/prisma --mp3 --stems
python compose.py --score kaossilator.json --out output/toque --rate 48000 --mp3
python compose.py --audition L.00 --key D4 --scale MIP --gate 18 --out output/lead --mp3
python compose.py --programs
python compose.py --scales
python compose.py --banks
python compose.py --calibration
~~~

O arquivo kaossilator.json no exemplo é o download do painel. Use um prefixo novo em --out para preservar versões. O [guia de partitura](docs/score.pt-BR.md) mostra como programar cada gesto. O modo model usa os perfis incluídos. Use --mode synth para desligar o ajuste, ou --bank A02 para trocar o oscilador por uma amostra quando o banco local estiver instalado. O ZIP portátil funciona com os perfis sem depender de gravações externas.

## Audição

Prisma dura 19 segundos. A linha melódica usa L.00 com c.57. Aos quatro segundos entram b.43, P.97 e L.06 com gate. A [comparação](previews/antes-depois.mp3) alterna dois segundos de síntese e dois segundos do modelo ajustado. Os seis pares começam em 0, 4, 8, 12, 16 e 20 segundos, na ordem L.00, a.20, a.21, b.32, b.43 e b.49. Os volumes foram ajustados para comparação.

## Uso com agentes

A [skill](skills/kaossilator-composer/SKILL.md) e os manifestos seguem o formato dos projetos Composer de Pedbip. Execute `python setup.py --agent codex` ou `python setup.py --agent claude` para registrar neste projeto. Acrescente `--user` para registrar no perfil do usuário. Em uma nova sessão peça ao agente que use $kaossilator-composer, por exemplo, para escrever oito tempos em Ré menor pentatônica, com baixo filtrado e uma resposta de sino. Para regenerar o painel após mudanças, execute build_catalog.py com o Python do ambiente preparado.

Referências de estrutura usadas na implementação incluem [Handpan](https://github.com/Pedbip/handpan-composer), [Omnichord](https://github.com/Pedbip/omnichord-composer), [Stylophone](https://github.com/Pedbip/stylophone-composer) e as bibliotecas locais Seaboard e Theremin. O inicializador e o instalador foram adaptados do Seaboard Composer.
