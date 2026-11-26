#version 410 core

in vec3 skyDirection;

uniform samplerCube skybox;

out vec4 FragColor;

void main()
{
    FragColor = vec4(texture(skybox, skyDirection).rgb, 1.0);
}
