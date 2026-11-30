from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "relatorio.pdf"
SHOTS = ROOT / "screenshots"

styles = getSampleStyleSheet()
body = ParagraphStyle(
    "Corpo",
    parent=styles["BodyText"],
    fontSize=10,
    leading=14,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)
title = ParagraphStyle("Titulo", parent=styles["Title"], fontSize=18, spaceAfter=10)
heading = ParagraphStyle("Secao", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
caption = ParagraphStyle("Legenda", parent=styles["Normal"], fontSize=8, alignment=1, spaceAfter=10)

story = []


def h(text):
    story.append(Paragraph(text, heading))


def p(text):
    story.append(Paragraph(text, body))


def figure(name, text, width=460):
    path = SHOTS / name
    story.append(Image(str(path), width=width, height=width * 800 / 1120))
    story.append(Paragraph(text, caption))


story.append(Paragraph("Relatório — Projeto 3: Animação e Técnicas de Renderização", title))
p(
    "INF1761 — Computação Gráfica, PUC-Rio. Trabalho individual.<br/>"
    "<b>Júlia Tadeu Neves de Azevedo</b> — matrícula 2312392. Cena: uma mesa de trabalho com uma luminária articulada."
)

h("1. Introdução e objetivo")
p(
    "Este trabalho implementa uma cena 3D individual com objetos simples sobre um chão, iluminada por uma fonte pontual, "
    "e uma técnica de fidelidade: amostragem múltipla (MSAA). Como técnicas adicionais, foram implementadas a animação "
    "de uma luminária articulada, a reflexão de ambiente em uma esfera metálica e shadow mapping com PCF para todos os objetos. "
    "O objetivo foi atender ao enunciado com uma implementação simples, organizada e tecnicamente correta, "
    "reaproveitando a estrutura do Projeto 2 sem alterar o código original."
)

h("2. Descrição da cena desenvolvida")
p(
    "A cena contém um chão, uma parede ao fundo, uma mesa de madeira com quatro pernas, uma luminária articulada apoiada "
    "sobre a mesa, uma esfera metálica decorativa e uma fonte de luz pontual localizada na cabeça da luminária. "
    "O fundo usa o cubemap do Projeto 2. A luminária é o elemento principal: base, braços, cotovelo e cabeça "
    "formam uma hierarquia de juntas que salta inteira. As cores são sóbrias (madeira, cinza e cobre) e a luz quente da luminária cria "
    "contraste com o fundo. A câmera orbital permite visualizar todos os elementos. A figura 1 mostra a cena no instante de repouso."
)
figure("cena_com_msaa.png", "Figura 1 — Cena completa com MSAA habilitado (t = 0,0 s).")

h("3. Tecnologias utilizadas")
p(
    "Python 3, OpenGL 4.1 core, PyOpenGL, GLFW, PyGLM, NumPy e Pillow. Os shaders são GLSL 410 core. "
    "Foram reaproveitados os módulos Node, Transform, State, Scene, Shader, Light, Material, Sphere, Grid, "
    "TexCube, SkyBox e Camera3D do Projeto 2. Os módulos criados foram geometry.py (caixa, cilindro e plano), "
    "orbit_camera.py, lamp_animation.py, environment_reflection.py e shadow_map.py, além dos shaders em shaders/lamp/."
)

h("4. Descrição da implementação da cena base")
p(
    "As primitivas Box, Cylinder e Plane seguem a convenção de atributos do Projeto 2: posição na localização 0, "
    "normal na 1, tangente na 2 e UV na 3. Cada objeto é um Node com Transform e Material. A hierarquia da luminária "
    "usa Transform para cada junta, de modo que a rotação do braço inferior arrasta o cotovelo, a cabeça e a luz. "
    "A iluminação é Blinn-Phong calculada em espaço de mundo: os uniforms Mvp, Mv e Mn vêm de State, e a luz é load "
    "com o reference apontando para o nó da cabeça. Assim, a posição da fonte acompanha automaticamente a animação."
)

h("5. Explicação da amostragem múltipla")
p(
    "O contexto GLFW foi criado com glfw.window_hint(glfw.SAMPLES, 4) e o OpenGL com glEnable(GL_MULTISAMPLE). "
    "A consulta glGetIntegerv(GL_SAMPLES) retornou 4, confirmando que o framebuffer realmente possui quatro amostras. "
    "A tecla M desliga e liga GL_MULTISAMPLE, permitindo comparar a mesma cena com e sem suavização. "
    "Comparando as imagens capturadas no mesmo instante t = 0,0 s, 2327 pixels apresentaram alguma diferença e a diferença "
    "máxima por canal foi 156; as mudanças aparecem principalmente nas bordas inclinadas da mesa, da luminária e da esfera. "
    "O benchmark indicou cerca de 31,7 ms/quadro com MSAA e 29,3 ms/quadro sem MSAA, um custo aproximado de 2,4 ms (8%)."
)
figure("cena_sem_msaa.png", "Figura 2 — Sem MSAA: bordas com serrilhado mais visível, no mesmo instante da figura 1.")

h("6. Explicação da animação da luminária")
p(
    "LampAnimation é uma Engine que acumula tempo (dt) e recalcula as matrizes das juntas a cada quadro, sem simulação "
    "física. O braço inferior, o cotovelo e a cabeça oscilam com funções senoidais de amplitudes 11°, 20° e 24° "
    "em torno das posições de repouso. O salto usa meio seno no primeiro 40% de um ciclo de 4 segundos e é aplicado "
    "à raiz da hierarquia, de modo que a luminária inteira, incluindo a base, se eleva e retorna à posição inicial. "
    "A amplitude vertical é de 0,25 unidade. ESPAÇO pausa/retoma e R reinicia. A figura 3 mostra o instante de altura máxima do salto."
)
figure(
    "shadow_mapping_salto.png",
    "Figura 3 — Luminária no ponto mais alto do salto (t = 0,8 s); as sombras acompanham o movimento.",
)

h("7. Explicação da reflexão de ambiente")
p(
    "O cubemap cross 4x3 do Projeto 2 (images/a.jpg) é carregado por TexCube e associado ao samplerCube skybox. "
    "O shader reflection_fragment.glsl calcula R = reflect(-V, N), consulta texture(skybox, R) e mistura o resultado "
    "com a cor Blinn-Phong usando um fator de Fresnel simples. Portanto, a reflexão é efetivamente calculada pelo shader, "
    "não apenas aplicada como textura difusa. A tecla E alterna a intensidade entre 1 e 0. "
    "Na comparação das capturas em t = 1,6 s, 3893 pixels mudaram (limiar maior que 8 por canal; diferença máxima 82), "
    "concentrados na região da esfera (x de 411 a 486, y de 312 a 387). O custo medido foi de aproximadamente 1,2 ms/quadro."
)
figure("reflexao_ligada.png", "Figura 4 — Esfera com reflexão de ambiente ativa (t = 1,6 s).")
figure("reflexao_desligada.png", "Figura 5 — Esfera sem reflexão.")

h("8. Explicação do shadow mapping com PCF")
p(
    "Na passada de profundidade, todos os objetos opacos da cena são desenhados do ponto de vista da luz em um FBO "
    "com textura de profundidade de 2048x2048 (alternável entre 1024, 2048 e 4096). A luz pontual é aproximada por uma "
    "projeção em perspectiva de 140°, com near = 1,0 e far = 20; um cubemap de sombra seria mais exato, mas exigiria "
    "seis passadas. A passada da luz usa polygon offset para evitar autosombreamento e não descarta front faces. "
    "Na passada de cor, o fragmento é deslocado ao longo da normal por shadowNormalOffset * (1 - dot(N, L)), "
    "transformado para o espaço da luz com uLightSpaceMatrix, dividido por w e remapeado para [0,1]. "
    "O sampler2DShadow compara com shadowBias constante e o PCF 5x5 suaviza as bordas com spread ajustável. "
    "Fragmentos fora do frustum da luz são considerados iluminados. Light.world_position é atualizada uma vez por frame "
    "e alimenta lpos e a matriz da luz, de modo que a sombra acompanha a animação sem divergência. "
    "As teclas S, D, [ ], -/+, ,/. e T alternam o efeito, mostram o depth map e ajustam os parâmetros. "
    "O benchmark mostrou que esta é a técnica mais cara: cerca de 31,7 ms/quadro com sombras contra 13,7 ms/quadro sem sombras."
)
figure("shadow_mapping_ligadas.png", "Figura 6 — Sombras por shadow mapping com PCF 5x5 (t = 0,0 s).")
figure("shadow_mapping_desligadas.png", "Figura 7 — Cena sem sombras, para comparação.")
figure("depth_map.png", "Figura 8 — Depth map da luz visualizado com a tecla D.")

h("9. Análise dos resultados visuais")
p(
    "A cena apresenta boa composição: a luminária ocupa o lado direito, a esfera metálica equilibra o lado esquerdo "
    "e a luz quente destaca a mesa e o piso. O MSAA suaviza as bordas sem alterar cores. A reflexão é perceptível "
    "na esfera e muda com o ângulo da câmera, pois depende da direção refletida. As sombras aparecem no tampo, "
    "no chão e na parede, e acompanham a luz quando a luminária se move; a figura 3 mostra o salto com as sombras atualizadas. "
    "As figuras 1 a 8 foram geradas com capture_frame.py a partir da aplicação real."
)

h("10. Análise de desempenho")
p(
    "Os tempos foram medidos com benchmark.py em 1120x800, com vsync desativado, 60 quadros por configuração e média de "
    "duas execuções. A máquina usada roda WSL2 com Mesa llvmpipe, ou seja, a rasterização é feita por software; por isso, "
    "os FPS absolutos são baixos e não representam o desempenho de uma GPU. O mais relevante é o custo relativo de cada técnica."
)
performance = [
    ["Configuração", "ms/quadro", "FPS"],
    ["Completo (MSAA + sombras + reflexão)", "31,7", "31,5"],
    ["Sem MSAA", "29,3", "34,1"],
    ["Sem sombras", "13,7", "73,2"],
    ["Sem reflexão", "30,5", "32,8"],
    ["Somente cena base", "11,7", "85,8"],
]
table = Table(performance, colWidths=[9.0 * cm, 3.0 * cm, 2.8 * cm])
table.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d9e2f3")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#888888")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f3f3")]),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]
    )
)
story.append(table)
p(
    "O shadow mapping é o item mais caro: adiciona uma passada de profundidade e 25 consultas PCF por fragmento iluminado, "
    "quase dobrando o tempo de quadro nesta máquina. O MSAA 4x multiplica por quatro as amostras de cobertura por pixel, "
    "sem aumentar o número de desenhos, e custou cerca de 2,4 ms por quadro. A reflexão adiciona uma consulta ao cubemap "
    "por fragmento da esfera e custou cerca de 1,2 ms. A cena base sem os três efeitos ficou em 11,7 ms/quadro. "
    "O uso de uma única posição de luz compartilhada entre iluminação e sombras manteve o código simples."
)

