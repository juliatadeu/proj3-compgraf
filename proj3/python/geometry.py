import math

import numpy as np
from OpenGL.GL import *

from shape import Shape


def _make_mesh(positions, normals, tangents, uvs, indices):
    """Cria um VAO com os atributos usados pelos shaders do Projeto 2."""
    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    buffers = glGenBuffers(5)
    arrays = (
        (np.asarray(positions, dtype="float32"), 3),
        (np.asarray(normals, dtype="float32"), 3),
        (np.asarray(tangents, dtype="float32"), 3),
        (np.asarray(uvs, dtype="float32"), 2),
    )
    for i, (data, size) in enumerate(arrays):
        glBindBuffer(GL_ARRAY_BUFFER, buffers[i])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
        glVertexAttribPointer(i, size, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(i)

    index_data = np.asarray(indices, dtype="uint32")
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[4])
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, index_data.nbytes, index_data, GL_STATIC_DRAW)

    glBindVertexArray(0)
    return vao, len(index_data)


class Box(Shape):
    """Cubo unitário centrado na origem; scalable em cada eixo."""

    def __init__(self):
        faces = [
            ((1, 0, 0), (0, 0, 1), [(0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (0.5, 0.5, 0.5), (0.5, -0.5, 0.5)]),
            ((-1, 0, 0), (0, 0, -1), [(-0.5, -0.5, 0.5), (-0.5, 0.5, 0.5), (-0.5, 0.5, -0.5), (-0.5, -0.5, -0.5)]),
            ((0, 1, 0), (1, 0, 0), [(-0.5, 0.5, 0.5), (0.5, 0.5, 0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5)]),
            ((0, -1, 0), (1, 0, 0), [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, -0.5, 0.5), (-0.5, -0.5, 0.5)]),
            ((0, 0, 1), (1, 0, 0), [(-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5)]),
            ((0, 0, -1), (-1, 0, 0), [(0.5, -0.5, -0.5), (-0.5, -0.5, -0.5), (-0.5, 0.5, -0.5), (0.5, 0.5, -0.5)]),
        ]
        positions, normals, tangents, uvs, indices = [], [], [], [], []
        for normal, tangent, corners in faces:
            base = len(positions)
            for corner in corners:
                positions.append(corner)
                normals.append(normal)
                tangents.append(tangent)
            uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
            indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
        self.vao, self.nind = _make_mesh(positions, normals, tangents, uvs, indices)

    def Draw(self, st):
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.nind, GL_UNSIGNED_INT, None)


class Cylinder(Shape):
    """Cilindro unitário: raio 0.5, altura 1, eixo alinhado com Y."""

    def __init__(self, segments=32):
        positions, normals, tangents, uvs, indices = [], [], [], [], []

        for i in range(segments + 1):
            u = i / segments
            angle = u * 2 * math.pi
            c, s = math.cos(angle), math.sin(angle)
            positions.extend([(0.5 * c, -0.5, 0.5 * s), (0.5 * c, 0.5, 0.5 * s)])
            normals.extend([(c, 0, s), (c, 0, s)])
            tangents.extend([(-s, 0, c), (-s, 0, c)])
            uvs.extend([(u, 0), (u, 1)])
        for i in range(segments):
            b0, t0, b1, t1 = 2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3
            indices.extend([b0, t0, b1, t0, t1, b1])

        for sign in (1, -1):
            center = len(positions)
            positions.append((0, 0.5 * sign, 0))
            normals.append((0, sign, 0))
            tangents.append((1, 0, 0))
            uvs.append((0.5, 0.5))
            for i in range(segments + 1):
                angle = (i / segments) * 2 * math.pi
                c, s = math.cos(angle), math.sin(angle)
                positions.append((0.5 * c, 0.5 * sign, 0.5 * s))
                normals.append((0, sign, 0))
                tangents.append((1, 0, 0))
                uvs.append((0.5 + 0.5 * c, 0.5 + 0.5 * s))
            for i in range(segments):
                p, q = center + 1 + i, center + 2 + i
                if sign > 0:
                    indices.extend([center, q, p])
                else:
                    indices.extend([center, p, q])

        self.vao, self.nind = _make_mesh(positions, normals, tangents, uvs, indices)

    def Draw(self, st):
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.nind, GL_UNSIGNED_INT, None)


class Plane(Shape):
    """Plano unitário no eixo XZ, voltado para +Y."""

    def __init__(self):
        positions = [(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)]
        self.vao, self.nind = _make_mesh(
            positions,
            [(0, 1, 0)] * 4,
            [(1, 0, 0)] * 4,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
            [0, 2, 1, 0, 3, 2],
        )

    def Draw(self, st):
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.nind, GL_UNSIGNED_INT, None)
