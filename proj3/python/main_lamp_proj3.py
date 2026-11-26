import os
import sys

# No Linux, o GLFW cria contexto GLX; o PyOpenGL deve usar o mesmo plugin.
if sys.platform.startswith("linux"):
    os.environ.setdefault("PYOPENGL_PLATFORM", "glx")

import glfw
import glm
from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT,
    GL_CULL_FACE,
    GL_DEPTH_BUFFER_BIT,
    GL_DEPTH_TEST,
    GL_MULTISAMPLE,
    GL_SAMPLES,
    GL_STENCIL_BITS,
    GL_STENCIL_BUFFER_BIT,
    GL_STENCIL_TEST,
    GL_TRUE,
    glClear,
    glClearColor,
    glDisable,
    glEnable,
    glGetIntegerv,
    glStencilMask,
)
from pathlib import Path

from environment_reflection import EnvironmentReflection
from geometry import Box, Cylinder, Plane
from lamp_animation import LampAnimation
from light import Light
from material import Material
from node import Node
from orbit_camera import OrbitCamera
from scene import Scene
from shader import Shader
from shadow_planar import PlanarShadows
from skybox import SkyBox
from sphere import Sphere
from texcube import TexCube
from transform import Transform


camera = None
world_scene = None
basic_shader = None
lamp_light = None
lamp_animation = None
reflection_shader = None
sky_shader = None
reflection_app = None
shadows = None
msaa_enabled = True


def make_material(ambient, diffuse, specular=(0.25, 0.25, 0.25), shininess=32.0):
    material = Material()
    material.SetAmbient(*ambient)
    material.SetDiffuse(*diffuse)
    material.SetSpecular(*specular)
    material.SetShininess(shininess)
    return material


def scaled(shape, position, scale, rotation=None):
    """Cria um nó com transformação absoluta: translação, rotação e escala."""
    trf = Transform()
    trf.Translate(*position)
    if rotation:
        trf.Rotate(*rotation)
    trf.Scale(*scale)
    return Node(trf=trf, shps=[shape])


def collect_occluders(node, result):
    for shape in node.shps:
        result.append((node.trf, shape))
    for child in node.nodes:
        collect_occluders(child, result)


def build_table(meshes, materials):
    top = scaled(meshes["box"], (0.0, 0.94, 0.0), (3.2, 0.12, 1.8))
    top.AddAppearance(materials["wood"])
    table = Node(nodes=[top])

    for x in (-1.45, 1.45):
        for z in (-0.75, 0.75):
            leg = scaled(meshes["box"], (x, 0.47, z), (0.12, 0.94, 0.12))
            leg.AddAppearance(materials["wood_dark"])
            table.AddNode(leg)
    return table


def build_lamp(meshes, materials):
    """Hierarquia de articulações: base -> braço inferior -> cotovelo -> cabeça."""
    lamp = Node(trf=Transform())

    base = scaled(meshes["cylinder"], (0.8, 1.04, -0.25), (0.55, 0.08, 0.55))
    base.AddAppearance(materials["lamp_metal"])
    lamp.AddNode(base)

    lower_pivot = Transform()
    lower_pivot.Translate(0.8, 1.08, -0.25)
    lower_pivot.Rotate(16.0, 0.0, 0.0, 1.0)
    elbow = Node(trf=lower_pivot)

    lower_arm = scaled(meshes["cylinder"], (0.0, 0.5, 0.0), (0.07, 1.0, 0.07))
    lower_arm.AddAppearance(materials["lamp_metal"])
    elbow.AddNode(lower_arm)

    elbow_pivot = Transform()
    elbow_pivot.Translate(0.0, 1.0, 0.0)
    elbow_pivot.Rotate(-38.0, 0.0, 0.0, 1.0)
    head = Node(trf=elbow_pivot)
    elbow.AddNode(head)

    upper_arm = scaled(meshes["cylinder"], (0.0, 0.4, 0.0), (0.06, 0.8, 0.06))
    upper_arm.AddAppearance(materials["lamp_metal"])
    head.AddNode(upper_arm)

    head_pivot = Transform()
    head_pivot.Translate(0.0, 0.8, 0.0)
    head_pivot.Rotate(-25.0, 0.0, 0.0, 1.0)
    shade_node = Node(trf=head_pivot)
    head.AddNode(shade_node)

    shade = scaled(meshes["cylinder"], (0.0, 0.12, 0.0), (0.5, 0.28, 0.5))
    shade.AddAppearance(materials["lamp_shade"])
    shade_node.AddNode(shade)

    bulb = scaled(meshes["sphere"], (0.0, 0.0, 0.0), (0.12, 0.12, 0.12))
    bulb.AddAppearance(materials["bulb"])
    shade_node.AddNode(bulb)

    joints = {
        "root": lamp.trf,
        "lower": lower_pivot,
        "elbow": elbow_pivot,
        "head": head_pivot,
    }
    return lamp, shade_node, joints


