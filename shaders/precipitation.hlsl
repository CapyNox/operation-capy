// Snow, blizzard and rain from a single static mesh.
// Unreal "Custom" material node, output: World Position Offset (float3).
//
// The mesh is a cloud of quads. Each quad stores a random position and seed in
// its UV channels. The shader wraps every quad into a box around the camera, so
// a fixed number of triangles covers the whole map.
//
// Inputs
//   UV        quad corner, 0..1
//   A, B      per-quad random data (A.xy, B.x = position, B.y = seed)
//   Amount    0..1, share of quads that are visible
//   Box       size of the wrapped volume, cm
//   Sway      sideways drift, cm
//   Roof      1 when the player is under a roof: pushes drops away from the camera
//   Width, Length, FarScale, Streak   quad shape (Streak = 1 for rain and blizzard)
//   T         game time, s
//   Cam, Off, Vel   camera position, accumulated wind offset, wind velocity

float3 P    = float3(A.x, A.y, B.x);
float  seed = B.y;

if (frac(seed * 7.31 + P.x * 3.7) >= Amount)
    return float3(0, 0, 0);

// Wrap the quad into a box centred on the camera.
float3 box    = float3(Box, Box, Box * 0.6);
float3 offset = Off.xyz * (0.75 + 0.5 * seed);
float3 r      = (frac((P * box + offset - Cam.xyz) / box) - 0.5) * box;
r.xy += Sway * float2(sin(T * (0.7 + seed) + P.x * 40),
                      cos(T * (0.9 + P.y) + P.y * 50));

// Fade out right in front of the camera and at the edge of the box.
float d        = length(r);
float nearDist = lerp(45, 480, Roof);
float fade     = saturate((d - nearDist) / 70) * saturate((0.5 * Box - length(r.xy)) / 250);
if (fade <= 0)
    return float3(0, 0, 0);

// Build a camera-facing quad, or one stretched along the wind.
float2 c     = UV - 0.5;
float  w     = Width * (0.55 + 0.9 * frac(seed * 3.3)) * (1 + d / 700 * FarScale) * fade;
float3 n     = r / max(d, 1);
float3 up    = lerp(ResolvedView.ViewUp, normalize(Vel.xyz), Streak);
float3 right = Streak > 0.5 ? normalize(cross(up, n)) : ResolvedView.ViewRight;
float  h     = Streak > 0.5 ? Length * (0.7 + 0.6 * frac(seed * 5.1)) * fade : w;

return r + right * c.x * w + up * c.y * h;
