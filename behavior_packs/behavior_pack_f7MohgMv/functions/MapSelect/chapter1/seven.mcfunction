#每秒执行

#Seven
#Seven前置
spawnpoint @a 0 6 0
setworldspawn 0 6 0
scoreboard players set temp data 0
execute as @e[type=parrot] at @s positioned ~~-250~ if entity @p[r=3.5] run scoreboard players set temp data 1
execute if score t data matches -1 if score temp data matches 1 run scoreboard players add door data 1
#execute @e[scores={t=-1,temp=1}] ~~~ scoreboard players operation @s door = @s 

#特殊需求

#僵尸开门
execute at @e[type=parrot] positioned ~~-250~ as @p[r=3.5,scores={player=2}] at @s run tp @a[scores={player=1}] ~~~
execute at @e[type=parrot] positioned ~~-250~ if entity @p[r=3.5,scores={player=2}] run say §c僵尸碰触到了开门按钮 传送所有人类
execute at @e[type=parrot] positioned ~~-250~ if entity @p[r=3.5,scores={player=2}] run title @a subtitle §c僵尸碰触到了开门按钮 传送所有人类
execute at @e[type=parrot] positioned ~~-250~ if entity @p[r=3.5,scores={player=2}] run title @a title §f
 
#Kill Parrot
execute if score t data matches -1 if score temp data matches 1 run kill @e[type=parrot]
 
execute if score t data matches -1 if score temp data matches 1 if score door data matches 1 run summon parrot 0 17 0
execute if score t data matches -1 if score temp data matches 1 if score door data matches 2 run summon parrot -16 7 41

execute if score t data matches -1 if score temp data matches 1 if score door data matches 6 run summon parrot -42 7 56
execute if score t data matches -1 if score temp data matches 1 if score door data matches 7 run summon parrot -75 7 20
execute if score t data matches -1 if score temp data matches 1 if score door data matches 8 run summon parrot -97 7 8

#门开后下一扇门重置
execute if score t data matches -1 if score temp data matches 1 if score door data matches 1 run fill -9 9 -8 -9 15 -12 gray_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 2 run fill -15 7 43 -18 10 43 gray_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 2 run fill -30 12 28 -33 15 28 red_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 3 run fill -25 15 38 -28 12 38 gray_stained_glass

execute if score t data matches -1 if score temp data matches 1 if score door data matches 6 run fill -52 19 27 -52 15 31 gray_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 7 run fill -94 7 10 -94 12 6 gray_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 7 run fill -93 7 17 -89 11 17 yellow_stained_glass
execute if score t data matches -1 if score temp data matches 1 if score door data matches 8 run fill -95 14 35 -99 18 35 gray_stained_glass

execute if score t data matches -1 if score temp data matches 1 as @e[type=parrot] at @s run tp ~~250~
 

#大门时间以及难度梯度设置
scoreboard players reset tempd data
#原选择器对 temp 重复写 0 和 1，按末值 temp=1 处理
execute if score door data matches 1.. if score t data matches -1 if score temp data matches 1 run scoreboard players operation tempd data = DDArank data
execute if score door data matches 1 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 8
execute if score door data matches 2 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 28
execute if score door data matches 3 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 20

execute if score door data matches 6 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 34
execute if score door data matches 7 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 45
execute if score door data matches 8 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 38
execute if score door data matches 9 if score t data matches -1 if score temp data matches 1 run scoreboard players set t data 60
 
#门打开清除方块
execute if score door data matches 1 if score t data matches 0 run fill -4 7 4 -8 13 4 air
execute if score door data matches 2 if score t data matches 0 run fill -9 9 -8 -9 15 -12 air
execute if score door data matches 3 if score t data matches 0 run fill -15 7 43 -18 10 43 air
execute if score door data matches 4 if score t data matches 0 run fill -30 12 28 -33 15 28 air
execute if score door data matches 4 if score t data matches 0 run fill -25 15 38 -28 12 38 air
execute if score door data matches 5 if score t data matches 0 run fill -34 17 29 -34 20 32 air
execute if score door data matches 6 if score t data matches 0 run fill -46 7 54 -46 13 58 air
execute if score door data matches 7 if score t data matches 0 run fill -52 19 27 -52 15 31 air
execute if score door data matches 8 if score t data matches 0 run fill -94 7 10 -94 12 6 air
execute if score door data matches 9 if score t data matches 0 run fill -95 14 35 -99 18 35 air

execute if score door data matches 1 if score t data matches 0 run summon gvlcc:skillwater -6 17 0
execute if score door data matches 3 if score t data matches 0 run summon gvlcc:skillwind -12 7 45
execute if score door data matches 5 if score t data matches 0 run summon gvlcc:skillgrass -43 10 24
execute if score door data matches 5 if score t data matches 0 run setblock -43 10 24 air

