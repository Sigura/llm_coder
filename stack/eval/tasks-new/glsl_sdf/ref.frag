#version 330 core
uniform int uMode;
uniform vec2 uShift;
out vec4 fragColor;

float sdCircle(vec2 p, vec2 c, float r) { return length(p - c) - r; }

float sdRoundBox(vec2 p, vec2 c, vec2 half_size, float r) {
    vec2 q = abs(p - c) - (half_size - vec2(r));
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

float shapeA(vec2 p) { return sdCircle(p, vec2(24.0, 32.0), 14.0); }
float shapeB(vec2 p) { return sdRoundBox(p, vec2(40.0, 32.0), vec2(12.0, 8.0), 2.0); }

float smoothUnion(float da, float db, float k) {
    float h = clamp(0.5 + 0.5 * (db - da) / k, 0.0, 1.0);
    return mix(db, da, h) - k * h * (1.0 - h);
}

vec3 scene(vec2 p) {
    float d = smoothUnion(shapeA(p - uShift), shapeB(p - uShift), 8.0);
    float c = clamp(0.5 - d, 0.0, 1.0);
    vec3 col = mix(vec3(0.1, 0.1, 0.15), vec3(0.95, 0.6, 0.2), c);
    if (uMode == 7) col = mix(col, vec3(1.0), clamp(2.0 - abs(d), 0.0, 1.0));
    return col;
}

void main() {
    vec2 p = gl_FragCoord.xy;
    float d;
    if (uMode == 1) d = sdCircle(p, vec2(32.0), 20.0);
    else if (uMode == 2) d = sdRoundBox(p, vec2(32.0), vec2(20.0, 12.0), 4.0);
    else if (uMode == 3) d = min(shapeA(p), shapeB(p));
    else if (uMode == 4) d = max(shapeB(p), -shapeA(p));
    else if (uMode == 5) d = smoothUnion(shapeA(p), shapeB(p), 8.0);
    else if (uMode == 6 || uMode == 7) { fragColor = vec4(scene(p), 1.0); return; }
    else { fragColor = vec4(0.0, 0.0, 0.0, 1.0); return; }
    fragColor = vec4(vec3(0.5 + d / 64.0), 1.0);
}
