--!nonstrict
function onQuery(text)
  launcher.setResults(text, {{
    id = "open", title = "Add Windows app",
    subtitle = "Choose an .exe, test it with Wine, then create a launcher",
    glyph = "brand-windows",
  }})
end

function onActivate(id)
  if id ~= "open" then return end
  local started = noctalia.runAsync({
    "python3", noctalia.pluginDir() .. "/window.py",
    noctalia.getColor("primary") or "#D95757",
  })
  if not started then
    noctalia.notifyError("Windows app", "Could not open setup window")
  end
end
