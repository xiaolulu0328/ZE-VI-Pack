execute as @a[tag=chapter3,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用换图指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chapter3
execute as @a[tag=chapter3,tag=outgame] run say §e使用换图指令，切换关卡为§9EX
execute as @a[tag=chapter3,tag=outgame] run scoreboard players set chapter date 3
execute as @a[tag=chapter3,tag=outgame] run tag @s remove chapter3