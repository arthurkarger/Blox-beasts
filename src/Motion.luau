-- Pure functions, in studs / seconds. Travel is towards -Z.
local Motion = {}
local sin, pi = math.sin, math.pi

function Motion.heave(t)
    local swell, cross = t * 1.34, t * 1.91 + 0.87
    return 0.056 * sin(swell) + 0.019 * sin(cross),
        0.0048 * sin(swell + 1.2), 0.0054 * sin(cross - 1.6)
end

function Motion.wake(t, phase, side, lane)
    local life = (phase + t / 3.9) % 1
    local z = -8.35 + 29.2 * life
    local spread = 0.5 * life + 3.7 * life * life
    local x = side * (8.02 + spread + lane * (0.46 + life * 0.6)
        + 0.19 * sin(14 * life + 7 * phase))
    local alpha = math.min(1, life * 12) * (1 - life ^ 1.65)
    return x, 0.058 + 0.047 * sin(7 * t + phase * 30), z,
        side * (0.055 + 0.29 * life), alpha
end

function Motion.crest(t, phase, lane, speed)
    local life = (phase + t * speed / 168) % 1
    local z = -84 + 168 * life
    local x = lane + 1.5 * sin(2 * pi * life + phase * 15)
    local y = 0.012 + 0.071 * sin(2.8 * t + lane) + 0.029 * sin(z * 0.36 + t)
    local alpha = math.min(1, life * 8, (1 - life) * 8)
        * (0.58 + 0.42 * sin(2.8 * t + lane))
    return x, y, z, alpha
end
return Motion
