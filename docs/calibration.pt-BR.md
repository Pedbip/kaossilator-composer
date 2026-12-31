# Calibração do KO-1

## Versão 1.4

[Ouvir os 100 timbres nos dois motores](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.4.0/Agudos.html) · [Seis exemplos em MP3](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.4.0/previews/agudos.mp3) · [Medições por nota](../skills/kaossilator-composer/references/treble.csv) · [Comparação com os vídeos](../skills/kaossilator-composer/references/tracking.csv)

### O que mudou

No Python, os filtros acompanham a nota com suavização de 6 ms. A correção parte de zero na nota de referência do programa e chega ao valor integral duas oitavas acima. Os 73 programas melódicos receberam curvas adicionais de até ±3 dB por banda. Em a.21 e a.26, a suboitava perde força gradualmente no agudo para preservar o ataque. Em P.91 e P.98, o ajuste acompanha o baixo e preserva a bateria. Os 25 programas sem escala mantêm a função de X e deram o mesmo áudio no teste de varredura do Python. O banco externo opcional fica fora desta calibração.

No painel, cada nota usa uma amostra sintetizada próxima à sua altura. As bases dos 73 programas melódicos ficam a uma oitava de distância, com intervalos de meia oitava em L.00, L.02, L.09, a.21, a.26, c.51, c.57 e S.75. A troca de base usa uma transição curta. P.91 e P.98 têm bases por semitom para separar a afinação do andamento. A reprodução por amostras pode diferir da síntese contínua do Python.

### Como ouvir e interpretar os resultados

Em Agudos.html, selecione o timbre e o motor. Cada versão toca três posições de X com Y no centro, escala ION, tom C4 e 120 BPM. O comparador iguala o nível médio de cada par. No MP3, cada grupo começa com a versão 1.3 e repete as três notas na 1.4 do Python. A ordem é L.00, L.02, a.21, a.26, c.51 e S.75.

Medimos a fração de energia acima de 2,5 vezes a frequência nominal da nota entre 50 e 270 ms depois do ataque, a 44,1 kHz. O teste usa o áudio Web Audio antes do compressor e o áudio do modelo Python antes da codificação em MP3. Valores mais próximos de zero indicam maior participação dos agudos. A queda é a diferença entre a primeira e a última nota, contando aumentos como queda zero. As 25 funções sem escala e os dois ritmos com baixo afinado usam um limite fixo de 2 kHz apenas para consulta e ficam fora deste resumo.

| Motor | Queda maior que 3 dB em 73 timbres, v1.3 → v1.4 | Queda média, v1.3 → v1.4 |
| --- | --- | --- |
| Painel HTML | 11 → 8 | 1,06 → 1,07 dB |
| Python | 19 → 7 | 2,41 → 0,91 dB |

Em a.21, a participação dos agudos em C6 aumentou 4,14 dB no HTML e 12,42 dB no Python. Em a.26, aumentou 3,83 e 13,75 dB, respectivamente. No painel, houve menos quedas grandes, mas a média ficou praticamente igual. Um timbre pode perder harmônicos de propósito conforme o filtro ou o envelope.

### Limites da referência

O ajuste reutiliza as medições de 13 bandas dos vídeos da versão 1.3. As curvas usam a primeira parte dos dados e dois gestos simulados a 44,1 kHz. Para acompanhar as revisões, comparamos outra parte das mesmas gravações com uma varredura contínua de X e Y do Python a 48 kHz. Essa verificação foi consultada durante o ajuste. Os gestos dos vídeos variam e não há pares de notas isoladas tocadas no aparelho nas mesmas condições.

Nos 75 programas com escala, a distância espectral média caiu de 5,553 para 5,401 dB e a mediana subiu de 4,845 para 4,975 dB. Houve 55 resultados mais próximos, 19 mais distantes e um empate na precisão da tabela. O maior aumento ocorreu em c.51, com 2,042 dB. Em a.21, a.26 e S.75, o ganho de brilho nas notas altas do Python também veio acompanhado de maior distância na varredura geral. A medição de brilho por nota não comprova fidelidade ao KO-1.

### Reprodução dos testes

Execute `python setup.py --test` na raiz. Com o ambiente do projeto ativo, use os comandos abaixo para refazer as curvas a partir dos perfis da versão 1.3 e reconstruir o painel.

~~~sh
python skills/kaossilator-composer/scripts/fit_register.py
python skills/kaossilator-composer/scripts/check_tracking.py
python build_catalog.py
~~~

