execute as @a[tag=difflock4,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用锁定难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difflock4
execute as @a[tag=difflock4,tag=outgame] run say §l§7使用难度锁定指令，锁定难度为§6普通2
execute as @a[tag=difflock4,tag=outgame] run scoreboard players set @e[type=command_block_minecart] difflock 4
execute as @a[tag=difflock4,tag=outgame] run tag @s remove difflock4