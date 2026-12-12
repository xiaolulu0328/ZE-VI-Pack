#苦力怕爆炸 
particle minecraft:huge_explosion_emitter ~~~ 
playsound random.explode @a ~~~

scoreboard players reset @a temp 
scoreboard players set @a[r=9,scores={player=1}] temp 2
scoreboard players set @a[r=6,scores={player=1}] temp 3
scoreboard players set @a[r=3,scores={player=1}] temp 4

execute as @p[scores={temp=2..4}] run title @a[scores={cd=440,zombie=4}] subtitle §9▷ §d技能命中：§b@a[scores={temp=2..4}] §9◁
execute as @p[scores={temp=2..4}] run title @a[scores={cd=440,zombie=4}] title §f
effect @a[scores={temp=2..}] slowness 6 5 true
effect @a[scores={temp=3..}] blindness 6 0 true
kill @a[scores={temp=4}]

function Mechanism/Player/Death
kill @s