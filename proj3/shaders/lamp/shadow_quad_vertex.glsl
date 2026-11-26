#version 410 core

layout (location = 0) in vec3 vertexPosition;

uniform mat4 Mvp;

void main()
{
    gl_Position = Mvp * vec4(vertexPosition, 1.0);
}
