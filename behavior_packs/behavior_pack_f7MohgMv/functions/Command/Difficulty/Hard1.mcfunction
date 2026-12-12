execute as @a[tag=difficulty5,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty5
execute as @a[tag=difficulty5,tag=outgame] run say §7使用难度切换指令，切换难度为§l§9困难1
execute as @a[tag=difficulty5,tag=outgame] run scoreboard players set DDArank date 5
execute as @a[tag=difficulty5,tag=outgame] run tag @s remove difficulty5