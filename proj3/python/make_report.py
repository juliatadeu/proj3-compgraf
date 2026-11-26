from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer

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


story.append(Paragraph("Relatório — Projeto 3: Animacao e Tecnicas de Renderizacao", title))
p("INF1761 — Computação Gráfica, PUC-Rio. Trabalho individual. Cena: uma mesa de trabalho com uma luminária articulada.")

h("1. Introdução e objetivo")
p(
    "Este trabalho implementa uma cena 3D individual com objetos simples sobre um chão, iluminada por uma fonte pontual, "
    "e uma técnica de fidelidade: amostragem múltipla (MSAA). Como técnicas adicionais, foram implementadas a animação "
    "de uma luminária articulada, a reflexão de ambiente em uma esfera metálica e sombras planares usando stencil buffer. "
    "O objetivo foi atender ao enunciado com uma implementação simples, organizada e tecnicamente correta, "
    "reaproveitando a estrutura do Projeto 2 sem alterar o código original."
)

h("2. Descrição da cena desenvolvida")
p(
    "A cena contém um chão, uma parede ao fundo, uma mesa de madeira com quatro pernas, uma luminária articulada apoiada "
    "sobre a mesa, uma esfera metálica decorativa e uma fonte de luz pontual localizada na cabeça da luminária. "
    "O fundo usa o cubemap do Projeto 2. A luminária é o elemento principal: sua base, braço inferior, cotovelo, "
    "braço superior e cabeça formam uma hierarquia de juntas. As cores são sóbrias (madeira, cinza e cobre) e a luz "
    "quente da luminária cria contraste com o fundo. A câmera orbital permite visualizar todos os elementos."
)
figure("cena_com_msaa.png", "Figura 1 — Cena completa com MSAA habilitado (instante t = 0,8 s).")

h("3. Tecnologias utilizadas")
p(
    "Python 3, OpenGL 4.1 core, PyOpenGL, GLFW, PyGLM, NumPy e Pillow. Os shaders são GLSL 410 core. "
    "Foram reaproveitados os módulos Node, Transform, State, Scene, Shader, Light, Material, Sphere, Grid, "
    "Texture, TexCube, SkyBox e Camera3D do Projeto 2. Os módulos criados foram geometry.py (caixa, cilindro e plano), "
    "orbit_camera.py, lamp_animation.py, environment_reflection.py e shadow_planar.py, além dos shaders em shaders/lamp/."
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
    "Comparando as imagens capturadas no mesmo instante, 1980 pixels apresentaram alguma diferença e a diferença "
    "máxima por canal foi 160; as mudanças aparecem principalmente nas bordas inclinadas da mesa e da luminária."
)
figure("cena_com_msaa.png", "Figura 2 — Com MSAA: bordas suavizadas.")
figure("cena_sem_msaa.png", "Figura 3 — Sem MSAA: bordas com serrilhado mais visível.")

h("6. Explicação da animação da luminária")
p(
    "LampAnimation é uma Engine que acumula tempo (dt) e recalcula as matrizes das juntas a cada quadro, sem simulação "
    "física. O braço inferior, o cotovelo e a cabeça oscilam com funções senoidais de amplitudes 11°, 20° e 24° "
    "em torno das posições de repouso. O salto usa meio seno no primeiro 40% de um ciclo de 4 segundos: a luminária "
    "eleva-se até 0,38 unidade e retorna exatamente à posição inicial. ESPAÇO pausa/retoma e R reinicia. "
    "Em um teste com passos de 0,5 s, a posição da luz variou de (0,613; 2,836; -0,250) a (1,305; 2,589; -0,250), "
    "e o deslocamento vertical do salto foi 0,380 em t = 0,8 s e 0,000 em t = 1,6 s e t = 4,0 s."
)

