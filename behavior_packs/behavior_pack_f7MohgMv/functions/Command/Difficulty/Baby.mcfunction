execute as @a[tag=difficulty0,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty0
execute as @a[tag=difficulty0,tag=outgame] run say §7使用难度切换指令，切换难度为§f轮椅
execute as @a[tag=difficulty0,tag=outgame] run scoreboard players set DDArank data 0
execute as @a[tag=difficulty0,tag=outgame] run tag @s remove difficulty0