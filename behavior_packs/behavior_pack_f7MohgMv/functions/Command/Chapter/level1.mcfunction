execute as @a[tag=chapter1,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用换图指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chapter1
execute as @a[tag=chapter1,tag=outgame] run say §e使用换图指令，切换关卡为§a第一关
execute as @a[tag=chapter1,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chapter 1
execute as @a[tag=chapter1,tag=outgame] run tag @s remove chapter1