h("7. Explicação da reflexão de ambiente")
p(
    "O cubemap cross 4x3 do Projeto 2 (images/a.jpg) é carregado por TexCube e associado ao samplerCube skybox. "
    "O shader reflection_fragment.glsl calcula R = reflect(-V, N), consulta texture(skybox, R) e mistura o resultado "
    "com a cor Blinn-Phong usando um fator de Fresnel simples. Portanto, a reflexão é efetivamente calculada pelo shader, "
    "não apenas aplicada como textura difusa. A tecla E alterna a intensidade entre 1 e 0. "
    "Na comparação das capturas em t = 1,6 s, 4045 pixels mudaram (limiar 8 por canal), concentrados na região da esfera "
    "(x de 411 a 486, y de 312 a 387)."
)
figure("reflexao_ligada.png", "Figura 4 — Esfera com reflexão de ambiente ativa (t = 1,6 s).")
figure("reflexao_desligada.png", "Figura 5 — Esfera sem reflexão.")

h("8. Explicação das sombras planares com stencil buffer")
p(
    "Para cada vértice P de um objeto e luz L, o shader de sombra calcula o ponto projetado no plano y = 0: "
    "Q = L + (Ly / (Ly - Py)) · (P - L). Na primeira passagem, a silhueta projetada é desenhada com "
    "glStencilFunc(GL_ALWAYS, 1, 0xFF) e glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE); o depth mask é desligado para "
    "que a marcação não seja perdida. Na segunda passagem, um quad no chão (y = 0,003) é desenhado somente onde "
    "glStencilFunc(GL_EQUAL, 1, 0xFF), com blending translúcido. Isso evita artefatos fora da região da sombra. "
    "A tecla S alterna o efeito. A comparação das capturas em t = 2,0 s mostrou 135870 pixels diferentes (limiar 8), "
    "na faixa do piso (y de 378 a 753)."
)
figure("sombras_ligadas.png", "Figura 6 — Sombras planares geradas com stencil buffer (t = 2,0 s).")
figure("sombras_desligadas.png", "Figura 7 — Cena sem sombras, para comparação.")

h("9. Análise dos resultados visuais")
p(
    "A cena apresenta boa composição: a luminária ocupa o lado direito, a esfera metálica equilibra o lado esquerdo "
    "e a luz quente destaca a mesa e o piso. O MSAA suaviza as bordas sem alterar cores. A reflexão é perceptível "
    "na esfera e muda com o ângulo da câmera, pois depende da direção refletida. As sombras planares acompanham a luz "
    "quando a luminária se move e reforçam a sensação de contato dos objetos com o chão. "
    "As figuras 1 a 7 foram geradas com capture_frame.py a partir da aplicação real."
)

h("10. Análise de desempenho")
p(
    "Não foram coletadas métricas de quadros por segundo; a análise a seguir é qualitativa e baseada no custo das técnicas. "
    "O MSAA 4x multiplica por quatro as amostras de cobertura por pixel, sem aumentar o número de desenhos. "
    "A reflexão adiciona uma consulta ao cubemap por fragmento da esfera e usa o mesmo cubemap do fundo. "
    "As sombras adicionam um desenho da silhueta por objeto oclusor e um quad final; a passagem de stencil é barata "
    "em comparação com shadow mapping, pois não cria texturas de profundidade. "
    "O uso de uma única luz evitou a refatoração do módulo Light e manteve o código simples."
)

h("11. Conclusão")
p(
    "A cena base, a técnica de fidelidade (MSAA), a animação da luminária, a reflexão de ambiente e as sombras planares "
    "com stencil buffer foram implementadas e testadas na aplicação. Os testes confirmaram 4 amostras MSAA, "
    "nenhum erro OpenGL durante a captura (0x0), movimento contínuo da luminária, reflexão perceptível e sombras "
    "projetadas no chão. Como limitações conscientes, há apenas uma fonte pontual e a sombra planar é uma aproximação "
    "para o plano do chão, sem oclusão entre objetos. Para a entrega, basta anexar este PDF, o código e os screenshots; "
    "o vídeo deve mostrar a câmera sendo orbitada e a animação da luminária, conforme o README."
)

doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    leftMargin=2 * cm,
    rightMargin=2 * cm,
    topMargin=2 * cm,
    bottomMargin=2 * cm,
    title="Relatorio Projeto 3 — Computacao Grafica",
)
doc.build(story)
print("PDF gerado:", OUT)
