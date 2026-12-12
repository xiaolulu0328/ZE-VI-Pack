execute as @a[tag=chaplock2,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用关卡锁定指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chaplock2
execute as @a[tag=chaplock2,tag=outgame] run say §e使用关卡锁定指令，锁定关卡为§a第二关
execute as @a[tag=chaplock2,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chaplock 2
execute as @a[tag=chaplock2,tag=outgame] run tag @s remove chaplock2