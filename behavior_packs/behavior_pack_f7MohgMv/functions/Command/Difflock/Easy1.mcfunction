execute as @a[tag=difflock1,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用锁定难度指令！"}]}
execute as @a[tag=!outgame] run tag @a remove difflock1
execute as @a[tag=difflock1,tag=outgame] run say §l§7使用难度锁定指令，锁定难度为§a简单1
execute as @a[tag=difflock1,tag=outgame] run scoreboard players set @e[type=command_block_minecart] difflock 1
execute as @a[tag=difflock1,tag=outgame] run tag @s remove difflock1