# Projeto 3 — Mesa de trabalho com luminária articulada

**Autora:** Júlia Tadeu Neves de Azevedo — matrícula 2312392

Cena 3D em OpenGL 4.1 (core) com mesa, chão, parede, luminária articulada animada e esfera metálica com reflexão de ambiente. Implementa amostragem múltipla (MSAA 4x), shadow mapping com PCF 5x5, normal offset e visualização do mapa de profundidade.

## Requisitos

- Python 3.10+
- PyOpenGL, PyGLM, glfw, Pillow e numpy

Instalação:

```bash
python3 -m pip install PyOpenGL PyGLM glfw Pillow numpy
```

No Linux/WSL com X11, mantenha `DISPLAY` configurado. O arquivo principal define automaticamente `PYOPENGL_PLATFORM=glx`, pois o GLFW cria contexto GLX.

## Execução

```bash
cd proj3/python
python3 main_lamp_proj3.py
```

Na inicialização, o terminal mostra:

```text
RGB
Sombras: shadow map, perspectiva 140°, near 1.0, far 20, PCF 5x5, polygon offset
Sombras: on | bias 0.0005 | offset 0.030 | spread 2.00 | map 2048²
Amostras MSAA do framebuffer: 4
Bits de stencil do framebuffer: 8
Controles: arrastar = orbitar | roda = zoom | ESPAÇO = pausa | R = reset | E = reflexão | M = MSAA
Sombras: S liga/desliga | D depth map | [ ] bias | - + normal offset | , . spread | T resolução | ESC/Q = sair
```

## Controles

| Ação | Controle |
|---|---|
| Orbitar câmera | Arrastar com botão esquerdo do mouse |
| Aproximar/afastar | Roda do mouse |
| Pausar/retomar animação | `ESPAÇO` |
| Reiniciar animação | `R` |
| Ligar/desligar reflexão da esfera | `E` |
| Ligar/desligar shadow mapping | `S` |
| Visualizar o depth map | `D` |
| Diminuir/aumentar `shadowBias` | `[` / `]` |
| Diminuir/aumentar `shadowNormalOffset` | `-` / `+` |
| Diminuir/aumentar `shadowSpread` | `,` / `.` |
| Alternar resolução (1024/2048/4096) | `T` |
| Ligar/desligar MSAA | `M` |
| Encerrar | `ESC` ou `Q` |

## Estrutura

```text
.
├── README.md                     # este arquivo
└── proj3/
    ├── python/
    │   ├── main_lamp_proj3.py        # aplicação, cena e loop GLFW
    │   ├── geometry.py               # Box, Cylinder e Plane
    │   ├── orbit_camera.py           # câmera orbital com mouse
    │   ├── lamp_animation.py         # animação por tempo (engine)
    │   ├── environment_reflection.py # reflexão com cubemap
    │   ├── shadow_map.py             # FBO de profundidade, matriz da luz e PCF
    │   ├── capture_frame.py          # captura de frames para comparação
    │   ├── benchmark.py              # medição de tempo por quadro
    │   └── módulos reaproveitados do Projeto 2
    ├── shaders/lamp/                 # shaders GLSL da cena
    ├── images/                       # cubemap reaproveitado do Projeto 2
    ├── screenshots/                  # imagens usadas no relatório
    ├── relatorio.docx                # relatório editável (Word)
    ├── relatorio.pdf                 # relatório em PDF para entrega
    └── proj3.pdf                     # enunciado
```

## Verificação e capturas

O script `capture_frame.py` congela a animação em um instante e salva uma imagem. Exemplos usados no relatório:

```bash
cd proj3/python
python3 capture_frame.py screenshots/cena_com_msaa.png t=0.0
python3 capture_frame.py screenshots/cena_sem_msaa.png sem-msaa t=0.0
python3 capture_frame.py screenshots/reflexao_ligada.png t=1.6
python3 capture_frame.py screenshots/reflexao_desligada.png sem-reflexao t=1.6
python3 capture_frame.py screenshots/shadow_mapping_ligadas.png t=0.0
python3 capture_frame.py screenshots/shadow_mapping_desligadas.png sem-sombras t=0.0
python3 capture_frame.py screenshots/shadow_mapping_salto.png t=0.8
python3 capture_frame.py screenshots/depth_map.png t=0.8 depth
```