execute if score door data matches 3 if score t data matches -1 run scoreboard players set t data 37
execute if score door data matches 3 if score t data matches 37 run scoreboard players set door data 4

execute if score door data matches 4 if score t data matches 0 run title @a subtitle §e新的道路已刷新
execute if score door data matches 4 if score t data matches 0 run title @a title §f
execute if score door data matches 4 if score t data matches 0 run fill -30 12 28 -33 15 28 air
execute if score door data matches 4 if score t data matches 0 run fill -34 17 29 -34 20 32 gray_stained_glass

execute if score door data matches 4 if score t data matches -1 run scoreboard players set t data 60
execute if score door data matches 4 if score t data matches 60 run scoreboard players set door data 5

execute if score door data matches 5 if score t data matches 0 run fill -46 7 54 -46 13 58 gray_stained_glass
execute if score door data matches 5 if score t data matches 0 run summon parrot -49 257 50


#蓝门
scoreboard objectives add blue_door dummy
scoreboard players add blue_door data 0
execute if entity @a[x=-15,y=12,z=29,dx=3,dy=3,dz=3] if score blue_door data matches 0..4 run scoreboard players add blue_door data 1
execute if score blue_door data matches 5.. run scoreboard players add blue_door data 1
execute if score blue_door data matches 10.. run scoreboard players set blue_door data 0
execute if score blue_door data matches 0..4 run fill -15 12 33 -18 15 33 light_blue_stained_glass
execute if score blue_door data matches 5.. run fill -15 12 33 -18 15 33 air

#复活点激活
execute if score door data matches 2 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 15
execute if score door data matches 2 if score t data matches 0 run scoreboard players set seven data 1
execute if score door data matches 2 if score t data matches 0 run title @a subtitle §a注意 15秒后传送滞后玩家至新复活点
execute if score door data matches 2 if score t data matches 0 run title @a title §f

execute if score door data matches 5 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 5 if score t data matches 0 run scoreboard players set seven data 2
execute if score door data matches 5 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 5 if score t data matches 0 run title @a title §f

execute if score door data matches 7 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 17
execute if score door data matches 7 if score t data matches 0 run scoreboard players set seven data 3
execute if score door data matches 7 if score t data matches 0 run title @a subtitle §a注意 17秒后传送滞后玩家至新复活点
execute if score door data matches 7 if score t data matches 0 run title @a title §f

execute if score door data matches 9 if score t data matches 0 run scoreboard players set §e人类胜利 show 10
execute if score door data matches 9 if score t data matches 0 run title @a subtitle §e10s后人类胜利
execute if score door data matches 9 if score t data matches 0 run title @a title §f
 
#传送点
scoreboard players reset temp data
scoreboard players operation temp data = §a滞后玩家传送 show
execute if score temp data matches 1.. run scoreboard players add §a滞后玩家传送 show -1
execute if score temp data matches ..0 run scoreboard players reset §a滞后玩家传送 show
execute if score temp data matches ..0 run scoreboard players set @a temp 0
 
execute if score seven data matches 1 if score temp data matches 0 run scoreboard players set @a[x=-38,y=5,z=-26,dx=27,dy=20,dz=70] temp 1
execute if score seven data matches 1 if score temp data matches 0 run tp @e[type=pig] -27 5 16

execute if score seven data matches 2 if score temp data matches 0 run scoreboard players set @a[x=-35,y=6,z=27,dx=-17,dy=8,dz=32] temp 1
execute if score seven data matches 2 if score temp data matches 0 run tp @e[type=pig] -38 7 47

execute if score seven data matches 3 if score temp data matches 0 run scoreboard players set @a[x=-70,y=6,z=34,dx=-29,dy=7,dz=-28] temp 1
execute if score seven data matches 3 if score temp data matches 0 run tp @e[type=pig] -62 5 20
 
#传送狼250
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run tp @a[scores={temp=0},m=2] ~~~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run tp ~~250~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~-250~
 
#新重生点激活
scoreboard players reset temp data
scoreboard players operation temp data = §a新重生点激活 show
execute if score temp data matches 1.. run scoreboard players add §a新重生点激活 show -1
execute if score temp data matches ..0 run scoreboard players reset §a新重生点激活 show
 
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run tp ~~250~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~-250~
 
#人类胜利
scoreboard players reset temp data
scoreboard players operation temp data = §e人类胜利 show
execute if score temp data matches 1.. run scoreboard players add §e人类胜利 show -1
execute if score temp data matches ..0 run scoreboard players reset §e人类胜利 show
execute if score temp data matches 0 run scoreboard players reset tempb data
execute if score temp data matches 0 as @a[scores={player=1}] run scoreboard players add tempb data 1
execute if score temp data matches 0 if score tempb data matches 1.. run function GameFlow/HWin
