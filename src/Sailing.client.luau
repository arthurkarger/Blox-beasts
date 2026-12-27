-- No physical movement, camera override, server remotes or per-frame Instances.
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local Motion = require(game:GetService("ReplicatedStorage"):WaitForChild("Motion"))
local raft = workspace:WaitForChild("Raft")
local hull = raft:WaitForChild("Hull")
local pivot = hull:WaitForChild("Waterline")
local rest = pivot.CFrame
local clouds = workspace:WaitForChild("Clouds")
local cloudRest = clouds:GetPivot()
local compact = UIS.TouchEnabled and not UIS.KeyboardEnabled
local rng = Random.new(284)
local fx = Instance.new("Folder")
fx.Name = "LocalSea"
fx.Parent = workspace
local parts, frames, foam, crests = {}, {}, {}, {}
local function piece(name, color, x, y, z)
    local part = Instance.new("Part")
    part.Name = name
    part.Anchored = true
    part.CanCollide = false
    part.CanTouch = false
    part.CanQuery = false
    part.CastShadow = false
    part.Material = Enum.Material.SmoothPlastic
    part.Color = color
    part.Size = Vector3.new(x, y, z)
    part.Transparency = 1
    part.Parent = fx
    parts[#parts + 1] = part
    return #parts
end

local function between(a, b)
    return rng:NextNumber(a, b)
end

-- Two staggered strings of broken foam. Widen and fade toward the stern.
local n = compact and 12 or 18
for side = -1, 1, 2 do
    for i = 1, n do
        local outer = i % 3 == 0
        local tint = outer and Color3.fromRGB(118, 226, 244) or Color3.fromRGB(235, 253, 255)
        foam[#foam + 1] = {
            id = piece("Spray", tint, between(0.18, 0.51), 0.09, between(0.75, 2.55)),
            phase = (i + between(-0.32, 0.32)) / n, side = side,
            lane = outer and 1.15 or between(-0.14, 0.43),
        }
    end
end

local count = compact and 36 or 62
for i = 1, count do
    -- Distribute a few more ripples close to the deck for the default camera.
    local radius = (i <= count / 2) and 24 or 82
    local lane = between(-radius, radius)
    local long = i % 4 == 0
    local tint = long and Color3.fromRGB(81, 204, 233) or Color3.fromRGB(192, 241, 248)
    crests[i] = {
        id = piece("Ripple", tint, between(1.2, long and 7.5 or 3.8), 0.055, between(0.16, 0.44)),
        phase = (i - between(0, 0.85)) / count, lane = lane, speed = between(6.35, 7.5),
        yaw = between(-0.24, 0.24),
    }
end

local function place(index, x, y, z, yaw, opacity)
    frames[index] = CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
    local tr = 1 - math.floor(opacity * 24 + 0.5) / 24
    if math.abs(parts[index].Transparency - tr) > 0.01 then
        parts[index].Transparency = tr
    end
end

local elapsed, skyTime = 0, 0
local tickLength = compact and 1/30 or 1/60
local function animate(dt)
    elapsed = elapsed + dt
    skyTime = skyTime + dt
    if elapsed < tickLength - 0.0001 then return end
    elapsed = math.max(0, elapsed - tickLength) % tickLength
    local t = workspace:GetServerTimeNow() - 1767225600
    local rise, pitch, roll = Motion.heave(t)
    hull:PivotTo(rest * CFrame.new(0, rise, 0) * CFrame.Angles(pitch, 0, roll))
    if skyTime > 0.1 then
        skyTime = 0
        clouds:PivotTo(cloudRest * CFrame.new(18 * math.sin(t * math.pi / 120), 0,
            27 * math.sin(t * math.pi / 90)))
    end
    for _, f in ipairs(foam) do
        local x, y, z, yaw, alpha = Motion.wake(t, f.phase, f.side, f.lane)
        place(f.id, x, y, z, yaw, 0.91 * alpha)
    end
    for _, r in ipairs(crests) do
        local x, y, z, alpha = Motion.crest(t, r.phase, r.lane, r.speed)
        place(r.id, x, y, z, r.yaw, 0.58 * alpha)
    end
    workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end
animate(1)
RunService.RenderStepped:Connect(animate)
