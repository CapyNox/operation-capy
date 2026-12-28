// Storm clouds blended over the sky dome, with lightning glow.
// Unreal "Custom" material node, output: Emissive Color (float3).
//
// Inputs
//   C         original sky colour
//   P, K      pixel and camera world position
//   T         time, s
//   Cloud     0..1 cloud cover
//   Flash     lightning intensity

float3 dir = normalize(P - K);
if (dir.z < -0.05 || Cloud <= 0.001)
    return C;

// Five octaves of value noise on a plane above the camera.
float2 x   = dir.xy / (max(dir.z, 0) + 0.18) * 1.1 + T * float2(0.018, 0.008);
float  f   = 0;
float  amp = 0.5;
const float2 k1 = float2(127.1, 311.7);
const float  k2 = 43758.5453;

for (int i = 0; i < 5; i++)
{
    float2 g = floor(x);
    float2 h = frac(x);
    h = h * h * (3 - 2 * h);

    float n00 = frac(sin(dot(g,                k1)) * k2);
    float n10 = frac(sin(dot(g + float2(1, 0), k1)) * k2);
    float n01 = frac(sin(dot(g + float2(0, 1), k1)) * k2);
    float n11 = frac(sin(dot(g + float2(1, 1), k1)) * k2);

    f   += amp * lerp(lerp(n00, n10, h.x), lerp(n01, n11, h.x), h.y);
    amp *= 0.5;
    x    = x * 2.03 + float2(3.7, 1.9);
}

float  k     = smoothstep(0.18, 0.85, f);
float3 cloud = lerp(float3(0.17, 0.19, 0.22), float3(0.50, 0.54, 0.58), k)
             * lerp(1, 0.55, saturate(Cloud * Cloud));
cloud  = lerp(cloud, float3(0.36, 0.39, 0.42), exp(-max(dir.z, 0) * 9) * 0.7);   // horizon haze
cloud += Flash * float3(0.75, 0.85, 1.1) * (0.25 + 1.6 * k * k);                 // lightning

float mask = saturate(Cloud * 1.6 - (1 - Cloud) * k * 0.6);
return lerp(C, cloud, mask);
