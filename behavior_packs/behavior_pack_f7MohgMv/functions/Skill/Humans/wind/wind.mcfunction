execute if score storm data matches 0 as @a[scores={player=1,skill=4}] run scoreboard players set @s cd 900
execute if score storm data matches 1 as @a[scores={player=1,skill=4}] run scoreboard players set @s cd 1100
execute if score storm data matches 2 as @a[scores={player=1,skill=4}] run scoreboard players set @s cd 1040
execute if score storm data matches 0 run title @a[scores={skill=4}] actionbar §b风§a释放成功，冷却45秒后可再次使用
execute if score storm data matches 1 run title @a[scores={skill=4}] actionbar §b风§a释放成功，冷却55秒后可再次使用
execute if score storm data matches 2 run title @a[scores={skill=4}] actionbar §b风§a释放成功，冷却47秒后可再次使用

execute as @a[scores={skill=4}] at @s run summon armor_stand wind ~ ~ ~
execute as @a[scores={skill=4}] at @s run tp @e[name=wind] @s
execute as @a[tag=grass,scores={skill=4}] at @s run tag @e[name=wind] add grass
execute as @e[name=wind] at @s run tp ~~300~ ~ 0
tag @s remove grass
#特效
execute as @e[name=wind] at @s run summon boat
execute as @e[name=wind] at @s run tag @e[type=boat,c=1,tag=!used,name=!Bfire] add wind
execute as @e[name=wind,tag=grass] at @s run tag @e[type=boat,tag=wind] add grass
tag @e[type=boat] add used