#龙卷风
execute as @e[tag=wind] at @s positioned ~~-300~ run particle minecraft:balloon_gas_particle ^ ^ ^1
execute as @e[tag=wind] at @s positioned ~~-300.5~ run particle minecraft:balloon_gas_particle ^ ^ ^0.7
execute as @e[tag=wind] at @s positioned ~~-301~ run particle minecraft:balloon_gas_particle ^ ^ ^0.7
execute as @e[tag=wind] at @s positioned ~~-301.5~ run particle minecraft:balloon_gas_particle ^ ^ ^0.9
execute as @e[tag=wind] at @s positioned ~~-302~ run particle minecraft:balloon_gas_particle ^ ^ ^1.1

execute as @e[tag=wind,tag=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^1.5
execute as @e[tag=wind,tag=grass] at @s positioned ~~-301~ run particle minecraft:villager_happy ^ ^ ^1.3
execute as @e[tag=wind,tag=grass] at @s positioned ~~-302~ run particle minecraft:villager_happy ^ ^ ^1.3
#
execute as @e[tag=wind] at @s positioned ~~-299.7~ run particle minecraft:water_evaporation_manual ^^^1.15
execute as @e[tag=wind] at @s positioned ~~-302.3~ run particle minecraft:water_evaporation_manual ^^^1.3
#
execute as @e[tag=wind] at @s positioned ~~-299.5~ run particle minecraft:falling_dust_top_snow_particle ^^^1.25

scoreboard players add @e[tag=wind] tempc 0
scoreboard players set @e[tag=wind,rx=-25] tempc 0
scoreboard players set @e[tag=wind,rxm=25] tempc 1
execute as @e[tag=wind,scores={tempc=1}] run tp ~~~ ~25~-2.5
execute as @e[tag=wind,scores={tempc=0}] run tp ~~~ ~25~2.5

#龙卷风2次
execute as @e[tag=wind] at @s positioned ~~-300~ run particle minecraft:balloon_gas_particle ^ ^ ^1
execute as @e[tag=wind] at @s positioned ~~-300.5~ run particle minecraft:balloon_gas_particle ^ ^ ^0.7
execute as @e[tag=wind] at @s positioned ~~-301~ run particle minecraft:balloon_gas_particle ^ ^ ^0.7
execute as @e[tag=wind] at @s positioned ~~-301.5~ run particle minecraft:balloon_gas_particle ^ ^ ^0.9
execute as @e[tag=wind] at @s positioned ~~-302~ run particle minecraft:balloon_gas_particle ^ ^ ^1.1

execute as @e[tag=wind,tag=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^1.5
execute as @e[tag=wind,tag=grass] at @s positioned ~~-301~ run particle minecraft:villager_happy ^ ^ ^1.3
execute as @e[tag=wind,tag=grass] at @s positioned ~~-302~ run particle minecraft:villager_happy ^ ^ ^1.3
#
execute as @e[tag=wind] at @s positioned ~~-299.7~ run particle minecraft:water_evaporation_manual ^^^1.15
execute as @e[tag=wind] at @s positioned ~~-302.3~ run particle minecraft:water_evaporation_manual ^^^1.3
#
execute as @e[tag=wind] at @s positioned ~~-299.5~ run particle minecraft:falling_dust_top_snow_particle ^^^1.25

scoreboard players add @e[tag=wind] tempc 0
scoreboard players set @e[tag=wind,rx=-25] tempc 0
scoreboard players set @e[tag=wind,rxm=25] tempc 1
execute as @e[tag=wind,scores={tempc=1}] run tp ~~~ ~25~-2.5
execute as @e[tag=wind,scores={tempc=0}] run tp ~~~ ~25~2.5
execute as @e[name=wind] at @s run tp @e[tag=wind] ~~3~