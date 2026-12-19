#TITLE标题
scoreboard players add @s skilldata 1
execute as @s[scores={skilldata=1}] at @s run scoreboard players set @s cd 1000
execute as @s[scores={skilldata=1}] at @s run title @a[scores={skill=6}] actionbar §2草-加强§a释放成功，冷却50秒后可再次使用

execute as @s[scores={skilldata=2}] at @s run scoreboard players set @s cd 1100
execute as @s[scores={skilldata=2}] at @s run title @a[scores={skill=6}] actionbar §2草-加强§a释放成功，冷却55秒后可再次使用

execute as @s[scores={skilldata=3}] at @s run scoreboard players set @s cd 1200
execute as @s[scores={skilldata=3}] at @s run title @a[scores={skill=6}] actionbar §2草-加强§a释放成功，冷却60秒后可再次使用

execute as @s[scores={skilldata=4}] at @s run scoreboard players set @s cd 1300
execute as @s[scores={skilldata=4}] at @s run title @a[scores={skill=6}] actionbar §2草-加强§a释放成功，冷却65秒后可再次使用

execute as @s[scores={skilldata=5..}] at @s run scoreboard players set @s cd 1400
execute as @s[scores={skilldata=5..}] at @s run title @a[scores={skill=6}] actionbar §2草-加强§a释放成功，冷却70秒后可再次使用

tag @a remove grass
tag @p[r=7,scores={player=1,skill=1..,skill=!6}] add grass
tellraw @a[tag=grass] {"rawtext":[{"text":"[§6●§f] §b"},{"selector":"@a[tag=grass]"},{"text":" §2受草神器效果强化，下一次使用神器将被加强"}]}
tellraw @s {"rawtext":[{"text":"[§6●§f] §b"},{"selector":"@a[tag=grass]"},{"text":" §2受草神器效果强化，下一次使用神器将被加强"}]}
title @a[tag=grass] title §f
title @a[tag=grass] subtitle §2受到草神器效果强化
clear @a[scores={player=1,skill=6}] wind_charge
clear @a[scores={player=1,skill=6}] splash_potion