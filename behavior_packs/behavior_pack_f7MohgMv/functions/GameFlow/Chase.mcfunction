#解除player免感染
scoreboard players set @a[scores={player=3}] player 1
#启用DDA 选取母体僵尸
scoreboard players add DDArank date 0

execute if score DDArank date matches 8.. run scoreboard players set DDArank date 8

execute if score DDArank date matches 0.. run scoreboard players set DDArank date 0

scoreboard players reset allplayer date

execute as @a run scoreboard players add allplayer date 1

#选取母体僵尸 DDA

execute if score DDArank date matches 0..3 if score allplayer date matches 2.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 7.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 11.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 16.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 22.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 28.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 35.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 0..3 if score allplayer date matches 39.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2

execute if score DDArank date matches 4..6 if score allplayer date matches 2.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 6.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 9.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 11.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 15.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 19.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 23.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 27.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 31.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 35.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 4..6 if score allplayer date matches 39.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2

execute if score DDArank date matches 7.. if score allplayer date matches 2.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 5.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 8.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 10.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 13.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 16.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 19.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 22.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 25.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 28.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 31.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 34.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 37.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2
execute if score DDArank date matches 7.. if score allplayer date matches 40.. run scoreboard players set @r[tag=!nmt,scores={player=1}] player 2

#尸变指数 表现分启用
#null

#母体僵尸能力
clear @a[scores={player=2}]

execute as @a[scores={player=2}] run function Mechanism/sub/knives

#超级母体
scoreboard players add @a[scores={player=2}] zombie 0
scoreboard players set @e[type=command_block_minecart] temp 0
scoreboard players operation @e[type=command_block_minecart] temp = superzombie mapargs
execute if score superzombie mapargs matches 1 run scoreboard players set @r[scores={player=2}] zombie -2
execute if score superzombie mapargs matches 2 run scoreboard players set @r[scores={player=2}] zombie -1
execute if score superzombie mapargs matches 3 run scoreboard players set @r[scores={player=2}] zombie -2
execute if score superzombie mapargs matches 3 run scoreboard players set @r[scores={player=2,zombie=!-2}] zombie -1

execute as @a[scores={player=2,zombie=0}] run function Mechanism/sub/zombies
clear @a[scores={zombie=-1}]
execute as @a[scores={player=2,zombie=-1}] run scoreboard players set @s cd 1
execute as @a[scores={player=2,zombie=-1}] run function Mechanism/sub/knives
clear @a[scores={zombie=-2}]
execute as @a[scores={player=2,zombie=-2}] run scoreboard players set @s cd 1
execute as @a[scores={player=2,zombie=-2}] run function Mechanism/sub/knives

#初始血量 DDA
execute if score DDArank date matches 1.. run scoreboard players add @a[scores={player=2}] level 1
execute if score DDArank date matches 2.. run  scoreboard players add @a[scores={player=2}] level 1
execute if score DDArank date matches 3.. run  scoreboard players add @a[scores={player=2}] level 1
execute if score DDArank date matches 5.. run  scoreboard players add @a[scores={player=2}] level 1
execute if score DDArank date matches 7.. run  scoreboard players add @a[scores={player=2}] level 1

execute as @a[scores={player=2}] run function Mechanism/sub/attribute

kill @a[scores={player=2}]

say §a@a[scores={player=2}] §c为母体僵尸
title @a actionbar §a@a[scores={player=2}] §c为母体僵尸
title @a subtitle §a@a[scores={player=2}] §c为母体僵尸
title @a title §f
#启用胜负判定
scoreboard players set GAME date 1
scoreboard players reset GAMECHASE date
#表现分重置
scoreboard players reset * score
scoreboard players add @a score 0
#卡鬼特色
scoreboard players set @a[scores={death=2,player=1}] death 3
