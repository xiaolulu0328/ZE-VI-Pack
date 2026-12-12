execute as @a[tag=chapter5,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用换图指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chapter5
execute as @a[tag=chapter5,tag=outgame] run say §e使用换图指令，切换关卡为§eSP
execute as @a[tag=chapter5,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chapter 5
execute as @a[tag=chapter5,tag=outgame] run tag @s remove chapter5