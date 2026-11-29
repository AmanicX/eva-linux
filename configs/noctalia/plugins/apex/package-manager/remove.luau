--!nonstrict
local common = require("./provider.luau")
function onQuery(text)
  common.query("remove", text)
end
function onActivate(id)
  common.activate("remove", id)
end
