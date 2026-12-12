scoreboard players add @s zombie 0
scoreboard players random @s[scores={zombie=0}] zombie 1 4

#给予技能物品
scoreboard players set @s cd 1
#僵尸血量 MapArgs
scoreboard players operation @s level = zombiehp mapargs
#僵尸禁用 MapArgs
scoreboard players reset @s temp
scoreboard players operation @s[scores={zombie=1}] temp = banzombie1 mapargs
scoreboard players operation @s[scores={zombie=2}] temp = banzombie2 mapargs
scoreboard players operation @s[scores={zombie=3}] temp = banzombie3 mapargs
scoreboard players operation @s[scores={zombie=4}] temp = banzombie4 mapargs
scoreboard players operation @s[scores={zombie=-1}] temp = banzombie5 mapargs
execute as @s[scores={temp=1}] run scoreboard players set @s zombie 0
execute as @s[scores={temp=1}] run function Mechanism/sub/zombies

#TITLE self提示
title @s[scores={zombie=1}] subtitle §f技能 -> 暴走
title @s[scores={zombie=2}] subtitle §f技能 -> 沙隐
title @s[scores={zombie=3}] subtitle §f技能 -> 缴械
title @s[scores={zombie=4}] subtitle §f技能 -> 自爆/高爆
title @s[scores={zombie=-1}] subtitle §f技能 -> 盾免

title @s[scores={zombie=1}] title §c僵尸
title @s[scores={zombie=2}] title §6尸壳
title @s[scores={zombie=3}] title §b溺尸
title @s[scores={zombie=4}] title §a苦力怕
title @s[scores={zombie=-1}] title §9凋零


