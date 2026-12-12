execute as @a[tag=chaplock1,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用关卡锁定指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chaplock1
execute as @a[tag=chaplock1,tag=outgame] run say §e使用关卡锁定指令，锁定关卡为§a第一关
execute as @a[tag=chaplock1,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chaplock 1
execute as @a[tag=chaplock1,tag=outgame] run tag @s remove chaplock1