execute as @a[tag=difficulty8,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty8
execute as @a[tag=difficulty8,tag=outgame] run say §8使用难度切换指令，切换难度为§4炼狱2
execute as @a[tag=difficulty8,tag=outgame] run scoreboard players set DDArank date 8
execute as @a[tag=difficulty8,tag=outgame] run tag @s remove difficulty8