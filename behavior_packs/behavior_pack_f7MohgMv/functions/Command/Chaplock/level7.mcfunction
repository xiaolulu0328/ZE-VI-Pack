execute as @a[tag=chaplock7,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用关卡锁定指令！"}]}
execute as @a[tag=!outgame] run tag @a remove chaplock7
execute as @a[tag=chaplock7,tag=outgame] run say §e使用关卡锁定指令，取消锁定关卡
execute as @a[tag=chaplock7,tag=outgame] run scoreboard players set chaplock data -1
execute as @a[tag=chaplock7,tag=outgame] run tag @s remove chaplock7