#光点图板子
#每次游戏开始时执行

#出生点
summon pig 0 6 0
tp @a 0 6 0
execute as @e[type=pig] at @s positioned ~ ~ ~ run tp ~~250~
execute as @e[type=pig] at @s positioned ~ ~-250~ run spawnpoint @a ~~~
execute as @e[type=pig] at @s positioned ~ ~-250~ run setworldspawn ~~~
spawnpoint @a 0 6 0

#初始按钮
summon parrot -5 7 0
execute as @e[type=parrot] at @s run tp ~~250~

scoreboard objectives add tempd dummy tempd
scoreboard objectives add tempe dummy tempe
scoreboard objectives add creeper dummy creeper
scoreboard players reset * creeper
scoreboard players set tempe date 0
scoreboard players set t date -1

#门方块重置
fill -4 7 4 -8 13 4 gray_stained_glass

#TITLE标题
titleraw @a subtitle {"rawtext":[{"text":"场景制作：刘風頎JanpNap"},{"text":"\n指令制作：玩游戏的小陆陆"}]}
titleraw @a title {"rawtext":[{"text":"§l§8Weakning From Dream"},{"text":"\n§r§7如梦初醒 §a第一关"}]}

#道具参数
scoreboard players add grenade mapargs 2
scoreboard players add ice mapargs 2
scoreboard players add fire mapargs 1
scoreboard players add superzombie mapargs 2

scoreboard players set GAMECHASE date 8
