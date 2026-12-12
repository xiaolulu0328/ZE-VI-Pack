execute as @e[tag=creeper_explode] at @s run tp 0 -1000 0
execute as @e[tag=creeper_explode] at @s run kill

tag @e[type=creeper] add NPC
scoreboard objectives add creeper dummy
scoreboard players add @e[type=creeper] creeper 0

#高压苦力怕
event entity @e[type=creeper,name=§d高压苦力怕,scores={creeper=0}] minecraft:become_charged

#阻止原版苦力怕爆炸事件
event entity @e[type=creeper,scores={creeper=0}] minecraft:stop_exploding

#检测并开始爆炸蓄力
scoreboard players reset * temp
scoreboard players set @e[type=creeper] temp 0
execute as @a[scores={player=1}] at @s run scoreboard players set @e[type=creeper,r=7] temp 1
scoreboard players add @e[scores={temp=1}] creeper 1
scoreboard players set @e[scores={temp=0}] creeper 0

#爆炸闪烁动画
event entity @e[type=creeper,scores={creeper=1}] minecraft:start_exploding
event entity @e[type=creeper,scores={creeper=20}] minecraft:stop_exploding
event entity @e[type=creeper,scores={creeper=22}] minecraft:start_exploding
event entity @e[type=creeper,scores={creeper=41}] minecraft:stop_exploding
event entity @e[type=creeper,scores={creeper=43}] minecraft:start_exploding
event entity @e[type=creeper,scores={creeper=62}] minecraft:stop_exploding
event entity @e[type=creeper,scores={creeper=64}] minecraft:start_exploding
event entity @e[type=creeper,scores={creeper=83}] minecraft:stop_exploding
event entity @e[type=creeper,scores={creeper=85}] minecraft:start_exploding

#根据DDA调整爆炸时间
execute if score DDArank date matches 7.. run tag @e[type=creeper,scores={creeper=1}] add creeper_explode

execute if score DDArank date matches 5.. run tag @e[type=creeper,scores={creeper=15}] add creeper_explode

execute if score DDArank date matches 3.. run tag @e[type=creeper,scores={creeper=35}] add creeper_explode

#最高50tick爆
tag @e[type=creeper,scores={creeper=50}] add creeper_explode

#重写苦力怕爆炸
execute as @e[tag=creeper_explode] at @s run particle minecraft:huge_explosion_lab_misc_emitter ~ ~1 ~
execute as @e[tag=creeper_explode] at @s run playsound random.explode @a ~ ~ ~
execute as @e[tag=creeper_explode,name=!debuff,name=!§d高压苦力怕] at @s run tag @a[r=4] add npc1
execute as @e[tag=creeper_explode,name=§d高压苦力怕] at @s run tag @a[r=6] add npc2
execute as @e[tag=creeper_explode,name=debuff] at @s run effect @a[r=4,scores={player=1}] slowness 5 4 true
execute as @e[tag=creeper_explode,name=debuff] at @s run effect @a[r=4,scores={player=1}] nausea 5 255 true
execute as @e[type=command_block_minecart,scores={tempd=7..}] at @s as @e[tag=creeper_explode,name=§d高压苦力怕] at @s run tag @a[r=10] add npc1
tag @a[scores={player=2}] remove npc1
execute as @e[tag=creeper_explode] at @s run kill @a[tag=npc1]
execute as @e[tag=creeper_explode] at @s run kill @a[tag=npc2]
function Mechanism/Player/Death

effect @e[name=debuff] weakness 100 255