def build_scene():
    global camera, world_scene, basic_shader, lamp_light, lamp_animation
    global reflection_shader, sky_shader, reflection_app, shadows

    project_root = Path(__file__).resolve().parent.parent

    basic_shader = Shader(space="world")
    basic_shader.AttachVertexShader(project_root / "shaders/lamp/basic_vertex.glsl")
    basic_shader.AttachFragmentShader(project_root / "shaders/lamp/basic_fragment.glsl")
    basic_shader.Link()

    sky_shader = Shader(space="world")
    sky_shader.AttachVertexShader(project_root / "shaders/lamp/sky_vertex.glsl")
    sky_shader.AttachFragmentShader(project_root / "shaders/lamp/sky_fragment.glsl")
    sky_shader.Link()

    reflection_shader = Shader(space="world")
    reflection_shader.AttachVertexShader(project_root / "shaders/lamp/basic_vertex.glsl")
    reflection_shader.AttachFragmentShader(project_root / "shaders/lamp/reflection_fragment.glsl")
    reflection_shader.Link()

    shadow_shader = Shader(space="world")
    shadow_shader.AttachVertexShader(project_root / "shaders/lamp/shadow_vertex.glsl")
    shadow_shader.AttachFragmentShader(project_root / "shaders/lamp/shadow_fragment.glsl")
    shadow_shader.Link()

    shadow_quad_shader = Shader(space="world")
    shadow_quad_shader.AttachVertexShader(project_root / "shaders/lamp/shadow_quad_vertex.glsl")
    shadow_quad_shader.AttachFragmentShader(project_root / "shaders/lamp/shadow_quad_fragment.glsl")
    shadow_quad_shader.Link()

    camera = OrbitCamera()
    camera.SetZPlanes(0.1, 100.0)

    lamp_light = Light(0.0, 0.0, 0.0, 1.0, "world")
    lamp_light.SetAmbient(0.20, 0.19, 0.17)
    lamp_light.SetDiffuse(1.0, 0.86, 0.58)
    lamp_light.SetSpecular(1.0, 0.94, 0.78)
    shadow_shader.light = lamp_light

    materials = {
        "floor": make_material((0.20, 0.19, 0.17), (0.46, 0.43, 0.38)),
        "wall": make_material((0.24, 0.25, 0.28), (0.62, 0.64, 0.70)),
        "wood": make_material((0.22, 0.13, 0.07), (0.55, 0.34, 0.18), shininess=48.0),
        "wood_dark": make_material((0.12, 0.07, 0.04), (0.32, 0.19, 0.10)),
        "lamp_metal": make_material((0.16, 0.18, 0.21), (0.52, 0.57, 0.64), (0.9, 0.9, 0.95), 96.0),
        "lamp_shade": make_material((0.30, 0.16, 0.08), (0.82, 0.45, 0.18), shininess=64.0),
        "bulb": make_material((1.0, 0.88, 0.65), (1.0, 0.93, 0.75), shininess=16.0),
        "sphere": make_material((0.18, 0.20, 0.24), (0.62, 0.68, 0.78), (1.0, 1.0, 1.0), 128.0),
    }

    meshes = {
        "box": Box(),
        "cylinder": Cylinder(40),
        "plane": Plane(),
        "sphere": Sphere(48, 48),
    }

    cubemap = TexCube("skybox", project_root / "images/a.jpg")
    sky_node = Node(shader=sky_shader, apps=[cubemap], shps=[SkyBox()])

    floor = scaled(meshes["plane"], (0.0, 0.0, 0.0), (14.0, 1.0, 14.0))
    floor.AddAppearance(materials["floor"])

    wall = scaled(meshes["plane"], (0.0, 2.5, -2.6), (9.0, 1.0, 5.0), (90.0, 1.0, 0.0, 0.0))
    wall.AddAppearance(materials["wall"])

    sphere = scaled(meshes["sphere"], (-0.85, 1.28, 0.18), (0.28, 0.28, 0.28))
    sphere.SetShader(reflection_shader)
    sphere.AddAppearance(materials["sphere"])
    reflection_app = EnvironmentReflection(cubemap)
    sphere.AddAppearance(reflection_app)

    lamp, lamp_head, joints = build_lamp(meshes, materials)
    lamp_light.SetReference(lamp_head)
    table = build_table(meshes, materials)

    root = Node(
        shader=basic_shader,
        nodes=[sky_node, floor, wall, table, sphere, lamp],
    )

    occluders = []
    collect_occluders(table, occluders)
    collect_occluders(sphere, occluders)
    collect_occluders(lamp, occluders)

    quad_transform = Transform()
    quad_transform.Translate(0.0, 0.003, 0.0)
    quad_transform.Scale(14.0, 1.0, 14.0)
    shadows = PlanarShadows(
        camera,
        lamp_light,
        occluders,
        shadow_shader,
        shadow_quad_shader,
        meshes["plane"],
        quad_transform,
    )

    lamp_animation = LampAnimation((0.8, 1.04, -0.25), joints)

    world_scene = Scene(root)
    world_scene.SetLight(lamp_light)
    world_scene.AddEngine(lamp_animation)


