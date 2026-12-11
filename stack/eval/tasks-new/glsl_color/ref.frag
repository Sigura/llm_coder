#version 330 core
uniform int uMode;
uniform vec3 uColorA;
uniform vec3 uColorB;
uniform vec3 uBg;
out vec4 fragColor;

vec3 toLinear(vec3 c) {
    return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThanEqual(c, vec3(0.04045)));
}

vec3 toSrgb(vec3 c) {
    return mix(1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, c * 12.92, lessThanEqual(c, vec3(0.0031308)));
}

vec3 rgbToHsv(vec3 c) {
    float v = max(c.r, max(c.g, c.b));
    float delta = v - min(c.r, min(c.g, c.b));
    float s = v == 0.0 ? 0.0 : delta / v;
    float h = 0.0;
    if (delta > 0.0) {
        if (v == c.r) h = (c.g - c.b) / delta;
        else if (v == c.g) h = 2.0 + (c.b - c.r) / delta;
        else h = 4.0 + (c.r - c.g) / delta;
        h /= 6.0;
        if (h < 0.0) h += 1.0;
    }
    return vec3(h, s, v);
}

vec3 hsvToRgb(vec3 c) {
    vec3 k = clamp(abs(mod(c.x * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
    return c.z * mix(vec3(1.0), k, c.y);
}

void main() {
    float x = (gl_FragCoord.x - 0.5) / 63.0, y = (gl_FragCoord.y - 0.5) / 63.0;
    vec3 col = vec3(0.0);
    if (uMode == 1) col = toLinear(vec3(x, y, 0.5));
    else if (uMode == 2) col = toSrgb(vec3(x, y, 0.5));
    else if (uMode == 3) col = rgbToHsv(vec3(x, y, 0.25));
    else if (uMode == 4) col = hsvToRgb(vec3(x, y, 0.8));
    else if (uMode == 5) col = toSrgb(mix(toLinear(uColorA), toLinear(uColorB), x));
    else if (uMode == 6) col = toSrgb(mix(toLinear(uBg), toLinear(hsvToRgb(vec3(x, 1.0, 1.0))), y));
    fragColor = vec4(col, 1.0);
}
