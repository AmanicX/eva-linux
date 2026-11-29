--!nonstrict
local common = require("./provider.luau")
function onQuery(text)
  common.query("install", text)
end
function onActivate(id)
  common.activate("install", id)
end
