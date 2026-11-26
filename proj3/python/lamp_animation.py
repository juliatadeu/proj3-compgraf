import math

from engine import Engine


class LampAnimation(Engine):
    """Animação matemática: inclinação das juntas e salto curto da luminária."""

    def __init__(self, base_position, joints, jump_height=0.38, period=4.0):
        self.base_x, self.base_y, self.base_z = base_position
        self.root = joints["root"]
        self.lower = joints["lower"]
        self.elbow = joints["elbow"]
        self.head = joints["head"]
        self.jump_height = jump_height
        self.period = period
        self.elapsed = 0.0
        self.paused = False
        self.Apply()

    def Toggle(self):
        self.paused = not self.paused
        return not self.paused

    def Reset(self):
        self.elapsed = 0.0
        self.paused = False
        self.Apply()

    def Update(self, dt):
        if not self.paused:
            self.elapsed += dt
        self.Apply()

    def Apply(self):
        t = self.elapsed

        # Salto: sobe e volta ao chão no início de cada ciclo de 4 segundos.
        phase = (t % self.period) / self.period
        jump = 0.0
        if phase < 0.4:
            jump = self.jump_height * math.sin(math.pi * phase / 0.4)

        # Inclinações oscilam em torno das posições de repouso.
        lower_angle = 16.0 + 11.0 * math.sin(t * 1.7)
        elbow_angle = -38.0 + 20.0 * math.sin(t * 1.7 + 0.9)
        head_angle = -25.0 + 24.0 * math.sin(t * 1.7 + 1.8)

        self.root.LoadIdentity()
        self.root.Translate(0.0, jump, 0.0)

        self.lower.LoadIdentity()
        self.lower.Translate(self.base_x, self.base_y + 0.04, self.base_z)
        self.lower.Rotate(lower_angle, 0.0, 0.0, 1.0)

        self.elbow.LoadIdentity()
        self.elbow.Translate(0.0, 1.0, 0.0)
        self.elbow.Rotate(elbow_angle, 0.0, 0.0, 1.0)

        self.head.LoadIdentity()
        self.head.Translate(0.0, 0.8, 0.0)
        self.head.Rotate(head_angle, 0.0, 0.0, 1.0)
