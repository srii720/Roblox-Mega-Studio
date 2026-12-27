local Cooldowns = require("../src/shared/Cooldowns")
local now = 0
local c = Cooldowns.new(function() return now end)
assert(c:tryUse("a", 5))
assert(not c:tryUse("a", 5))
assert(c:tryUse("b", 5))
now = 5
assert(c:tryUse("a", 5))
print("Cooldown tests passed")
