#GAME TIME FLOW
scoreboard players add GAME date 0
execute if score t date matches 0.. run scoreboard players remove t date 1

execute if score t date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§e大门打开倒计时 "},{"score":{"name":"t","objective":"date"}}]}
execute if score t date matches 0 run title @a actionbar §e大门已打开

execute if score GAMECHASE date matches 1.. run scoreboard players add GAMECHASE date -1
execute if score GAMECHASE date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"date"}}]}
execute if score GAMECHASE date matches 8 run function GameFlow/DDAprop

execute if score t date matches 1.. if score GAMECHASE date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"date"}},{"text":"\n§e大门打开倒计时 §e"},{"score":{"name":"t","objective":"date"}}]}
execute if score t date matches 0 if score GAMECHASE date matches 1.. run titleraw @a actionbar {"rawtext":[{"text":"§c母体僵尸出现倒计时 "},{"score":{"name":"GAMECHASE","objective":"date"}},{"text":"\n§e大门已打开"}]}

execute if score GAMECHASE date matches 0 run function GameFlow/Chase

#中途 开通道补给 DDA
execute if score t date matches 0 run function Mechanism/sub/doorsupply

#GAMEOVER
execute if score GAMEOVER date matches 1.. run scoreboard players add GAMEOVER date -1

scoreboard players reset allplayer date

execute as @a run scoreboard players add allplayer date 1

tag @a remove outgame

execute if score GAMEOVER date matches 0.. if score allplayer date matches ..1 run title @a actionbar §d▷ §a等待其他玩家加入... 再有一名玩家加入即可开始游戏 §b◁

execute if score GAMEOVER date matches 0.. if score allplayer date matches ..1 run tag @a add outgame

execute if score GAMEOVER date matches 0.. if score allplayer date matches 2.. run title @a actionbar §d▷ §e游戏结束 下一局游戏即将开始 §b◁

execute if score GAMEOVER date matches 0.. run tag @a add outgame

execute if score GAMEOVER date matches ..1 if score allplayer date matches 2.. run function GameFlow/Start

