#GAME TIME FLOW
scoreboard players add GAME data 0
execute if score t data matches 0.. run scoreboard players remove t data 1

execute if score t data matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§e大门打开倒计时 "},{"score":{"name":"t","objective":"data"}}]}
execute if score t data matches 0 run title @a actionbar §e大门已打开

execute if score GAMECHASE data matches 1.. run scoreboard players add GAMECHASE data -1
execute if score GAMECHASE data matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"data"}}]}
execute if score GAMECHASE data matches 8 run function GameFlow/DDAprop

execute if score t data matches 1.. if score GAMECHASE data matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"data"}},{"text":"\n§e大门打开倒计时 §e"},{"score":{"name":"t","objective":"data"}}]}
execute if score t data matches 0 if score GAMECHASE data matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"data"}},{"text":"\n§e大门已打开"}]}

execute if score GAMECHASE data matches 0 run function GameFlow/Chase

#中途 开通道补给 DDA
execute if score t data matches 0 run function Mechanism/sub/doorsupply

#GAMEOVER
execute if score GAMEOVER data matches 1.. run scoreboard players add GAMEOVER data -1

scoreboard players reset allplayer data

execute as @a run scoreboard players add allplayer data 1

tag @a remove outgame

execute if score GAMEOVER data matches 0.. if score allplayer data matches ..1 run title @a actionbar §d▷ §a等待其他玩家加入... 再有一名玩家加入即可开始游戏 §b◁

execute if score GAMEOVER data matches 0.. if score allplayer data matches ..1 run tag @a add outgame

execute if score GAMEOVER data matches 0.. if score allplayer data matches 2.. run title @a actionbar §d▷ §e游戏结束 下一局游戏即将开始 §b◁

execute if score GAMEOVER data matches 0.. run tag @a add outgame

execute if score GAMEOVER data matches ..1 if score allplayer data matches 2.. run function GameFlow/Start

