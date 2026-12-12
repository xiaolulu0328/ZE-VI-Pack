#假摔
execute at @e[type=pig] run tp @a[r=3] ~~-250~

function MapSelect/moment
# execute if score chapter date matches 1 run function MapSelect/chapter1/moment
# execute if score chapter date matches 2 run function MapSelect/chapter2/moment
# execute if score chapter date matches 3 run function MapSelect/chapter3/moment
# execute if score chapter date matches 4 run function MapSelect/chapter4/moment
# execute if score chapter date matches 5 run function MapSelect/chapter5/moment
# execute if score chapter date matches 6 run function MapSelect/chapter6/moment
# execute if score chapter date matches 7 run function MapSelect/chapter7/moment
#监守者缴械
function Skill/Moment

function Skill/Props/trident
function Skill/Props/arrow
function Skill/Props/grenade

function Mechanism/weapon
function Mechanism/Player/Death
tag @a remove npc1
tag @a remove npc2
#NPC
function Mechanism/npc/moment
function Command/temp

execute as @e[type=parrot] at @s positioned ~~-250~ run particle minecraft:balloon_gas_particle ~~1~
execute as @e[type=parrot] at @s run tp ~~~
execute as @e[type=pig] at @s run tp ~~~
execute as @e[type=sheep] at @s run tp ~~~
effect @e[type=pig] resistance 999 6 true
effect @e[type=parrot] resistance 999 6 true
effect @e[type=sheep] resistance 999 6 true
#
effect @e[type=pig] resistance 999 6 true
effect @e[type=parrot] resistance 999 6 true
scoreboard players set @e[type=zombie] player 2
#杀狐狸
execute as @e[type=netease:pet] at @s run tp ~~100000~
kill @e[type=netease:pet]
kill @e[type=horse]
gamemode 2 @a[m=!2,tag=!gm]
#经验球
kill @e[type=xp_orb]
#掉落物
kill @e[type=item,name=!"§b冰冻弹——使用后对周围僵尸造成2.5秒冻结 期间无法攻击和移动",name=!"§a高爆手雷——碰撞后对周围僵尸造成一定爆炸伤害和短时间高强度减速",name=!"§c燃烧瓶——碰撞后10秒内对火焰范围的僵尸造成持续性中强度减速",name=!"肾上腺素——食用后获得一段时间的加速效果"]

#雷霆
execute at @e[type=lightning_bolt,tag=!lightning] run particle minecraft:totem_particle ~~1~
execute at @e[type=lightning_bolt,tag=!lightning] run particle minecraft:totem_particle ~~1~
execute at @e[type=lightning_bolt,tag=!lightning] run particle minecraft:totem_particle ~~1~
execute at @e[type=lightning_bolt,tag=!lightning] run kill @a[r=4]
tag @e[type=lightning_bolt] add linghning

#实体隐身
effect @e[type=parrot] invisibility 1 254 true
effect @e[type=sheep] invisibility 1 254 true
effect @e[type=pig] invisibility 1 254 true
effect @e[type=armor_stand] invisibility 1 254 true

scoreboard objectives add ban dummy
scoreboard objectives add creeper dummy
scoreboard players reset @e[type=!command_block_minecart] chapter

execute at @e[type=arrow,tag=!s] run playsound mob.warden.sonic_boom @a
tag @e[type=arrow] add s

execute as @e[type=xp_bottle] run scoreboard players add @s tempf 1
kill @e[type=xp_bottle,scores={tempf=40}]