#粒子特效
execute as @e[name=fire] at @s run tp @s ^^^ facing ^0.75^^6
execute as @e[name=fire] at @s positioned ~~-300~ run particle minecraft:mobflame_single ^ ^ ^10
execute as @e[name=fire] at @s positioned ~~-300~ run particle minecraft:mobflame_single ^ ^ ^-10
execute as @e[name=fire] at @s positioned ~~-300~ run particle minecraft:mobflame_single ^10 ^ ^
execute as @e[name=fire] at @s positioned ~~-300~ run particle minecraft:mobflame_single ^-10 ^ ^

#僵尸效果
execute as @e[name=fire] at @s positioned ~~-300~ run effect @a[r=12,scores={player=2}] slowness 1 3 true
execute as @e[name=fire] at @s positioned ~~-300~ as @a[r=12,scores={player=2}] run particle minecraft:mobflame_single ~~~

#人类效果
execute as @e[name=fire] at @s positioned ~~-300~ run effect @a[r=12,scores={player=1}] speed 1 0 true

#时间
execute as @e[name=fire] at @s positioned ~~-300~ run scoreboard players add @s fire 1
execute if score storm date matches 0 as @e[name=fire,tag=grass,scores={fire=200..}] at @s positioned ~~-300~ run effect @a[r=30,scores={player=1}] resistance 1 254 true
execute if score storm date matches 1 as @e[name=fire,tag=grass,scores={fire=140..}] at @s positioned ~~-300~ run effect @a[r=30,scores={player=1}] resistance 1 254 true
execute if score storm date matches 2 as @e[name=fire,tag=grass,scores={fire=300..}] at @s positioned ~~-300~ run effect @a[r=30,scores={player=1}] resistance 1 254 true

execute if score storm date matches 0 as @e[name=fire,tag=grass,scores={fire=200..}] at @s positioned ~~-300~ run summon gvlcc:firee ~ ~ ~
execute if score storm date matches 1 as @e[name=fire,tag=grass,scores={fire=140..}] at @s positioned ~~-300~ run summon gvlcc:firee ~ ~ ~
execute if score storm date matches 2 as @e[name=fire,tag=grass,scores={fire=300..}] at @s positioned ~~-300~ run summon gvlcc:firee ~ ~ ~

execute if score storm date matches 0 as @e[name=fire,tag=grass,scores={fire=200..}] at @s run summon armor_stand grasss
execute if score storm date matches 1 as @e[name=fire,tag=grass,scores={fire=140..}] at @s run summon armor_stand grasss
execute if score storm date matches 2 as @e[name=fire,tag=grass,scores={fire=300..}] at @s run summon armor_stand grasss

execute if score storm date matches 0 as @e[name=fire,scores={fire=200..}] run kill @s
execute if score storm date matches 1 as @e[name=fire,scores={fire=140..}] run kill @s
execute if score storm date matches 2 as @e[name=fire,scores={fire=300..}] run kill @s

#草加强
execute as @e[name=grasss] at @s run tp ~ ~ ~

execute as @e[name=grasss] at @s run tp @s ^^^ facing ^0.75^^6
execute as @e[name=grasss] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^6
execute as @e[name=grasss] at @s positioned ~~-300~ run particle minecraft:villager_happy ^ ^ ^-6
execute as @e[name=grasss] at @s positioned ~~-300~ run particle minecraft:villager_happy ^6 ^ ^
execute as @e[name=grasss] at @s positioned ~~-300~ run particle minecraft:villager_happy ^-6 ^ ^

execute as @e[name=grasss] at @s positioned ~~-300~ run effect @a[scores={player=1},r=6] slowness 0 255
execute as @e[name=grasss] at @s positioned ~~-300~ run effect @a[scores={player=1},r=6] blindness 0 255
execute as @e[name=grasss] at @s positioned ~~-300~ run effect @a[scores={player=1},r=6] speed 7 2
execute as @e[name=grasss] at @s positioned ~~-300~ run scoreboard players set @a[scores={player=1},r=6] disarm 0
execute as @e[name=grasss] at @s positioned ~~-300~ run scoreboard players set @a[scores={player=1},r=6] Edisarm 0

scoreboard players add @e[name=grasss] tempc 1
kill @e[name=grasss,scores={tempc=40}]