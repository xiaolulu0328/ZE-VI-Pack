scoreboard objectives add tempc dummy
scoreboard objectives add tempd dummy

#高爆雷
#particle
execute as @e[type=ender_pearl] at @s run particle minecraft:lava_drip_particle ~~0.1~
execute as @e[type=gvlcc:grenade] at @s run effect @a[scores={player=2},r=7] slowness 4 4 true
execute as @e[type=gvlcc:grenade] at @s run kill @e[type=zombie,r=7]
execute as @e[type=gvlcc:grenade] at @s run kill @e[type=husk,r=7]
execute as @e[type=gvlcc:grenade] at @s run scoreboard players set @a[scores={player=2},r=7] grenade 2
execute as @e[type=gvlcc:grenade] at @s run particle minecraft:huge_explosion_emitter ~~~
execute as @e[type=gvlcc:grenade] at @s run playsound random.explode @a ~~~
kill @e[type=gvlcc:grenade]

#effect damade clear
scoreboard players add @a[scores={grenade=-1..}] grenade -1
effect @a[scores={grenade=1}] instant_damage 1 0 true
effect @a[scores={grenade=-1}] instant_damage 0 0 true

#燃烧弹
#particle
execute as @e[type=egg] at @s run particle minecraft:basic_flame_particle ~~0.1~
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~~0.3~3
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~~0.3~-3
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~3~0.3~
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~-3~0.3~
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~3~0.3~3
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~-3~0.3~-3
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~3~0.3~-3
execute as @e[type=gvlcc:fire] at @s positioned ~~-300~ run particle minecraft:basic_flame_particle ~-3~0.3~3
execute as @e[type=gvlcc:fire] at @s run tp ~~~

scoreboard players add @e[type=gvlcc:fire] tempb 1
execute as @e[type=gvlcc:fire,scores={tempb=1}] at @s run tp ~~300~
scoreboard players add @a[scores={fire=1..}] fire -1

execute as @e[type=gvlcc:fire] at @s positioned ~-3~-303~-3 run scoreboard players set @a[dx=6,dy=6,dz=6,scores={player=2}] fire 65
execute as @e[type=gvlcc:fire] at @s positioned ~-3~-303~-3 run scoreboard players set @a[dx=6,dy=6,dz=6,scores={player=1}] fire 1

#wither clear slow---
scoreboard players set @a[scores={fire=1..,zombie=-1,duration=0..}] fire 0
effect @a[scores={fire=1..,player=2}] slowness 1 2 true

execute if score storm data matches 0 run kill @e[type=gvlcc:fire,scores={tempb=300..}]
execute if score storm data matches 1 run kill @e[type=gvlcc:fire,scores={tempb=150..}]
execute if score storm data matches 2 run kill @e[type=gvlcc:fire,scores={tempb=200..}]


#黑洞雷
execute as @e[type=lingering_potion] at @s run particle minecraft:wither_boss_invulnerable ~~0.1~

execute as @a[tag=grass,scores={player=1,skill=3}] at @s run tag @e[type=gvlcc:blackhole] add grass
execute as @a[tag=grass,scores={player=1,skill=3}] at @s as @e[tag=grass,type=gvlcc:blackhole] at @s run summon armor_stand grass ~ ~300.5 ~
execute as @e[tag=grass,type=gvlcc:blackhole] at @s run tag @a[tag=grass,scores={player=1,skill=3}] remove grass

scoreboard players add @e[type=gvlcc:blackhole] tempd 1
execute as @e[type=gvlcc:blackhole,scores={tempd=1}] at @s positioned ~~0.5~ run particle gvlcc:blackhole ~~-0.5~
execute as @e[type=gvlcc:blackhole,scores={tempd=1}] at @s positioned ~~0.5~ run particle minecraft:wither_boss_invulnerable ~~~
execute as @e[type=gvlcc:blackhole,scores={tempd=1}] at @s positioned ~~0.5~ run tp @a[tag=!zipline,scores={player=2},r=7] ~~~

