#version 330 core

uniform int uMode;
uniform vec3 uColorA;
uniform vec3 uColorB;
uniform vec3 uBg;
out vec4 fragColor;

float srgbToLinear1(float c) {
    return c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4);
}

float linearToSrgb1(float c) {
    return c <= 0.0031308 ? c * 12.92 : 1.055 * pow(c, 1.0 / 2.4) - 0.055;
}

vec3 srgbToLinear(vec3 c) {
    return vec3(srgbToLinear1(c.r), srgbToLinear1(c.g), srgbToLinear1(c.b));
}

vec3 linearToSrgb(vec3 c) {
    return vec3(linearToSrgb1(c.r), linearToSrgb1(c.g), linearToSrgb1(c.b));
}

vec3 rgbToHsv(vec3 c) {
    float v = max(c.r, max(c.g, c.b));
    float delta = v - min(c.r, min(c.g, c.b));
    float s = (v == 0.0) ? 0.0 : delta / v;
    float h = 0.0;
    if (delta != 0.0) {
        if (v == c.r) {
            h = (c.g - c.b) / delta;
        } else if (v == c.g) {
            h = 2.0 + (c.b - c.r) / delta;
        } else {
            h = 4.0 + (c.r - c.g) / delta;
        }
        h = h / 6.0;
        if (h < 0.0) h += 1.0;
    }
    return vec3(h, s, v);
}

vec3 hsvToRgb(vec3 hsv) {
    vec3 k = clamp(abs(mod(hsv.x * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
    return hsv.z * mix(vec3(1.0), k, hsv.y);
}

vec3 blendSrgb(vec3 a, vec3 b, float t) {
    return linearToSrgb(mix(srgbToLinear(a), srgbToLinear(b), t));
}

void main() {
    float x = (gl_FragCoord.x - 0.5) / 63.0;
    float y = (gl_FragCoord.y - 0.5) / 63.0;
    vec3 color = vec3(0.0);
    if (uMode == 1) {
        color = srgbToLinear(vec3(x, y, 0.5));
    } else if (uMode == 2) {
        color = linearToSrgb(vec3(x, y, 0.5));
    } else if (uMode == 3) {
        color = rgbToHsv(vec3(x, y, 0.25));
    } else if (uMode == 4) {
        color = hsvToRgb(vec3(x, y, 0.8));
    } else if (uMode == 5) {
        color = blendSrgb(uColorA, uColorB, x);
    } else if (uMode == 6) {
        color = blendSrgb(uBg, hsvToRgb(vec3(x, 1.0, 1.0)), y);
    }
    fragColor = vec4(color, 1.0);
}
