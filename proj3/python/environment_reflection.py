from appearance import Appearance


class EnvironmentReflection(Appearance):
    """Anexa o cubemap e controla a intensidade da reflexão no shader."""

    def __init__(self, cubemap, strength=1.0):
        self.cubemap = cubemap
        self.strength = strength
        self.enabled = True

    def SetEnabled(self, enabled):
        self.enabled = enabled
        return self.enabled

    def Load(self, st):
        shd = st.GetShader()
        shd.SetUniform("reflectionStrength", self.strength if self.enabled else 0.0)
        self.cubemap.Load(st)

    def Unload(self, st):
        self.cubemap.Unload(st)
