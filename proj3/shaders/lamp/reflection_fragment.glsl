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

uniform samplerCube skybox;
uniform float reflectionStrength;

out vec4 FragColor;

void main()
{
    vec3 N = normalize(surfaceNormal);
    vec3 V = normalize(cpos.xyz - surfacePosition);
    vec3 L = (lpos.w == 0.0)
        ? normalize(lpos.xyz)
        : normalize(lpos.xyz - surfacePosition);
    vec3 H = normalize(L + V);

    vec3 ambient = (lamb * mamb).rgb;
    vec3 diffuse = (ldif * mdif).rgb * max(dot(N, L), 0.0);
    vec3 specular = (lspe * mspe).rgb * pow(max(dot(N, H), 0.0), mshi);
    vec3 baseColor = ambient + diffuse + specular;

    // Reflexão de ambiente: direção refletida consulta o cubemap.
    vec3 R = reflect(-V, N);
    vec3 environment = texture(skybox, R).rgb;

    // Fresnel simples: bordas refletem mais que o centro da esfera.
    float fresnel = pow(1.0 - max(dot(N, V), 0.0), 5.0);
    float blend = reflectionStrength * (0.30 + 0.70 * fresnel);

    FragColor = vec4(mix(baseColor, environment, blend), mopacity);
}