Para gerar novamente o comparador, salve o painel da versão 1.3 em `output/ko13.html`. Com Playwright e NumPy instalados, execute `python test_web_audio.py "<caminho do executável Chromium>"`. O teste grava `output/old_web.npy` e `output/new_web.npy`. Execute `python build_treble.py` no ambiente do projeto. O painel e o comparador já distribuídos funcionam offline sem essas ferramentas.

## Histórico da versão 1.3

[Comparar os 100 timbres](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.4.0/Comparar.html) · [Ouvir dez dos 31 ajustes novos](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.4.0/previews/ko1-31-antes-depois.mp3) · [Referências e tempos](../skills/kaossilator-composer/references/listening.csv) · [Varreduras](../skills/kaossilator-composer/references/gestures.csv) · [Outros tons e escalas](../skills/kaossilator-composer/references/registers.csv)

Todos os programas têm um perfil individual de 13 bandas. Os 69 perfis da versão 1.2 foram preservados. Nos outros 31, mantive as bases harmônicas ou polifônicas anteriores e calibrei o resultado com o código visível em vídeo. A associação das gravações antigas de Kimura continua sendo uma hipótese. A opção `python compose.py --calibration` mostra o link e o ganho da etapa inicial de nivelamento para cada programa.

A [demonstração de Felix Hamburg](https://www.youtube.com/watch?v=JtI89mlCQKM&t=7s) passa da vinheta para L.01 e termina em P.99. Ela fornece 99 intervalos, incluindo os 30 novos de L.02 a S.75. Para L.00 Ambient Lead, usei [RegisCartoons entre 55 e 60 segundos](https://www.youtube.com/watch?v=BUwT1UL-HKk&t=55s). O visor do KO-1 amarelo mostra L.00 antes da mudança para L.01. Essa gravação tem outra cadeia de captação. Os intervalos são aproximados e evitam as trocas de programa. O projeto inclui medidas de espectro e áudio sintetizado pelo Composer. Não inclui áudio extraído dos vídeos.

### Resultados

Cada número abaixo é a mediana do desvio de forma espectral. Quanto menor, mais próximo do trecho de referência nessa medida.

| Grupo e ensaio | Antes | Ajustado | Casos com redução |
|---|---:|---:|---:|
| 31 novos, quatro posições fixas | 9,171 dB | 4,555 dB | 31 de 31 |
| 31 novos, duas varreduras | 8,395 dB | 3,525 dB | 31 de 31 |
| 31 novos, três outras combinações de tom e escala | 9,201 dB | 4,295 dB | 88 de 93 |
| 100 programas, quatro posições fixas | 11,186 dB | 5,710 dB | 100 de 100 |
| 100 programas, duas varreduras | 10,543 dB | 5,170 dB | 100 de 100 |

No comparador, “Antes” significa antes do primeiro ajuste por vídeo de cada programa. Para os 31 desta versão, é o modelo da versão 1.2. Nos 69 restantes, é o da versão 1.1. Os resultados dos 100 juntos comparam os ajustes acumulados. Os dois primeiros ensaios orientaram as revisões de síntese. O [teste adicional](../skills/kaossilator-composer/scripts/check_registers.py) foi executado depois de fixar os parâmetros. As combinações usam G3 dórico, D4 com altura contínua e F4 eólio, a 104 BPM. Houve cinco aumentos de 0,123 a 0,794 dB. Ocorreram em a.24, b.33, b.47 e c.57 em G3 e em b.41 em F4.

A coluna `reference_blocks_dB` de [listening.csv](../skills/kaossilator-composer/references/listening.csv) mede a diferença entre os dois grupos de janelas do próprio vídeo. A mediana nos 31 novos é 1,172 dB. Isso ajuda a interpretar o efeito da variação de gesto dentro de cada trecho. A comparação usa sempre as mesmas gravações e não substitui medições do aparelho com X, Y e altura controlados. A métrica não mede identidade perceptiva, ataque, comportamento estéreo ou fidelidade dos ritmos.

O [MP3 novo](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.4.0/previews/ko1-31-antes-depois.mp3) apresenta L.00, L.02, a.21, a.23, a.26, b.39, b.44, c.51, c.57 e S.75. Cada par contém dois segundos de cada versão, sempre com a anterior primeiro. O gráfico do comparador usa as varreduras nos dois sentidos e mostra até −40 dB. A reprodução usa uma delas e ajusta o nível para escuta. Em d.82 alterna os lados do pad.

### Medição e alcance

A saída de áudio foi analisada em estéreo a 24 kHz. O arquivo [listening.json](../skills/kaossilator-composer/assets/listening.json) contém o código, os limites do intervalo em segundos e dois vetores de magnitudes relativas para cada programa.

A análise soma a potência dos canais por banda em janelas Hann de 2.048 pontos a cada 50 ms. Os limites em Hz são 30, 60, 100, 160, 250, 400, 630, 1.000, 1.600, 2.500, 4.000, 6.300, 9.500 e 11.500. Excluí os quadros de baixa energia, mais de 23 dB abaixo do pico do trecho ou abaixo do piso de captura. Cada quadro contribui com a raiz da energia por banda normalizada pela energia total em amplitude. A média de cada grupo é expressa em dB relativos à banda mais forte, arredondada a 1 dB e limitada a −63 dB na referência. Grupos alternados de seis quadros separam ajuste e conferência. Janelas próximas se sobrepõem e vêm da mesma execução.

O [ajuste](../skills/kaossilator-composer/scripts/fit_listening.py) usa quatro posições XY em C4, escala ION e 120 BPM a 44,1 kHz. As correções suavizadas são limitadas entre −8,8 e +8 dB, com compensação de nível de até ±6 dB. O filtro FIR de fase mínima é idêntico nos dois canais para manter o panorama. Os parâmetros do filtro são escolhas do modelo. A versão 1.3 também ajusta os parciais e registros de leads, instrumentos acústicos e acordes, a modulação de fase de VPM Bass, a saturação de Dist Saw Bass e a filtragem de Voice Looper. Os detalhes estão em [refine_profile](../skills/kaossilator-composer/scripts/voices.py). O modo synth e o sampler externo ignoram os perfis de vídeo.

O desvio mede a diferença de forma entre dois espectros. Para cada banda, aplico um piso de −40 dB aos valores relativos A e B e calculo o peso 10 elevado a max(A,B)/35. O resultado é o desvio padrão ponderado de A − B, retirando o ganho global. Nos kits, a proporção de sons tocados de cada lado do pad afeta a comparação.

### Placa e saídas

O [guia da Korg](https://cdn.korg.com/us/support/download/files/1cad02bd331ede4767ce5387accfb4f4.pdf?response-content-disposition=inline%3Bfilename%3DKO1_EasyStart.pdf&response-content-type=application%2Fpdf%3B) descreve a saída RCA estéreo e o controle de volume exclusivo dos fones. O [registro da placa de saída](https://getlofi.com/circuit-bending-kaossilator-internal-controls/) mostra a área de entrada sem uso no KO-1. O relato de alteração do clock demonstra que a velocidade do circuito afeta a afinação. A modificação descrita pelo autor não faz parte do instrumento de fábrica.

No painel, um único ganho é aplicado ao banco inteiro para preservar a relação de nível entre programas. O controle Fones regula a escuta local após a mistura e também o player de Prisma. Um compressor protege a monitoração dos picos de sobreposição. A gravação dos gestos e o render Python independem de Fones. Na partitura, `"normalize": false` desativa a normalização da exportação para testes com ganho fixo. É preciso manter margem de pico para evitar saturação.

As fontes consultadas não permitiram confirmar o esquema elétrico completo, o modelo do DAC, a frequência de amostragem interna, os filtros analógicos ou a distorção da saída. A demonstração também passa por compressão e por uma cadeia de reprodução desconhecida. Para separar o efeito da placa do efeito de cada programa, faltam medições diretas do LINE OUT do KO-1 com nível conhecido e gestos controlados. Nenhuma curva elétrica hipotética foi adicionada.

### FREE Kaoss.zip

Os [19 arquivos analisados](../skills/kaossilator-composer/references/free-kaoss.csv) são estéreo a 44,1 kHz. Há 16 WAVs de 24 bits e três baixos de 16 bits. O arquivo de texto aponta para a Polynominal, que [apresenta a versão gratuita como Pro+](https://www.polynominal.com/sample-packs/Korg-Kaossilator-pro-plus/). O CSV indica o espectro mais próximo dentro da mesma família no catálogo de 100 programas. Essa comparação não identifica presets. Mantive os arquivos separados da calibração do KO-1.

### Reproduzir os testes da versão 1.3

Na raiz da biblioteca com o ambiente Python do projeto ativo, os três primeiros comandos usam apenas dados locais. O quarto é opcional e requer o ZIP fornecido.

~~~sh
python skills/kaossilator-composer/scripts/fit_listening.py
python skills/kaossilator-composer/scripts/check_listening.py
python skills/kaossilator-composer/scripts/check_registers.py
python skills/kaossilator-composer/scripts/compare_free.py "FREE Kaoss.zip"
~~~

## Histórico da versão 1.1

O [relatório dos 71 ajustes de nível](../skills/kaossilator-composer/references/levels.csv) descreve a etapa anterior à equalização. A coluna candidate fica vazia onde ainda faltava referência naquela versão.

### Dois acordes

A versão 1.1 aproveita duas gravações de Kimura que a versão anterior reproduzia apenas pelo sampler. O [analisador polifônico](../skills/kaossilator-composer/scripts/polyphonic.py) mede picos em janelas de 90 ms a cada 100 ms. Cada pico recebe uma única voz, mesmo quando duas notas compartilham um harmônico. A ressíntese controla a fase em tempo contínuo, a envoltória de cada parcial e a transposição.

| Programa estimado | Origem | Evidência na gravação | Antes | Depois |
|---|---|---|---:|---:|
| c.51 Sine Chord | C01 | Quatro componentes quase senoidais em cerca de 156, 233, 262 e 392 Hz | 0,2895 | 0,9847 |
| c.57 E.Piano Chord | C02 | Acorde maior com sétima maior, ataque brilhante e decaimento desigual de 33 componentes | 0,3874 | 0,9990 |

Valores do [teste dos acordes](../skills/kaossilator-composer/references/chords.csv) são medianas do cosseno entre magnitudes espectrais de 25 janelas de 80 ms por arquivo, deslocadas 50 ms do ajuste. A entrada usa C3, Y em 0 para c.51 e 0,8 para c.57. A comparação usa as próprias gravações, com sobreposição entre as janelas de ajuste e verificação. A métrica difere da usada nos 29 timbres monofônicos. Não representa uma porcentagem de fidelidade ao instrumento. O controle de oitava em c.51 e a posição menor em c.57 foram modelados a partir do manual. A gravação não permite confirmar a resposta em todo o eixo Y.

### Nível relativo de 71 programas

Para cada um dos 100 programas, [levels.py](../skills/kaossilator-composer/scripts/levels.py) renderiza 12 posições de X e Y em C4, ION e 120 BPM a 44,1 kHz. Calcula o maior RMS estéreo de janelas de 50 ms em cada toque e toma a mediana por programa. O alvo de −6,337 dBFS é a mediana dos 29 modelos anteriores. Os outros 71 recebem ganho fixo limitado a ±9 dB antes da mistura. Em quatro posições diferentes a 48 kHz por programa, a mediana do desvio absoluto em relação ao alvo caiu de 3,224 para 0,125 dB. São medições internas antes da normalização do arquivo final. O ajuste afeta o equilíbrio entre pistas, sem identificar o timbre de fábrica, o volume do LINE OUT ou a intensidade percebida. A normalização pode cancelar o ganho num solo.

### Novas fontes gratuitas

O banco local tem 33 arquivos. O novo [kaossilator de electrafa](https://op1.fun/users/electrafa/patches/kaossilator1) está disponível sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A prévia foi convertida para mono, aparada, normalizada e finalizada com um fade curto. A altura dominante de aproximadamente 65 Hz fundamenta a referência C2. O autor não identifica o modelo nem o programa, por isso E01 é opcional e não foi atribuído a um preset. Para experimentar, use `python compose.py --audition b.37 --key C4 --bank E01 --out output/electrafa --mp3`. A escolha de b.37 neste comando apenas aplica o filtro do programa.

O [SoundAction 243 de alexarje](https://freesound.org/people/alexarje/sounds/863221/) foi descartado após verificar o [registro visual](https://www.youtube.com/watch?v=gAz2S64ktOE) de um tablet. Bancos Pro e Pro+ e performances com múltiplas camadas também foram excluídos. Nenhum material pago foi usado.

## Material

A tabela de programas, as funções dos eixos e as exceções de escala e Gate Arp seguem o [manual do KO-1](https://cdn.korg.com/us/support/download/files/add573f2abdf65fae445ef780be8bb40.pdf). Os intervalos e as janelas de gate em [panel.json](../skills/kaossilator-composer/assets/panel.json) seguem a [folha de parâmetros](https://cdn.korg.com/jp/support/download/files/6755c1cef42f237c5369f86d13c82f19.pdf). As posições das barras foram medidas na figura vetorial, arredondadas para 1/96 de tempo e convertidas em frações de tempo. Isso preserva os deslocamentos de swing indicados na figura. A tabela documenta a intenção do painel. Os circuitos, algoritmos, padrões de bateria e parâmetros de efeitos foram estimados.

A referência sonora veio das 32 prévias públicas de amostras do [KORG KAOSSILATOR PACK de Kimura Taro](https://op1.fun/users/taro/packs/korg-kaossilator-pack) e da [segunda página](https://op1.fun/users/taro/packs/korg-kaossilator-pack?page=2). Os arquivos MP3 a 44,1 kHz têm cerca de seis segundos incluindo silêncio. O download dos patches OP-1 em AIFF retornou erro HTTP 500. Cada arquivo FLAC local preserva o trecho útil decodificado do MP3. A conversão mantém as limitações da compressão de origem. Os nomes A01–07, B01–17, C01–02, L01–03 e S01–03 são do autor das amostras. Não há confirmação de número de programa, revisão do aparelho ou posição XY. Os arquivos de terceiros ficam fora do pacote portátil.

## Como foram medidos os perfis históricos de Kimura

1. Localizar o sinal, aparar silêncio, registrar ataque, duração e SHA-256. Estimar pelo espectro a referência de altura entre C2 e C3. Para ruídos, quedas de afinação e acordes, a altura é uma convenção para transposição.
2. Medir 32 regiões harmônicas em janelas Hann de 80 ms a cada 120 ms, nos primeiros três segundos úteis. Salvar amplitudes relativas em [profiles.json](../skills/kaossilator-composer/assets/profiles.json). Os perfis não contêm áudio PCM.
3. Combinar os perfis com vozes de síntese por meio de adição de parciais com fase contínua. A contribuição do perfil é maior no centro de Y. O restante vem de osciladores, filtros, ruído, envelopes, modulação e efeitos. A seleção das 29 associações em [calibrate.py](../skills/kaossilator-composer/scripts/calibrate.py) é uma hipótese de timbre por família. A05 continua disponível pelo sampler. C01 e C02 agora usam o analisador polifônico acima.
4. Comparar cada saída mono com a respectiva referência em janelas deslocadas 60 ms dos centros do ajuste, com a altura de referência e Y em 0,5. Calcular o cosseno entre vetores de 32 amplitudes e tomar a mediana por associação. O resultado é insensível ao ganho global. As janelas vizinhas compartilham áudio. O teste usa as mesmas gravações de ajuste e não constitui validação independente.

## Resultado dos 29 ajustes monofônicos

A mediana das 29 medianas passou de **0,8564 para 0,9930**. Houve 28 aumentos e um empate na precisão de quatro casas. O menor valor ajustado foi 0,7413 em b.38 com B05. Consulte o [CSV completo](../skills/kaossilator-composer/references/benchmark.csv). A métrica não mede identidade perceptiva, ataque, nível, estéreo, fase, ruído, outros pontos do pad ou correspondência real dos nomes. Para validar esses aspectos faltam capturas identificadas do LINE OUT do KO-1 em várias alturas e posições de Y, incluindo as caudas de efeitos, ritmos e gates.

## Reprodução local

Na raiz da biblioteca, com o Python do ambiente .venv-kaossilator, use os comandos abaixo. O caminho de referência corresponde à pasta local de trabalho. Para refazer a calibração em outra máquina use os 32 arquivos Kaoss_*.mp3 de que disponha com permissão. O primeiro comando sobrescreve os perfis e prepara o banco local. O segundo gera o CSV.

~~~sh
python skills/kaossilator-composer/scripts/calibrate.py --folder ../Calibracao/kimura --copy-local
python skills/kaossilator-composer/scripts/benchmark.py ../Calibracao/kimura output/benchmark.csv
python skills/kaossilator-composer/scripts/polyphonic.py ../Calibracao/kimura
python skills/kaossilator-composer/scripts/levels.py
python skills/kaossilator-composer/scripts/check_chords.py ../Calibracao/kimura --preview previews/acordes.mp3
python skills/kaossilator-composer/scripts/calibrate.py --electrafa ../Calibracao/electrafa.mp3 --copy-local
python skills/kaossilator-composer/scripts/calibrate.py --sample meu-do.wav --note 60
~~~

O último comando mede apenas uma nota pessoal em C4 e imprime seu perfil. Para ouvir uma amostra no instrumento use, por exemplo, `python compose.py --audition a.21 --key C3 --bank A02 --out output/piano --mp3`. O sampler transpõe a gravação uma vez por toque e usa o envelope e o processamento do programa. Uma amostra curta termina mesmo se o dedo permanecer no pad.
