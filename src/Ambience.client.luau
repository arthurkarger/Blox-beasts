-- Optional Creator Store effects, independent from the movement scripts.
-- No asset load blocks gameplay. Set enabled to false for a silent scene.
local enabled = true
if not enabled then return end
local service = game:GetService("SoundService")
local function effect(name, id, volume, looped, speed)
    local sound = Instance.new("Sound")
    sound.Name = name
    sound.SoundId = "rbxassetid://" .. id
    sound.Volume = volume
    sound.Looped = looped
    sound.PlaybackSpeed = speed
    sound.Parent = service
    if looped then sound:Play() end
    return sound
end

local sea = effect("Water and breeze", "9126010630", 0.18, true, 0.88)
local boards = effect("Timbers", "9120835880", 0.048, false, 0.93)
local random = Random.new()
while task.wait(random:NextNumber(21, 38)) do
    if boards.IsLoaded then
        boards.PlaybackSpeed = random:NextNumber(0.80, 0.97)
        boards:Play()
    end
    if sea.IsLoaded then sea.Volume = random:NextNumber(0.15, 0.20) end
end
