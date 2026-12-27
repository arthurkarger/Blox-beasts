-- 4 Weeks on a Raft | 0.1.0
-- One shared water volume. All movement is cosmetic, local to each viewer.
local Players = game:GetService("Players")
local sea = workspace.Terrain
local scene = workspace:WaitForChild("Raft")
local deck = scene:WaitForChild("Deck")
local preview = workspace:FindFirstChild("StudioSea")

sea.WaterColor = Color3.fromRGB(21, 139, 202)
sea.WaterTransparency = 0.32
sea.WaterReflectance = 0.16
sea.WaterWaveSize = 0.12
sea.WaterWaveSpeed = 10
-- Both faces of the volume line up with the 4-stud voxel grid.
sea:FillBlock(CFrame.new(0, -12, 0), Vector3.new(1280, 24, 1280), Enum.Material.Water)
if preview then preview:Destroy() end

-- Free swimming near the raft. Bring swimmers back before they reach the
-- edge of this small test area or dive through the bottom of the water.
while task.wait(0.5) do
    for _, player in ipairs(Players:GetPlayers()) do
        local character = player.Character
        local root = character and character:FindFirstChild("HumanoidRootPart")
        local hum = character and character:FindFirstChildOfClass("Humanoid")
        if root and hum and hum.Health > 0 then
            local delta = root.Position - deck.Position
            if delta.Y < -16 or delta.X ^ 2 + delta.Z ^ 2 > 56 ^ 2 then
                root.AssemblyLinearVelocity = Vector3.zero
                root.AssemblyAngularVelocity = Vector3.zero
                character:PivotTo(deck.CFrame * CFrame.new(0, 5, 0))
            end
        end
    end
end
