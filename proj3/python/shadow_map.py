import glm
import numpy as np
from OpenGL.GL import *

SHADOW_TEXTURE_UNIT = 3
SHADOW_SIZES = (1024, 2048, 4096)


class ShadowMap:
    """Shadow mapping de luz pontual com uma projeção em perspectiva ampla."""

    def __init__(
        self,
        depth_shader,
        size=2048,
        fov=140.0,
        near=1.0,
        far=20.0,
        target=(0.0, 0.8, -0.3),
    ):
        self.depth_shader = depth_shader
        self.size = int(size)
        self._size_index = SHADOW_SIZES.index(self.size) if self.size in SHADOW_SIZES else 1
        self.fov = float(fov)
        self.near = float(near)
        self.far = float(far)
        self.target = glm.vec3(*target)
        self.enabled = True
        self.bias = 0.0005
        self.normal_offset = 0.03
        self.spread = 2.0
        self.light_space_matrix = glm.mat4(1.0)
        self.texture = None
        self.framebuffer = None

        self._CreateTarget()
        self.mvp_location = glGetUniformLocation(self.depth_shader.pid, "Mvp")

    def _CreateTarget(self):
        if self.texture:
            glDeleteTextures(1, [self.texture])
            glDeleteFramebuffers(1, [self.framebuffer])

        self.texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glTexImage2D(
            GL_TEXTURE_2D,
            0,
            GL_DEPTH_COMPONENT24,
            self.size,
            self.size,
            0,
            GL_DEPTH_COMPONENT,
            GL_UNSIGNED_INT,
            None,
        )
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_BORDER)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_BORDER)
        glTexParameterfv(
            GL_TEXTURE_2D,
            GL_TEXTURE_BORDER_COLOR,
            np.array([1.0, 1.0, 1.0, 1.0], dtype=np.float32),
        )
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL)
        self._VerifyParameters()

        self.framebuffer = glGenFramebuffers(1)
        glBindFramebuffer(GL_FRAMEBUFFER, self.framebuffer)
        glFramebufferTexture2D(
            GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, self.texture, 0
        )
        glDrawBuffer(GL_NONE)
        glReadBuffer(GL_NONE)
        status = glCheckFramebufferStatus(GL_FRAMEBUFFER)
        if status != GL_FRAMEBUFFER_COMPLETE:
            raise RuntimeError(f"Shadow framebuffer incompleto: 0x{status:x}")
        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        glBindTexture(GL_TEXTURE_2D, 0)

    def _VerifyParameters(self):
        expected = (
            (GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE),
            (GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL),
            (GL_TEXTURE_MIN_FILTER, GL_LINEAR),
            (GL_TEXTURE_MAG_FILTER, GL_LINEAR),
            (GL_TEXTURE_WRAP_S, GL_CLAMP_TO_BORDER),
            (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_BORDER),
        )
        for parameter, value in expected:
            actual = glGetTexParameteriv(GL_TEXTURE_2D, parameter)
            actual = int(actual[0] if hasattr(actual, "__len__") else actual)
            if actual != value:
                raise RuntimeError(f"Parâmetro de textura inválido: 0x{parameter:x}")
        border = np.atleast_1d(
            glGetTexParameterfv(GL_TEXTURE_2D, GL_TEXTURE_BORDER_COLOR)
        )
        if any(float(v) != 1.0 for v in border[:4]):
            raise RuntimeError("Borda do shadow map deve ter profundidade 1.0")

    def Toggle(self):
        self.enabled = not self.enabled
        return self.enabled

    def AdjustBias(self, delta):
        self.bias = max(0.0, min(0.01, self.bias + delta))
        return self.bias

    def AdjustNormalOffset(self, delta):
        self.normal_offset = max(0.0, min(0.2, self.normal_offset + delta))
        return self.normal_offset

    def AdjustSpread(self, delta):
        self.spread = max(1.0, min(4.0, self.spread + delta))
        return self.spread

    def CycleSize(self):
        self._size_index = (self._size_index + 1) % len(SHADOW_SIZES)
        self.size = SHADOW_SIZES[self._size_index]
        self._CreateTarget()
        return self.size

    def Update(self, light_position):
        eye = glm.vec3(light_position.x, light_position.y, light_position.z)
        view = glm.lookAt(eye, self.target, glm.vec3(0.0, 1.0, 0.0))
        projection = glm.perspective(glm.radians(self.fov), 1.0, self.near, self.far)
        self.light_space_matrix = projection * view

    def _DrawNode(self, node, parent_matrix):
        model = parent_matrix * node.GetMatrix()
        if node.shps and getattr(node, "cast_shadow", True):
            mvp = self.light_space_matrix * model
            glUniformMatrix4fv(self.mvp_location, 1, GL_FALSE, glm.value_ptr(mvp))
            for shape in node.shps:
                shape.Draw(None)
        for child in node.nodes:
            self._DrawNode(child, model)

    def Render(self, root, light_position):
        if not self.enabled:
            return

        self.Update(light_position)
        viewport = tuple(int(v) for v in glGetIntegerv(GL_VIEWPORT))
        culling_enabled = glIsEnabled(GL_CULL_FACE)
        stencil_enabled = glIsEnabled(GL_STENCIL_TEST)
        polygon_offset_enabled = glIsEnabled(GL_POLYGON_OFFSET_FILL)

        glBindFramebuffer(GL_FRAMEBUFFER, self.framebuffer)
        glDrawBuffer(GL_NONE)
        glReadBuffer(GL_NONE)
        glViewport(0, 0, self.size, self.size)
        glDepthMask(GL_TRUE)
        glClear(GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        glDisable(GL_CULL_FACE)
        glDisable(GL_STENCIL_TEST)
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(2.0, 4.0)

        self.depth_shader.UseProgram()
        self._DrawNode(root, glm.mat4(1.0))

        glBindVertexArray(0)
        glDisable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(0.0, 0.0)
        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        glViewport(*viewport)
        if culling_enabled:
            glEnable(GL_CULL_FACE)
        if stencil_enabled:
            glEnable(GL_STENCIL_TEST)
        if polygon_offset_enabled:
            glEnable(GL_POLYGON_OFFSET_FILL)

    def Bind(self, shaders):
        glActiveTexture(GL_TEXTURE0 + SHADOW_TEXTURE_UNIT)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        for shader in shaders:
            shader.UseProgram()
            shader.SetUniform("uLightSpaceMatrix", self.light_space_matrix)
            shader.SetUniform("shadowEnabled", 1.0 if self.enabled else 0.0)
            shader.SetUniform("shadowMap", SHADOW_TEXTURE_UNIT)
            shader.SetUniform("shadowBias", self.bias)
            shader.SetUniform("shadowNormalOffset", self.normal_offset)
            shader.SetUniform("shadowSpread", self.spread)

    def DebugRender(self, shape, shader):
        glActiveTexture(GL_TEXTURE0 + SHADOW_TEXTURE_UNIT)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        compare_mode = glGetTexParameteriv(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE)
        compare_mode = int(
            compare_mode[0] if hasattr(compare_mode, "__len__") else compare_mode
        )
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_NONE)

        culling_enabled = glIsEnabled(GL_CULL_FACE)
        depth_enabled = glIsEnabled(GL_DEPTH_TEST)
        stencil_enabled = glIsEnabled(GL_STENCIL_TEST)
        glDisable(GL_CULL_FACE)
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_STENCIL_TEST)

        shader.UseProgram()
        shader.SetUniform("depthMap", SHADOW_TEXTURE_UNIT)
        shape.Draw(None)

        glBindVertexArray(0)
        if culling_enabled:
            glEnable(GL_CULL_FACE)
        if depth_enabled:
            glEnable(GL_DEPTH_TEST)
        if stencil_enabled:
            glEnable(GL_STENCIL_TEST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, compare_mode)
