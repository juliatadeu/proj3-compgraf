#version 410 core

in vec2 surfaceUV;

uniform sampler2D depthMap;

out vec4 FragColor;

void main()
{
    float depth = texture(depthMap, surfaceUV).r;
    FragColor = vec4(vec3(depth), 1.0);
}
