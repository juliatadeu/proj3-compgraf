import os
import sys

if sys.platform.startswith("linux"):
    os.environ.setdefault("PYOPENGL_PLATFORM", "glx")

import glfw
import numpy as np
from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT,
    GL_CULL_FACE,
    GL_DEPTH_BUFFER_BIT,
    GL_DEPTH_TEST,
    GL_FRAMEBUFFER,
    GL_FRAMEBUFFER_ATTACHMENT_STENCIL_SIZE,
    GL_MULTISAMPLE,
    GL_RGB,
    GL_SAMPLES,
    GL_STENCIL,
    GL_STENCIL_BUFFER_BIT,
    GL_STENCIL_TEST,
    GL_TRUE,
    GL_UNSIGNED_BYTE,
    glClear,
    glClearColor,
    glDisable,
    glEnable,
    glGetError,
    glGetFramebufferAttachmentParameteriv,
    glGetIntegerv,
    glReadPixels,
    glStencilMask,
)
from PIL import Image
from pathlib import Path

import main_lamp_proj3 as app

ROOT = Path(__file__).resolve().parent.parent


def capture(path, frames=3, msaa=True, reflection=True, shadows=True, time=0.0, debug=False):
    glfw.init()
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL_TRUE)
    glfw.window_hint(glfw.SAMPLES, 4)
    glfw.window_hint(glfw.STENCIL_BITS, 8)
    win = glfw.create_window(1120, 800, "Captura", None, None)
    if not win:
        glfw.terminate()
        raise RuntimeError("Falha ao criar janela")

    glfw.make_context_current(win)
    app.build_scene()

    # Congela a animação para que as comparações usem sempre o mesmo instante.
    app.lamp_animation.paused = True
    app.lamp_animation.elapsed = time
    app.lamp_animation.Apply()

    glClearColor(0.07, 0.08, 0.10, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glEnable(GL_STENCIL_TEST)
    glStencilMask(0xFF)
    print("Amostras MSAA:", glGetIntegerv(GL_SAMPLES))
    print("Bits de stencil:", glGetFramebufferAttachmentParameteriv(
        GL_FRAMEBUFFER, GL_STENCIL, GL_FRAMEBUFFER_ATTACHMENT_STENCIL_SIZE
    ))

    if msaa:
        glEnable(GL_MULTISAMPLE)
    else:
        glDisable(GL_MULTISAMPLE)
    app.reflection_app.SetEnabled(reflection)
    app.shadows.enabled = shadows
    app.shadow_debug_enabled = debug

    for _ in range(frames):
        app.draw_frame()
        glfw.swap_buffers(win)
        glfw.poll_events()

    print("Erro OpenGL após captura:", hex(glGetError()))

    width, height = glfw.get_framebuffer_size(win)
    pixels = glReadPixels(0, 0, width, height, GL_RGB, GL_UNSIGNED_BYTE)
    image = Image.fromarray(np.frombuffer(pixels, dtype=np.uint8).reshape(height, width, 3)[::-1])

    target = Path(path)
    if not target.is_absolute():
        target = ROOT / target
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)
    print("Imagem salva:", target)
    glfw.terminate()


if __name__ == "__main__":
    args = sys.argv[1:]
    output = args[0] if args else "screenshots/cena_com_msaa.png"
    flags = args[1:]
    capture(
        output,
        msaa="sem-msaa" not in flags,
        reflection="sem-reflexao" not in flags,
        shadows="sem-sombras" not in flags,
        time=float(next((a.split("=", 1)[1] for a in flags if a.startswith("t=")), 0.0)),
        debug="depth" in flags,
    )