def handle_key(win, key, scancode, action, mods):
    global msaa_enabled

    if action != glfw.PRESS:
        return
    if key in (glfw.KEY_ESCAPE, glfw.KEY_Q):
        glfw.set_window_should_close(win, glfw.TRUE)
    elif key == glfw.KEY_M:
        msaa_enabled = not msaa_enabled
        if msaa_enabled:
            glEnable(GL_MULTISAMPLE)
        else:
            glDisable(GL_MULTISAMPLE)
        print("MSAA:", "ligado" if msaa_enabled else "desligado")
    elif key == glfw.KEY_SPACE:
        running = lamp_animation.Toggle()
        print("Animação:", "rodando" if running else "pausada")
    elif key == glfw.KEY_R:
        lamp_animation.Reset()
        print("Animação reiniciada")
    elif key == glfw.KEY_E:
        enabled = reflection_app.SetEnabled(not reflection_app.enabled)
        print("Reflexão:", "ligada" if enabled else "desligada")
    elif key == glfw.KEY_S:
        enabled = shadows.Toggle()
        print("Sombras:", "ligadas" if enabled else "desligadas")


def draw_frame():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT)
    world_scene.Render(camera)
    shadows.Render()


def run():
    global camera

    if not glfw.init():
        return

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL_TRUE)
    glfw.window_hint(glfw.SAMPLES, 4)

    win = glfw.create_window(1120, 800, "Projeto 3 - Mesa e luminaria", None, None)
    if not win:
        glfw.terminate()
        return

    glfw.make_context_current(win)
    build_scene()

    glfw.set_key_callback(win, handle_key)
    glfw.set_mouse_button_callback(win, camera.OnMouseButton)
    glfw.set_cursor_pos_callback(win, camera.OnCursorPos)
    glfw.set_scroll_callback(win, camera.OnScroll)

    glClearColor(0.07, 0.08, 0.10, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glEnable(GL_MULTISAMPLE)
    glEnable(GL_STENCIL_TEST)
    glStencilMask(0xFF)

    print("Amostras MSAA do framebuffer:", glGetIntegerv(GL_SAMPLES))
    print("Controles: arrastar = orbitar | roda = zoom | ESPAÇO = pausa | R = reset | E = reflexão | S = sombras | M = MSAA | ESC/Q = sair")

    previous = glfw.get_time()
    while not glfw.window_should_close(win):
        now = glfw.get_time()
        dt = min(now - previous, 0.05)
        previous = now
        world_scene.Update(dt)
        draw_frame()
        glfw.swap_buffers(win)
        glfw.poll_events()

    glfw.terminate()


if __name__ == "__main__":
    run()
