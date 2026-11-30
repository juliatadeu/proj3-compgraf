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

uniform mat4 uLightSpaceMatrix;
uniform sampler2DShadow shadowMap;
uniform float shadowEnabled;
uniform float shadowBias;
uniform float shadowNormalOffset;
uniform float shadowSpread;

out vec4 FragColor;

float ComputeShadow(vec3 N, vec3 L)
{
    if (shadowEnabled < 0.5)
        return 1.0;

    float ndl = max(dot(N, L), 0.0);
    vec3 offsetPosition = surfacePosition + N * shadowNormalOffset * (1.0 - ndl);
    vec4 lightClip = uLightSpaceMatrix * vec4(offsetPosition, 1.0);
    if (lightClip.w <= 0.0)
        return 1.0;

    vec3 proj = lightClip.xyz / lightClip.w * 0.5 + 0.5;
    if (proj.z < 0.0 || proj.z > 1.0 ||
        proj.x < 0.0 || proj.x > 1.0 ||
        proj.y < 0.0 || proj.y > 1.0)
        return 1.0;

    vec2 texelSize = (1.0 / vec2(textureSize(shadowMap, 0))) * shadowSpread;
    float shadow = 0.0;
    for (int x = -2; x <= 2; ++x)
        for (int y = -2; y <= 2; ++y)
            shadow += texture(
                shadowMap,
                vec3(proj.xy + vec2(x, y) * texelSize, proj.z - shadowBias)
            );
    return shadow / 25.0;
}

void main()
{
    vec3 N = normalize(surfaceNormal);
    vec3 V = normalize(cpos.xyz - surfacePosition);
    vec3 L = (lpos.w == 0.0)
        ? normalize(lpos.xyz)
        : normalize(lpos.xyz - surfacePosition);
    vec3 H = normalize(L + V);

    float shadow = ComputeShadow(N, L);

    vec3 ambient = (lamb * mamb).rgb;
    vec3 diffuse = (ldif * mdif).rgb * max(dot(N, L), 0.0);
    vec3 specular = (lspe * mspe).rgb * pow(max(dot(N, H), 0.0), mshi);
    vec3 baseColor = ambient + shadow * (diffuse + specular);

    vec3 R = reflect(-V, N);
    vec3 environment = texture(skybox, R).rgb;

    float fresnel = pow(1.0 - max(dot(N, V), 0.0), 5.0);
    float blend = reflectionStrength * (0.30 + 0.70 * fresnel);

    FragColor = vec4(mix(baseColor, environment, blend), mopacity);
}
