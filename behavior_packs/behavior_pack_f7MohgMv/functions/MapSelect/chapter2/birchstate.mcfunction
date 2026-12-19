#按钮图板子
#文件名作用同chapter

#出生点
summon pig -1034.00 177 482.00
tp @a -1034.00 177 482.00
execute as @e[type=pig] at @s positioned ~ ~ ~ run tp ~~250~
execute as @e[type=pig] at @s positioned ~ ~-250 ~ run spawnpoint @a ~~~
execute as @e[type=pig] at @s positioned ~ ~-250 ~ run setworldspawn ~~~
spawnpoint @a -1034.00 177 482.00

#初始按钮
setblock -1037 181 566 stone_button ["button_pressed_bit"=false,"facing_direction"=5]

scoreboard objectives add tempd dummy tempd
scoreboard objectives add tempe dummy tempe
scoreboard objectives add creeper dummy creeper
scoreboard players reset * creeper
scoreboard players set t data -1

#门方块重置
fill -1032 181 567 -1037 184 567 white_stained_glass

#TITLE标题
titleraw @a subtitle {"rawtext":[{"text":"§f场景制作：Steve麦克\n指令：玩游戏的小陆陆 Minecraft_痕"}]}
titleraw @a title {"rawtext":[{"text":"§l§8Weakning From Dream"},{"text":"\n§r§7如梦初醒 §a第二关"}]}

#道具参数
scoreboard players add grenade mapargs 3
scoreboard players add ice mapargs 2
scoreboard players add fire mapargs 3
scoreboard players add superzombie mapargs 1
