execute as @a[tag=difficulty4,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用切换难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difficulty4
execute as @a[tag=difficulty4,tag=outgame] run say §7使用难度切换指令，切换难度为§6普通2
execute as @a[tag=difficulty4,tag=outgame] run scoreboard players set DDArank data 4
execute as @a[tag=difficulty4,tag=outgame] run tag @s remove difficulty4