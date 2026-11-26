#version 410 core

in vec3 surfacePosition;
in vec3 surfaceNormal;
in vec2 surfaceUV;

uniform vec4 lpos;
uniform vec4 lamb;
uniform vec4 ldif;
uniform vec4 lspe;

uniform vec4 mamb;
uniform vec4 mdif;
uniform vec4 mspe;
uniform float mshi;
uniform float mopacity;

uniform vec4 cpos;

out vec4 FragColor;

void main()
{
    vec3 N = normalize(surfaceNormal);
    vec3 L = (lpos.w == 0.0)
        ? normalize(lpos.xyz)
        : normalize(lpos.xyz - surfacePosition);
    vec3 V = normalize(cpos.xyz - surfacePosition);
    vec3 H = normalize(L + V);

    vec4 ambient = lamb * mamb;
    vec4 diffuse = ldif * mdif * max(dot(N, L), 0.0);
    vec4 specular = lspe * mspe * pow(max(dot(N, H), 0.0), mshi);

    FragColor = ambient + diffuse + specular;
    FragColor.a = mopacity;
}
