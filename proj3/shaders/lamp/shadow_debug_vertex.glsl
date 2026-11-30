#version 410 core

layout (location = 0) in vec3 vertexPosition;

out vec2 surfaceUV;

void main()
{
    surfaceUV = vertexPosition.xz + 0.5;
    gl_Position = vec4(vertexPosition.x * 2.0, vertexPosition.z * 2.0, 0.0, 1.0);
}
