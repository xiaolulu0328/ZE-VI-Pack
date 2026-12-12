scoreboard players set @s cd 500
execute if score storm date matches 0 as @a[scores={player=1,skill=2}] run scoreboard players set @s cd 500
execute if score storm date matches 1.. as @a[scores={player=1,skill=2}] run scoreboard players set @s cd 300


summon gvlcc:propice ^^1^7

execute as @s[tag=grass] at @s run summon gvlcc:propice ^-4^1^4
execute as @s[tag=grass] at @s run summon gvlcc:propice ^4^1^4
execute as @s[tag=grass] at @s run summon gvlcc:propice ^-4^1^8
execute as @s[tag=grass] at @s run summon gvlcc:propice ^4^1^8
execute as @s[tag=grass] at @s run summon gvlcc:propice ^^1^11
execute as @s[tag=grass] at @s run playsound mob.zombie.remedy @a ~ ~ ~

#冰冻雷
execute as @e[type=snowball] at @s run particle minecraft:water_drip_particle ~~0.1~

execute as @e[type=gvlcc:propice] at @s run particle minecraft:knockback_roar_particle ~~1~
execute as @e[type=gvlcc:propice] at @s run function Skill/Props/firebottle

execute as @e[type=gvlcc:freeze] at @s run tp ~~~

#Explode
# execute as @s[tag=grass] if score storm date matches 0 as @e[type=gvlcc:propice] at @s run say @a[tag=!zipline,scores={player=2},r=7]
execute as @s[tag=grass] if score storm date matches 0 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 100
execute as @s[tag=grass] if score storm date matches 1 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 70
execute as @s[tag=grass] if score storm date matches 2 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 140

execute as @e[type=gvlcc:propice] at @s as @a[scores={player=2,freeze=1..},r=7] at @s positioned ~~300~ run kill @e[type=gvlcc:freeze,c=1,r=3]
execute as @e[type=gvlcc:propice] at @s as @a[scores={player=2},r=7] at @s run summon gvlcc:freeze ~~300~ 0 0
kill @e[type=gvlcc:propice]

tag @s remove grass