#TITLE
title @a subtitle §c僵尸胜利
title @a title §cZOMBIES WIN

#data
scoreboard players add ZWin data 1
scoreboard players add DDAnum data -1

function MapSelect/zwin

#GAME OVER
function GameFlow/Over
scoreboard players set @e door 0