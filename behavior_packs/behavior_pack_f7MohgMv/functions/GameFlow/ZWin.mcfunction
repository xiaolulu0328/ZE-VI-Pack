#TITLE
title @a subtitle §c僵尸胜利
title @a title §cZOMBIES WIN

#Date
scoreboard players add ZWin date 1
scoreboard players add DDAnum date -1

function MapSelect/zwin

#GAME OVER
function GameFlow/Over
scoreboard players set @e door 0