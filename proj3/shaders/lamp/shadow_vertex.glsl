#version 410 core

layout (location = 0) in vec3 vertexPosition;

uniform mat4 Mv;
uniform mat4 VP;
uniform vec4 lpos;

void main()
{
    // Projeta cada vértice do objeto no plano y = 0 a partir da luz.
    vec3 p = (Mv * vec4(vertexPosition, 1.0)).xyz;
    vec3 light = lpos.xyz;
    float d = light.y - p.y;

    vec3 shadow = vec3(
        (light.y * p.x - light.x * p.y) / d,
        0.0,
        (light.y * p.z - light.z * p.y) / d
    );

    gl_Position = VP * vec4(shadow, 1.0);
}
