execute as @a[tag=chapter2,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用换图指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chapter2
execute as @a[tag=chapter2,tag=outgame] run say §e使用换图指令，切换关卡为§a第二关
execute as @a[tag=chapter2,tag=outgame] run scoreboard players set @e[type=command_block_minecart] chapter 2
execute as @a[tag=chapter2,tag=outgame] run tag @s remove chapter2