execute as @e[type=thrown_trident] at @s run particle minecraft:blue_flame_particle ~~0.1~

execute as @e[type=gvlcc:trident] at @s run scoreboard players reset @a temp
execute as @e[type=gvlcc:trident] at @s run scoreboard players set @a[scores={player=1},r=6] temp 1
execute as @e[type=gvlcc:trident] at @s run scoreboard players set @a[scores={player=1},r=6] disarm 2
execute as @e[type=gvlcc:trident] at @s as @p[scores={temp=1}] at @s run title @a[scores={cd=460..,zombie=3}] subtitle §9▷ §d技能命中：§b@a[scores={temp=1}] §9◁
execute as @e[type=gvlcc:trident] at @s as @p[scores={temp=1}] at @s run title @a[scores={cd=460..,zombie=3}] title §f

execute as @e[type=gvlcc:trident] at @s run particle minecraft:knockback_roar_particle ~~1~
execute as @e[type=gvlcc:trident] at @s as @a[scores={temp=1}] at @s run particle minecraft:soul_particle ~~2~
execute as @e[type=gvlcc:trident] at @s as @a[scores={temp=1}] at @s run scoreboard players add @e[type=gvlcc:trident] tempb 1

execute as @e[type=gvlcc:trident,scores={tempb=1..}] at @s run effect @a[scores={cd=460..,zombie=3}] speed 3 1
execute as @e[type=gvlcc:trident,scores={tempb=2..}] at @s run effect @a[scores={cd=460..,zombie=3}] speed 4 1
execute as @e[type=gvlcc:trident,scores={tempb=3..}] at @s run effect @a[scores={cd=460..,zombie=3}] speed 6 1
execute as @e[type=gvlcc:trident,scores={tempb=1..}] at @s run effect @a[scores={cd=460..,zombie=3}] regeneration 1 4 true
execute as @e[type=gvlcc:trident,scores={tempb=2..}] at @s run effect @a[scores={cd=460..,zombie=3}] regeneration 2 4 true

execute as @e[type=gvlcc:trident] at @s run clear @a[scores={temp=1}] experience_bottle
execute as @e[type=gvlcc:trident] at @s run replaceitem entity @a[scores={temp=1}] slot.hotbar 0 fireball
execute as @e[type=gvlcc:trident] at @s as @a[scores={temp=1}] at @s run particle minecraft:soul_particle ~~2~
execute as @e[type=gvlcc:trident] at @s run title @a[scores={temp=1}] actionbar §c受到僵尸的缴械技能影响，暂时无法使用主武器

kill @e[type=gvlcc:trident]