execute as @e[tag=grass,type=gvlcc:blackhole,scores={tempd=1}] at @s positioned ~~0.5~ run tp @a[tag=!zipline,scores={player=2},r=10] ~~~
execute as @e[type=gvlcc:blackhole,scores={tempd=1}] at @s positioned ~~0.5~ run scoreboard players set @a[scores={player=2},r=7] disarm 10

scoreboard players add @e[type=gvlcc:blackhole,scores={tempd=7}] tempc 1
scoreboard players set @e[type=gvlcc:blackhole,scores={tempd=7}] tempd 0

#explode
execute if score storm data matches 0 as @e[type=gvlcc:blackhole,scores={tempc=14}] at @s positioned ~~0.5~ run particle minecraft:huge_explosion_emitter ~~~
execute if score storm data matches 0 as @e[type=gvlcc:blackhole,scores={tempc=14}] at @s positioned ~~0.5~ run particle gvlcc:blackhole ~~-0.5~
execute if score storm data matches 0 as @e[type=gvlcc:blackhole,scores={tempc=14}] at @s positioned ~~0.5~ run particle minecraft:wither_boss_invulnerable ~~~
execute if score storm data matches 0 as @e[type=gvlcc:blackhole,scores={tempc=14}] at @s positioned ~~0.5~ run playsound random.explode @a ~~~

execute if score storm data matches 1.. as @e[type=gvlcc:blackhole,scores={tempc=20}] at @s positioned ~~0.5~ run particle minecraft:huge_explosion_emitter ~~~
execute if score storm data matches 1.. as @e[type=gvlcc:blackhole,scores={tempc=20}] at @s positioned ~~0.5~ run particle gvlcc:blackhole ~~-0.5~
execute if score storm data matches 1.. as @e[type=gvlcc:blackhole,scores={tempc=20}] at @s positioned ~~0.5~ run particle minecraft:wither_boss_invulnerable ~~~
execute if score storm data matches 1.. as @e[type=gvlcc:blackhole,scores={tempc=20}] at @s positioned ~~0.5~ run playsound random.explode @a ~~~

execute if score storm data matches 0 run kill @e[type=gvlcc:blackhole,scores={tempc=14..}]
execute if score storm data matches 1.. run kill @e[type=gvlcc:blackhole,scores={tempc=20..}]

#冰冻雷
execute as @e[type=snowball] at @s run particle minecraft:water_drip_particle ~~0.1~

execute as @e[type=gvlcc:propice] at @s run particle minecraft:knockback_roar_particle ~~1~
execute as @e[type=gvlcc:propice] at @s run function Skill/Props/firebottle

execute as @e[type=gvlcc:freeze] at @s run tp ~~~

#Explode
execute if score storm data matches 0 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 50
execute if score storm data matches 1 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 35
execute if score storm data matches 2 as @e[type=gvlcc:propice] at @s run scoreboard players set @a[tag=!zipline,scores={player=2},r=7] freeze 70

execute as @e[type=gvlcc:propice] at @s as @a[scores={player=2,freeze=1..},r=7] at @s positioned ~~300~ run kill @e[type=gvlcc:freeze,c=1,r=3]
execute as @e[type=gvlcc:propice] at @s as @a[scores={player=2},r=7] at @s run summon gvlcc:freeze ~~300~ 0 0

#Freeze Effect
execute as @e[type=gvlcc:freeze] at @s positioned ~~-300~ run tp @p[scores={freeze=1..},r=3] ~~~
scoreboard players add @a[scores={freeze=1..}] freeze -1
scoreboard players add @e[type=gvlcc:freeze] temp 1

execute if score storm data matches 0 run kill @e[type=gvlcc:freeze,scores={temp=50..}]
execute if score storm data matches 1 run kill @e[type=gvlcc:freeze,scores={temp=35..}]
execute if score storm data matches 2 run kill @e[type=gvlcc:freeze,scores={temp=70..}]

kill @e[type=gvlcc:propice]

