execute as @a[tag=difficulty3,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty3
execute as @a[tag=difficulty3,tag=outgame] run say §7使用难度切换指令，切换难度为§e普通1
execute as @a[tag=difficulty3,tag=outgame] run scoreboard players set DDArank date 3
execute as @a[tag=difficulty3,tag=outgame] run tag @s remove difficulty3