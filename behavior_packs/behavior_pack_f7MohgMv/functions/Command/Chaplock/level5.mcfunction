execute as @a[tag=chaplock5,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用关卡锁定指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chaplock5
execute as @a[tag=chaplock5,tag=outgame] run say §e使用关卡锁定指令，锁定关卡为§eSP
execute as @a[tag=chaplock5,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chaplock 5
execute as @a[tag=chaplock5,tag=outgame] run tag @s remove chaplock5