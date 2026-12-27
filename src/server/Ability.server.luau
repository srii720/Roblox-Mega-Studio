local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Cooldowns = require(RS.MegaStudio.Cooldowns)
local remote = Instance.new("RemoteEvent")
remote.Name = "MegaAbility"
remote.Parent = RS
local states = {}
Players.PlayerRemoving:Connect(function(player) states[player] = nil end)
remote.OnServerEvent:Connect(function(player, ability)
 if ability ~= "SprintBurst" then return end
 local character = player.Character
 local humanoid = character and character:FindFirstChildOfClass("Humanoid")
 if not humanoid or humanoid.Health <= 0 then return end
 local state = states[player] or Cooldowns.new()
 states[player] = state
 if not state:tryUse(ability, 5) then return end
 local original = humanoid.WalkSpeed
 humanoid.WalkSpeed = original + 8
 task.delay(1, function()
  if humanoid.Parent and humanoid.WalkSpeed == original + 8 then humanoid.WalkSpeed = original end
 end)
end)
