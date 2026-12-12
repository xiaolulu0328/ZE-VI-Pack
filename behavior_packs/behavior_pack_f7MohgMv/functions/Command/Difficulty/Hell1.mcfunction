execute as @a[tag=difficulty7,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty7
execute as @a[tag=difficulty7,tag=outgame] run say §7使用难度切换指令，切换难度为§4炼狱1
execute as @a[tag=difficulty7,tag=outgame] run scoreboard players set DDArank date 7
execute as @a[tag=difficulty7,tag=outgame] run tag @s remove difficulty7