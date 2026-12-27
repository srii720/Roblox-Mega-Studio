local UIS = game:GetService("UserInputService")
local remote = game:GetService("ReplicatedStorage"):WaitForChild("MegaAbility")
UIS.InputBegan:Connect(function(input, processed)
 if not processed and input.KeyCode == Enum.KeyCode.Q then
  remote:FireServer("SprintBurst")
 end
end)
