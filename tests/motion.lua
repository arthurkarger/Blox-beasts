-- Run from the repository root with a Lua 5.3+ interpreter.
local M = dofile("src/Motion.luau")
local high, low, minRoll, maxRoll = 0,0,0,0
for i=0,60*300 do
    local t = 31073558.123 + i/60
    local y,p,r = M.heave(t)
    local edge = 8*(math.abs(p)+math.abs(r))
    high, low = math.max(high, y+edge), math.min(low, y-edge)
    minRoll,maxRoll=math.min(minRoll,r),math.max(maxRoll,r)
    assert(math.abs(y)+edge < 0.16, "deck deviated too far")
    local x,h,z,a,op = M.wake(t,0.33,-1,0.25)
    local x2,h2,z2,a2,op2 = M.wake(t+1/60,0.33,-1,0.25)
    assert(x < -8 and h >= 0 and a < 0 and op>=0 and op<=1)
    if z2 < z then
        assert(op < 0.02 and op2 < 0.06, "wake popped into existence")
    else
        assert(math.abs((z2-z)*60-29.2/3.9)<0.0001)
    end
    local _,_,z3,b = M.crest(t,0.5,15,7)
    local _,_,z4,c = M.crest(t+1/60,0.5,15,7)
    assert(b>=0 and b<=1 and math.abs(z3)<=84)
    if z4 < z3 then assert(b < 0.01 and c < 0.01) end
end
assert(minRoll<0 and maxRoll>0)
print(("5 minutes / 60 Hz. Worst corner displacement %.3f to %.3f studs"):format(low,high))
