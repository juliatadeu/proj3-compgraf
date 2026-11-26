# Projeto 3 — Mesa de trabalho com luminária articulada

Cena 3D em OpenGL 4.1 (core) com mesa, chão, parede, luminária articulada animada e esfera metálica com reflexão de ambiente. Implementa amostragem múltipla (MSAA 4x), sombras planares com stencil buffer e câmera orbital interativa.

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

Na inicialização, o终端 mostra:

```text
RGB
Amostras MSAA do framebuffer: 4
Controles: arrastar = orbitar | roda = zoom | ESPAÇO = pausa | R = reset | E = reflexão | S = sombras | M = MSAA | ESC/Q = sair
```

## Controles

| Ação | Controle |
|---|---|
| Orbitar câmera | Arrastar com botão esquerdo do mouse |
| Aproximar/afastar | Roda do mouse |
| Pausar/retomar animação | `ESPAÇO` |
| Reiniciar animação | `R` |
| Ligar/desligar reflexão da esfera | `E` |
| Ligar/desligar sombras planares | `S` |
| Ligar/desligar MSAA | `M` |
| Encerrar | `ESC` ou `Q` |

## Estrutura

```text
proj3/
├── python/
│   ├── main_lamp_proj3.py        # aplicação, cena e loop GLFW
│   ├── geometry.py               # Box, Cylinder e Plane
│   ├── orbit_camera.py           # câmera orbital com mouse
│   ├── lamp_animation.py         # animação por tempo (engine)
│   ├── environment_reflection.py # reflexão com cubemap
│   ├── shadow_planar.py          # sombras planares com stencil
│   ├── capture_frame.py          # captura de frames para comparação
│   └── módulos reaproveitados do Projeto 2
├── shaders/lamp/                 # shaders GLSL da cena
├── images/                       # cubemap reaproveitado do Projeto 2
├── screenshots/                  # imagens usadas no relatório
├── relatorio.pdf                 # relatório em PDF
└── proj3.pdf                     # enunciado
```

## Verificação e capturas

O script `capture_frame.py` congela a animação em um instante e salva uma imagem. Exemplos:

```bash
cd proj3/python
python3 capture_frame.py screenshots/cena_com_msaa.png t=0.8
python3 capture_frame.py screenshots/cena_sem_msaa.png sem-msaa t=0.8
python3 capture_frame.py screenshots/reflexao_ligada.png t=0.8
python3 capture_frame.py screenshots/reflexao_desligada.png sem-reflexao t=0.8
python3 capture_frame.py screenshots/sombras_ligadas.png t=0.8
python3 capture_frame.py screenshots/sombras_desligadas.png sem-sombras t=0.8
```

Saída esperada: `Amostras MSAA: 4` e `Erro OpenGL após captura: 0x0`.

## Screenshots

- `screenshots/cena_com_msaa.png`
- `screenshots/cena_sem_msaa.png`
- `screenshots/reflexao_ligada.png`
- `screenshots/reflexao_desligada.png`
- `screenshots/sombras_ligadas.png`
- `screenshots/sombras_desligadas.png`

## Vídeo demonstrativo

Grave 10 a 20 segundos mostrando, nesta ordem:

1. a cena completa;
2. a câmera sendo orbitada com o mouse e com a roda;
3. a animação da luminária (inclinação das juntas e salto);
4. `S` alternando sombras e `E` alternando reflexão.

Em Linux, uma opção é usar OBS Studio (captura de janela) ou `ffmpeg -f x11grab -framerate 30 -i :0.0 -t 15 video.mp4`. O vídeo deve ser curto e incluir áudio apenas se desejar.