Saída esperada: `Amostras MSAA: 4`, `Bits de stencil: 8` e `Erro OpenGL após captura: 0x0`.

Todos os objetos (chão, parede, mesa, pernas, lâmpada e esfera) são desenhados na passada de profundidade e recebem sombras na passada de cor. A luz pontual é aproximada por uma única projeção em perspectiva de 140°, com `near = 1.0` (evita incluir a cabeça da lâmpada e reduz a distorção do depth buffer) e `far = 20` (cobre toda a cena); um cubemap de sombra seria mais exato, mas custaria seis passadas. Fragmentos fora do frustum da luz são considerados iluminados. A passada da luz usa `GL_POLYGON_OFFSET_FILL` com `glPolygonOffset(2.0, 4.0)` e não faz culling de front faces. O PCF 5x5 usa `sampler2DShadow` com filtro linear, normal offset proporcional a `1 - dot(N, L)` e viés constante `shadowBias`. A matriz da luz e `lpos` vêm de `Light.world_position`, atualizada uma vez por frame em `draw_frame()`. Na animação, a luminária inteira sobe 0,25 unidade e retorna, enquanto as juntas oscilam.

## Desempenho medido

O script `benchmark.py` mede o tempo por quadro com vsync desativado:

```bash
cd proj3/python
python3 benchmark.py
```

Resultado nesta máquina (**WSL2, Mesa llvmpipe, renderização por software**, 1120x800, 60 quadros por configuração, média de duas execuções):

| Configuração | ms/quadro | FPS |
|---|---:|---:|
| Completo (MSAA + sombras + reflexão) | 31,7 | 31,5 |
| Sem MSAA | 29,3 | 34,1 |
| Sem sombras | 13,7 | 73,2 |
| Sem reflexão | 30,5 | 32,8 |
| Somente cena base | 11,7 | 85,8 |

Como a rasterização é feita por software, os FPS absolutos não representam o desempenho de uma GPU. O custo relativo mostra que o shadow mapping é a técnica mais cara, seguido do MSAA e da reflexão de ambiente.

## Screenshots

- `proj3/screenshots/cena_com_msaa.png`
- `proj3/screenshots/cena_sem_msaa.png`
- `proj3/screenshots/reflexao_ligada.png`
- `proj3/screenshots/reflexao_desligada.png`
- `proj3/screenshots/shadow_mapping_ligadas.png`
- `proj3/screenshots/shadow_mapping_desligadas.png`
- `proj3/screenshots/shadow_mapping_salto.png`
- `proj3/screenshots/depth_map.png`

## Relatório

O relatório está disponível em dois formatos:

- `proj3/relatorio.docx` — versão editável (Word);
- `proj3/relatorio.pdf` — versão para entrega, exigida pelo enunciado.

O DOCX contém as mesmas seções, figuras e tabela de desempenho do PDF. Para atualizar, edite o DOCX e exporte novamente em PDF.

## Vídeo demonstrativo

Grave 10 a 20 segundos mostrando, nesta ordem:

1. a cena completa;
2. a câmera sendo orbitada com o mouse e com a roda;
3. a animação da luminária (inclinação das juntas e salto) com as sombras acompanhando o movimento;
4. `S` alternando sombras, `D` mostrando o depth map e `E` alternando reflexão.

Em Linux, uma opção é usar OBS Studio (captura de janela) ou `ffmpeg -f x11grab -framerate 30 -i :0.0 -t 15 video.mp4`. O vídeo deve ser curto e incluir áudio apenas se desejar.

## Entrega

- Repositório com o código-fonte: **https://github.com/juliatadeu/proj3-compgraf**
- Vídeo demonstrativo: **https://youtu.be/0UIGnwnKEAw**
