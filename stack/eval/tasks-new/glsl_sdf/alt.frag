#version 330 core

uniform int uMode;
uniform vec2 uShift;
out vec4 fragColor;

float sdCircle(vec2 p, vec2 center, float radius) {
    return length(p - center) - radius;
}

// halfSize is the outer half size; the sharp core box is halfSize - radius.
float sdRoundBox(vec2 p, vec2 center, vec2 halfSize, float radius) {
    vec2 q = abs(p - center) - (halfSize - vec2(radius));
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - radius;
}

float shapeA(vec2 p) {
    return sdCircle(p, vec2(24.0, 32.0), 14.0);
}

float shapeB(vec2 p) {
    return sdRoundBox(p, vec2(40.0, 32.0), vec2(12.0, 8.0), 2.0);
}

float smoothUnion(float da, float db, float k) {
    float h = clamp(0.5 + 0.5 * (db - da) / k, 0.0, 1.0);
    return mix(db, da, h) - k * h * (1.0 - h);
}

float sceneDist(vec2 p) {
    return smoothUnion(shapeA(p), shapeB(p), 8.0);
}

vec3 sceneColor(float d) {
    vec3 background = vec3(0.1, 0.1, 0.15);
    vec3 shape = vec3(0.95, 0.6, 0.2);
    float c = clamp(0.5 - d, 0.0, 1.0);
    return mix(background, shape, c);
}

vec3 gray(float d) {
    return vec3(0.5 + d / 64.0);
}

void main() {
    vec2 p = gl_FragCoord.xy;
    vec3 color = vec3(0.0);
    if (uMode == 1) {
        color = gray(sdCircle(p, vec2(32.0), 20.0));
    } else if (uMode == 2) {
        color = gray(sdRoundBox(p, vec2(32.0), vec2(20.0, 12.0), 4.0));
    } else if (uMode == 3) {
        color = gray(min(shapeA(p), shapeB(p)));
    } else if (uMode == 4) {
        color = gray(max(shapeB(p), -shapeA(p)));
    } else if (uMode == 5) {
        color = gray(sceneDist(p));
    } else if (uMode == 6 || uMode == 7) {
        float d = sceneDist(p - uShift);
        color = sceneColor(d);
        if (uMode == 7) {
            float o = clamp(2.0 - abs(d), 0.0, 1.0);
            color = mix(color, vec3(1.0), o);
        }
    }
    fragColor = vec4(color, 1.0);
}
