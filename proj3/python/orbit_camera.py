import glfw
import glm

from camera3d import Camera3D


class OrbitCamera(Camera3D):
    """Câmera orbital simples: arrastar com o botão esquerdo e zoom com a roda."""

    def __init__(self, target=(0.0, 1.0, 0.0), radius=6.5, yaw=0.55, pitch=0.42):
        super().__init__(0.0, 0.0, 0.0)
        self.target = glm.vec3(*target)
        self.radius = radius
        self.yaw = yaw
        self.pitch = pitch
        self.dragging = False
        self.last_x = 0.0
        self.last_y = 0.0
        self.SetAngle(48.0)
        self.SetUpDir(0.0, 1.0, 0.0)
        self.SetCenter(self.target.x, self.target.y, self.target.z)
        self._update_eye()

    def _update_eye(self):
        horizontal = self.radius * glm.cos(self.pitch)
        eye = self.target + glm.vec3(
            horizontal * glm.sin(self.yaw),
            self.radius * glm.sin(self.pitch),
            horizontal * glm.cos(self.yaw),
        )
        self.SetEye(eye.x, eye.y, eye.z)
        self.SetCenter(self.target.x, self.target.y, self.target.z)

    def OnMouseButton(self, win, button, action, mods):
        if button == glfw.MOUSE_BUTTON_LEFT:
            self.dragging = action == glfw.PRESS
            self.last_x, self.last_y = glfw.get_cursor_pos(win)

    def OnCursorPos(self, win, x, y):
        if not self.dragging:
            return
        dx = x - self.last_x
        dy = y - self.last_y
        self.last_x, self.last_y = x, y
        self.yaw -= dx * 0.005
        self.pitch -= dy * 0.005
        self.pitch = max(-0.1, min(1.25, self.pitch))
        self._update_eye()

    def OnScroll(self, win, xoffset, yoffset):
        self.radius = max(3.0, min(14.0, self.radius * (0.9 ** yoffset)))
        self._update_eye()
