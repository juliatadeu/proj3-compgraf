from OpenGL.GL import (
    GL_ALWAYS,
    GL_BLEND,
    GL_CULL_FACE,
    GL_DEPTH_TEST,
    GL_EQUAL,
    GL_FALSE,
    GL_KEEP,
    GL_REPLACE,
    GL_SRC_ALPHA,
    GL_STENCIL_TEST,
    GL_TRUE,
    GL_ONE_MINUS_SRC_ALPHA,
    glBlendFunc,
    glColorMask,
    glDepthMask,
    glDisable,
    glEnable,
    glIsEnabled,
    glStencilFunc,
    glStencilMask,
    glStencilOp,
)

from state import State


class PlanarShadows:
    """Sombras planares: stencil marca a silhueta projetada e só essa região é escurecida."""

    def __init__(self, camera, light, occluders, shadow_shader, quad_shader, quad_shape, quad_transform):
        self.camera = camera
        self.light = light
        self.occluders = occluders
        self.shadow_shader = shadow_shader
        self.quad_shader = quad_shader
        self.quad_shape = quad_shape
        self.quad_transform = quad_transform
        self.enabled = True

    def Toggle(self):
        self.enabled = not self.enabled
        return self.enabled

    def Render(self):
        if not self.enabled:
            return

        st = State(self.camera)
        st.SetLight(self.light)

        culling_enabled = glIsEnabled(GL_CULL_FACE)

        # 1) Marca no stencil a silhueta projetada, sem gravar cor nem profundidade.
        glEnable(GL_STENCIL_TEST)
        glDisable(GL_BLEND)
        glDisable(GL_CULL_FACE)
        glStencilMask(0xFF)
        glStencilFunc(GL_ALWAYS, 1, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE)
        glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE)
        glDepthMask(GL_FALSE)
        glDisable(GL_DEPTH_TEST)

        self.shadow_shader.Load(st)
        self.shadow_shader.SetUniform(
            "VP", self.camera.GetProjMatrix() * self.camera.GetViewMatrix()
        )
        for node, shape in self.occluders:
            st.PushMatrix()
            st.MultMatrix(node.GetModelMatrix())
            st.LoadMatrices()
            shape.Draw(st)
            st.PopMatrix()
        self.shadow_shader.Unload(st)

        # 2) Desenha um quad no chão apenas onde o stencil vale 1.
        glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE)
        glStencilFunc(GL_EQUAL, 1, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        self.quad_shader.Load(st)
        st.PushMatrix()
        st.MultMatrix(self.quad_transform.GetMatrix())
        st.LoadMatrices()
        self.quad_shape.Draw(st)
        st.PopMatrix()
        self.quad_shader.Unload(st)

        # Restaura o estado para o próximo quadro.
        glDisable(GL_BLEND)
        glDepthMask(GL_TRUE)
        glStencilFunc(GL_ALWAYS, 1, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP)
        glDisable(GL_STENCIL_TEST)
        if culling_enabled:
            glEnable(GL_CULL_FACE)
