local Cooldowns = {}
Cooldowns.__index = Cooldowns
function Cooldowns.new(clock)
 return setmetatable({clock = clock or os.clock, ready = {}}, Cooldowns)
end
function Cooldowns:tryUse(id, duration)
 assert(type(duration) == "number" and duration >= 0 and duration < math.huge)
 local now = self.clock()
 if now < (self.ready[id] or -math.huge) then return false end
 self.ready[id] = now + duration
 return true
end
return Cooldowns