h("11. Conclusão")
p(
    "A cena base, a técnica de fidelidade (MSAA), a animação da luminária, a reflexão de ambiente e o shadow mapping "
    "com PCF foram implementadas e testadas na aplicação. Os testes confirmaram 4 amostras MSAA, "
    "nenhum erro OpenGL durante a captura (0x0), movimento contínuo da luminária, reflexão perceptível e sombras "
    "projetadas entre objetos. O benchmark mostrou que o shadow mapping domina o custo, seguido do MSAA e da reflexão. "
    "Como limitação consciente, a luz pontual é aproximada por uma única projeção em perspectiva, com fragmentos fora "
    "do frustum tratados como iluminados. Para a entrega, o PDF, o código, os screenshots e o vídeo devem ser acompanhados "
    "dos links do repositório e do vídeo."
)

h("12. Repositório e vídeo")
p(
    "Repositório com o código-fonte: https://github.com/juliatadeu/proj3-compgraf. "
    "Vídeo demonstrativo: https://youtu.be/0UIGnwnKEAw."
)

doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    leftMargin=2 * cm,
    rightMargin=2 * cm,
    topMargin=2 * cm,
    bottomMargin=2 * cm,
    title="Relatorio Projeto 3 — Computacao Grafica",
    author="Júlia Tadeu Neves de Azevedo",
)
doc.build(story)
print("PDF gerado:", OUT)
