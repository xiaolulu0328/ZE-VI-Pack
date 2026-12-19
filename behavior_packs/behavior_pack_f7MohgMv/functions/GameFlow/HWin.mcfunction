#TITLE 
title @a subtitle §1人类胜利
title @a title §1HUMANS WIN

#data
scoreboard players add HWin data 1
scoreboard players add DDArank data 1
scoreboard players set DDAnum data 4

#GAME OVER
function GameFlow/Over

#GAME Chapter
scoreboard players add chapter data 1
function MapSelect/chapter

#PLAYER SCORE
scoreboard players add @a[scores={player=1}] score 100
scoreboard players set @e door 0
execute as @e[type=gvlcc:ice,tag=grass] run fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass
execute as @e[type=gvlcc:ice,tag=!grass] run fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass