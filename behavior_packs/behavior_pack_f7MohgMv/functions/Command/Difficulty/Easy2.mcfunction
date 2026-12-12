execute as @a[tag=difficulty2,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty2
execute as @a[tag=difficulty2,tag=outgame] run say §7使用难度切换指令，切换难度为§b简单2
execute as @a[tag=difficulty2,tag=outgame] run scoreboard players set DDArank date 2
execute as @a[tag=difficulty2,tag=outgame] run tag @s remove difficulty2