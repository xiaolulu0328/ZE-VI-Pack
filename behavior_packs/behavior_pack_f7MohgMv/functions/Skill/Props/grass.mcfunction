execute as @e[type=wind_charge_projectile] at @s run particle minecraft:villager_happy ~ ~ ~

scoreboard players add @e[type=wind_charge_projectile] tempc 1

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s run clear @a[scores={player=1,skill=6}] wind_charge
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s run clear @a[scores={player=1,skill=6}] splash_potion
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s run clear @a[scores={player=1,skill=6}] barrier
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6}] at @s run scoreboard players add @s skilldata 1

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=1}] at @s run scoreboard players set @s cd 800
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=1}] at @s run title @a[scores={skill=6}] actionbar §2草-草球§a释放成功，冷却40秒后可再次使用

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=2}] at @s run scoreboard players set @s cd 900
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=2}] at @s run title @a[scores={skill=6}] actionbar §2草-草球§a释放成功，冷却45秒后可再次使用

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=3}] at @s run scoreboard players set @s cd 1000
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=3}] at @s run title @a[scores={skill=6}] actionbar §2草-草球§a释放成功，冷却50秒后可再次使用

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=4}] at @s run scoreboard players set @s cd 1100
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=4}] at @s run title @a[scores={skill=6}] actionbar §2草-草球§a释放成功，冷却55秒后可再次使用

execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=5..}] at @s run scoreboard players set @s cd 1200
execute as @e[type=wind_charge_projectile,scores={tempc=1}] at @s as @a[scores={player=1,skill=6,skilldata=5..}] at @s run title @a[scores={skill=6}] actionbar §2草-草球§a释放成功，冷却60秒后可再次使用

execute as @e[type=gvlcc:grass] at @s run summon armor_stand grass ~ ~300.5 ~
execute as @e[type=gvlcc:grass] at @s run playsound mob.zombie.remedy @a ~ ~ ~
execute as @e[type=gvlcc:grass] at @s run particle minecraft:knockback_roar_particle ~~1~

kill  @e[type=gvlcc:grass]

execute as @e[name=grass] at @s run tp ~ ~ ~

execute as @e[name=grass] at @s run tp @s ^^^ facing ^0.75^^9

execute as @e[name=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^3
execute as @e[name=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^-3
execute as @e[name=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^3 ^ ^
execute as @e[name=grass] at @s positioned ~~-300~ run particle minecraft:villager_happy ^-3 ^ ^

execute as @e[name=grass] at @s positioned ~~-300~ run effect @a[scores={player=1},r=3] slowness 0 255
execute as @e[name=grass] at @s positioned ~~-300~ run effect @a[scores={player=1},r=5] blindness 0 255
execute as @e[name=grass] at @s positioned ~~-300~ run effect @a[scores={player=1},r=5] speed 7 2

execute as @e[name=grass] at @s positioned ~~-300~ run scoreboard players set @a[scores={player=1},r=3] disarm 0
execute as @e[name=grass] at @s positioned ~~-300~ run scoreboard players set @a[scores={player=1},r=3] Edisarm 0

scoreboard players add @e[name=grass] tempc 1
kill @e[name=grass,scores={tempc=120}]