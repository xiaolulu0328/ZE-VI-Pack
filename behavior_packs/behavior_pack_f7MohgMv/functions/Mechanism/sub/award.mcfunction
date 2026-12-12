execute as @a[tag=npc] run say §c被 §6尸壳NPC §c感染为僵尸

execute as @a[tag=npc1] run say §c被 §6苦力怕NPC §c感染为僵尸
tag @a[tag=npc1] add npc

execute as @a[tag=npc2] run say §c被 §d高压苦力怕NPC §c感染为僵尸
tag @a[tag=npc2] add npc

#杀敌反馈
scoreboard players reset @e temp
execute as @a[tag=!npc,tag=!npc1,scores={player=1,death=0}] at @s run scoreboard players set @e[c=1,type=player,r=5.5,scores={player=2,death=!0}] temp 1

title @a[scores={temp=1}] subtitle §l§o§d▶ §a成功感染 §b◀
title @a[scores={temp=1}] title §f
scoreboard players add @a[scores={temp=1}] level 1
scoreboard players add @a[scores={temp=1}] score 40
execute as @a[scores={temp=1}] run function Mechanism/sub/attribute

execute if entity @a[scores={temp=1}] as @a[scores={player=1,death=0}] run say §c被 §a@e[c=1,type=player,r=5.5,scores={temp=1,death=!0}] §c感染为僵尸

scoreboard players reset @e temp

#雷霆
execute at @e[type=lightning_bolt] as @a[scores={death=0},r=4] run scoreboard players set @e[type=command_block_minecart] temp 1
execute at @e[type=lightning_bolt] as @a[scores={death=0},r=4] run tag @s add 雷

execute as @a[scores={death=0},tag=雷] run say 因 §e雷霆 §e落下§c无处可逃

tag @a remove 雷
tag @a remove npc
tag @a remove brightkill
tag @a remove waterkill
tag @a remove npc1