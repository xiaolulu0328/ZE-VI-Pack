execute as @a[tag=difflock-1,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用锁定难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difflock-1
execute as @a[tag=difflock-1,tag=outgame] run say §l§7使用难度锁定指令，取消锁定难度
execute as @a[tag=difflock-1,tag=outgame] run scoreboard players set @e[type=command_block_minecart] difflock -1
execute as @a[tag=difflock-1,tag=outgame] run tag @s remove difflock-1