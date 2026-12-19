#重置计分板
scoreboard objectives add chaplock dummy
scoreboard objectives add difflock dummy
execute as @e[type=command_block_minecart,scores={chaplock=!-1}] run scoreboard players operation chapter data = chaplock data
execute as @e[type=command_block_minecart,scores={difflock=!-1}] run scoreboard players operation DDArank data = difflock data
scoreboard players reset @e lightning
scoreboard players set @a cold -100
#scoreboard players reset * ttt
scoreboard players reset * ice
scoreboard players reset * warm 
scoreboard players reset GAMEOVER data
scoreboard players reset * death
scoreboard players reset * tempb
scoreboard players reset * temp
#保存胜场数据scoreboard players reset * data
scoreboard players reset * zombie
scoreboard players reset * skill
# scoreboard players reset * knife
scoreboard players reset * player
scoreboard players reset * show
scoreboard players reset * ability
scoreboard players reset * slow
scoreboard players reset * disarm
scoreboard players reset * Edisarm
scoreboard players set @a fire 0
scoreboard players reset * t
scoreboard players reset * tt
scoreboard players reset * door
scoreboard players reset * seven
scoreboard players reset * cd
scoreboard players reset * grenade
scoreboard players reset * freeze
scoreboard players reset * level
scoreboard players reset * creeper
scoreboard players reset * zipline
scoreboard players reset * tempp
scoreboard players reset * tempj
tag @a remove zipline

#保存玩家表现分
scoreboard players reset * score
#11/26加入 chapter
scoreboard players reset * mapargs
scoreboard players reset * duration
scoreboard players reset * skilldata
scoreboard players set t data -1
scoreboard players add @a slow 0
scoreboard players add DDAnum data 0
scoreboard players add DDArank data 0
scoreboard players add @a skill 0
scoreboard players operation §c僵尸胜场 show = ZWin data
scoreboard players operation §b人类胜场 show = HWin data

#GAME data SET
gamerule commandblockoutput false
gamerule commandblocksenabled true
gamerule dodaylightcycle false
gamerule doentitydrops false
gamerule dofiretick false
gamerule doimmediaterespawn true
gamerule doinsomnia false
gamerule domobloot true
gamerule domobspawning false
gamerule dotiledrops false
gamerule doweathercycle false
gamerule drowningdamage true
gamerule falldamage false
gamerule firedamage false
gamerule keepinventory true
gamerule mobgriefing false
gamerule naturalregeneration true
gamerule pvp true
gamerule sendcommandfeedback false
gamerule showcoordinates false
gamerule showdeathmessages false
gamerule tntexplodes false

gamemode 2 @a
time set noon
weather clear
difficulty easy
fog @a remove a
camerashake stop @a[scores={player=1}]

gamerule keepinventory false
clear @a
xp -9999l @a
scoreboard players set @a player 1
scoreboard players set GAMECHASE data 10
scoreboard players set GAME data 2
scoreboard players set @a death 2
kill @a
inputpermission set @a movement enabled
tag @a remove fire

#DDA NUM 计算处理

execute if score DDArank data matches 1.. if score DDAnum data matches ..0 run scoreboard players add DDArank data -1

execute if score DDAnum data matches ..0 run scoreboard players set DDAnum data 4

execute if score DDArank data matches 8.. run scoreboard players set DDArank data 7

#重置场上数据
execute as @e[type=gvlcc:ice,tag=grass] run fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass
execute as @e[type=gvlcc:ice,tag=!grass] run fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass
kill @e[type=!player]

#TITLE标题
title @a actionbar §a母体僵尸将在10秒后出现，快跑

#场景选取
function MapSelect/birchstate
scoreboard players add chapter data 0
execute if score chapter data matches ..0 run scoreboard players set chapter data 1
execute if score chapter data matches 1 run function MapSelect/chapter1/birchstate
execute if score chapter data matches 2 run function MapSelect/chapter2/birchstate
execute if score chapter data matches 3 run function MapSelect/chapter3/birchstate
execute if score chapter data matches 4 run function MapSelect/chapter4/birchstate
execute if score chapter data matches 5 run function MapSelect/chapter5/birchstate
execute if score chapter data matches 6 run function MapSelect/chapter6/birchstate
execute if score chapter data matches 7 run function MapSelect/chapter7/birchstate

#神器保护
effect @e[type=gvlcc:skillblackhole] resistance 999 6 true
effect @e[type=gvlcc:skillice] resistance 999 6 true
effect @e[type=gvlcc:skillwater] resistance 999 6 true
effect @e[type=gvlcc:skillwind] resistance 999 6 true
effect @e[type=gvlcc:skillfire] resistance 999 6 true
effect @e[type=gvlcc:skillgrass] resistance 999 6 true

effect @e[type=gvlcc:skillblackhole] instant_health 999 6 true
effect @e[type=gvlcc:skillice] instant_health 999 6 true
effect @e[type=gvlcc:skillwater] instant_health 999 6 true
effect @e[type=gvlcc:skillwind] instant_health 999 6 true
effect @e[type=gvlcc:skillfire] resistance 999 6 true
effect @e[type=gvlcc:skillgrass] resistance 999 6 true

replaceitem entity @a slot.hotbar 0 air

stopsound @a