scoreboard players set @s cd 500
scoreboard objectives add creeper dummy
scoreboard players add @s creeper 1

effect @s speed 3 1 true
effect @s[scores={creeper=3..}] speed 3 3 true

title @s subtitle §9▷ §d自爆 §b技能激活 §9◁
title @s[scores={creeper=3..}] subtitle §9▷ §d高爆 §b技能激活 §9◁
title @s title §a
scoreboard players set @s[scores={creeper=3..}] creeper 0