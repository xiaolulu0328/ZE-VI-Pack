#
scoreboard players add @e[name=wind] temp 0
execute as @e[name=wind,scores={temp=0}] at @s run tp ^^^0.4
execute as @e[name=wind] at @s run tp ~~~~
#
execute as @e[name=wind] at @s run scoreboard players set @s temp 1
#blocks list
execute as @e[name=wind] if block ~ ~-298.5 ~ air run scoreboard players set @s temp 0
execute as @e[name=wind] if block ~ ~-298.5 ~ light_block run scoreboard players set @s temp 0
execute as @e[name=wind] if block ~ ~-298.5 ~ structure_void run scoreboard players set @s temp 0

#Max Duration
scoreboard players add @e[name=wind] tempb 1
scoreboard players set @e[name=wind,scores={tempb=240..}] temp 1
#Kiss
execute as @e[name=wind,scores={temp=1}] at @s run kill @e[tag=wind]
execute as @e[name=wind,scores={temp=1}] at @s run kill @s
#

execute as @e[name=wind] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=6] ~~~
execute if score storm date matches 1 as @e[name=wind] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=5] ~~~
execute if score storm date matches 2 as @e[name=wind] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=7] ~~~

execute as @e[name=wind,tag=grass] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=8] ~~~
execute if score storm date matches 1 as @e[name=wind,tag=grass] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=7] ~~~
execute if score storm date matches 2 as @e[name=wind,tag=grass] at @s positioned ~~-300~ run tp @a[tag=!zipline,scores={player=2},r=9] ~~~


execute as @e[name=wind] at @s positioned ~~-300~ run scoreboard players set @a[tag=!zipline,scores={player=2},r=6] disarm 5