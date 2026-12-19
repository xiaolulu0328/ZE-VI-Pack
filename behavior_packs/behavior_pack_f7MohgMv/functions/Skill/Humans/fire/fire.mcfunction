#TITLE标题
execute if score storm data matches 0 as @a[scores={player=1,skill=5}] run scoreboard players set @s cd 1000
execute if score storm data matches 1.. as @a[scores={player=1,skill=5}] run scoreboard players set @s cd 1100
execute if score storm data matches 0 run title @a[scores={skill=5}] actionbar §c火§a释放成功，冷却50秒后可再次使用
execute if score storm data matches 1.. run title @a[scores={skill=5}] actionbar §c火§a释放成功，冷却55秒后可再次使用

execute at @s run summon armor_stand fire ~ ~ ~

execute as @s[tag=grass] run tag @e[name=fire] add grass

execute as @e[name=fire] at @s run tp ~~300~
execute as @s at @s run effect @a[r=30,scores={player=1}] resistance 1 254 true
#execute @s ~~~ summon gvlcc:firee
tag @s remove grass