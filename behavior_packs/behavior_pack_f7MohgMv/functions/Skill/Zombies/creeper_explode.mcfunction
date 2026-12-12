#苦力怕爆炸 
particle minecraft:huge_explosion_emitter ~~~ 
playsound random.explode @a ~~~

scoreboard players reset @a temp 
scoreboard players set @a[r=6,scores={player=1}] temp 1

execute as @p[scores={temp=1}] at @s run title @a[scores={cd=440,zombie=4}] subtitle §9▷ §d技能命中：§b@a[scores={temp=1}] §9◁
execute as @p[scores={temp=1}] at @s run title @a[scores={cd=440,zombie=4}] title §f

effect @a[scores={temp=1}] slowness 5 4 true
effect @a[scores={temp=1}] nausea 8 0