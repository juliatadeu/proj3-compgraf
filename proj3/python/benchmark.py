"""Mede o custo de renderização das técnicas implementadas.

O resultado é o tempo médio por quadro em uma janela de 1120x800 com vsync
desativado. Execute na mesma máquina para comparar MSAA, sombras e reflexão.
"""

import os
import sys
import time

if sys.platform.startswith("linux"):
    os.environ.setdefault("PYOPENGL_PLATFORM", "glx")

import glfw
from OpenGL.GL import (
    GL_CULL_FACE,
    GL_DEPTH_TEST,
    GL_MULTISAMPLE,
    GL_STENCIL_BUFFER_BIT,
    GL_STENCIL_TEST,
    GL_TRUE,
    glClearColor,
    glDisable,
    glEnable,
    glFinish,
    glStencilMask,
)

import main_lamp_proj3 as app

WIDTH = 1120
HEIGHT = 800
WARMUP_FRAMES = 5
MEASURED_FRAMES = 60
ANIMATION_TIME = 0.8


def create_window():
    if not glfw.init():
        raise RuntimeError("Falha ao inicializar o GLFW")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL_TRUE)
    glfw.window_hint(glfw.SAMPLES, 4)
    glfw.window_hint(glfw.STENCIL_BITS, 8)

    win = glfw.create_window(WIDTH, HEIGHT, "Benchmark - Projeto 3", None, None)
    if not win:
        glfw.terminate()
        raise RuntimeError("Falha ao criar a janela OpenGL")

    glfw.make_context_current(win)
    glfw.swap_interval(0)  # desativa vsync para medir o custo real de renderização

    app.build_scene()
    app.lamp_animation.paused = True
    app.lamp_animation.elapsed = ANIMATION_TIME
    app.lamp_animation.Apply()

    glClearColor(0.07, 0.08, 0.10, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glEnable(GL_STENCIL_TEST)
    glStencilMask(0xFF)
    return win


def measure(win, label, msaa, shadows, reflection):
    if msaa:
        glEnable(GL_MULTISAMPLE)
    else:
        glDisable(GL_MULTISAMPLE)
    app.shadows.enabled = shadows
    app.reflection_app.SetEnabled(reflection)
    app.shadow_debug_enabled = False

    for _ in range(WARMUP_FRAMES):
        app.draw_frame()
        glfw.swap_buffers(win)
        glfw.poll_events()

    glFinish()
    start = time.perf_counter()
    for _ in range(MEASURED_FRAMES):
        app.draw_frame()
        glfw.swap_buffers(win)
        glfw.poll_events()
    glFinish()
    elapsed = time.perf_counter() - start

    milliseconds = elapsed / MEASURED_FRAMES * 1000.0
    fps = MEASURED_FRAMES / elapsed
    print(f"{label:38s} {milliseconds:8.2f} ms/quadro {fps:8.1f} FPS")
    return milliseconds, fps


def main():
    win = create_window()
    print(f"Benchmark: {WIDTH}x{HEIGHT}, {MEASURED_FRAMES} quadros medidos, vsync desativado")
    print(f"OpenGL: {glfw.get_glfw_version() if hasattr(glfw, 'get_glfw_version') else 'GLFW'}")
    measure(win, "Completo (MSAA + sombras + reflexao)", True, True, True)
    measure(win, "Sem MSAA", False, True, True)
    measure(win, "Sem sombras", True, False, True)
    measure(win, "Sem reflexao", True, True, False)
    measure(win, "Somente cena base", False, False, False)
    glfw.destroy_window(win)
    glfw.terminate()


if __name__ == "__main__":
    main()
