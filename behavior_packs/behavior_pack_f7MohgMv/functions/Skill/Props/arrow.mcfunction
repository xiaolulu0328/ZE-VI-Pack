execute as @e[type=arrow] at @s run particle minecraft:sonic_explosion ~~0.1~
scoreboard objectives add Edisarm dummy
execute as @e[type=gvlcc:soundexplode] at @s run scoreboard players reset @a temp
execute as @e[type=gvlcc:soundexplode] at @s run scoreboard players set @a[scores={player=1},r=7] temp 1
execute as @e[type=gvlcc:soundexplode] at @s run scoreboard players set @a[scores={player=1},r=7] Edisarm 7
execute as @e[type=gvlcc:soundexplode] at @s run effect @a[scores={player=1},r=7] slowness 7 2
execute as @e[type=gvlcc:soundexplode] at @s run effect @a[scores={player=1},r=7] nausea 7 2

execute as @e[type=gvlcc:soundexplode] at @s as @p[scores={temp=1}] at @s run title @a[scores={cd=460..,zombie=-2}] subtitle §9▷ §d技能命中：§b@a[scores={temp=1}] §9◁
execute as @e[type=gvlcc:soundexplode] at @s as @p[scores={temp=1}] at @s run title @a[scores={cd=460..,zombie=-2}] title §f
execute as @e[type=gvlcc:soundexplode] at @s run particle minecraft:knockback_roar_particle ~~1~
execute as @e[type=gvlcc:soundexplode] at @s as @a[scores={temp=1}] at @s run particle minecraft:soul_particle ~~2~

execute as @e[type=gvlcc:soundexplode] at @s as @a[scores={temp=1}] at @s run scoreboard players add @e[type=gvlcc:soundexplode] tempb 1

execute as @e[type=gvlcc:soundexplode,scores={tempb=1..}] at @s run effect @a[scores={cd=860..,zombie=-2}] regeneration 1 3 true
execute as @e[type=gvlcc:soundexplode,scores={tempb=2..}] at @s run effect @a[scores={cd=860..,zombie=-2}] regeneration 1 3 true
execute as @e[type=gvlcc:soundexplode,scores={tempb=3..}] at @s run effect @a[scores={cd=860..,zombie=-2}] regeneration 2 4 true
execute as @e[type=gvlcc:soundexplode,scores={tempb=4..}] at @s run effect @a[scores={cd=860..,zombie=-2}] regeneration 2 4 true
execute as @e[type=gvlcc:soundexplode,scores={tempb=5..}] at @s run effect @a[scores={cd=860..,zombie=-2}] regeneration 3 5 true

execute as @e[type=gvlcc:soundexplode,scores={tempb=1..}] at @s run scoreboard players set @a[scores={cd=460..,zombie=-2}] cd 750
execute as @e[type=gvlcc:soundexplode,scores={tempb=2..}] at @s run scoreboard players set @a[scores={cd=460..,zombie=-2}] cd 800
execute as @e[type=gvlcc:soundexplode,scores={tempb=3..}] at @s run scoreboard players set @a[scores={cd=460..,zombie=-2}] cd 850
execute as @e[type=gvlcc:soundexplode,scores={tempb=4..}] at @s run scoreboard players set @a[scores={cd=460..,zombie=-2}] cd 900
execute as @e[type=gvlcc:soundexplode,scores={tempb=5..}] at @s run scoreboard players set @a[scores={cd=460..,zombie=-2}] cd 1000

execute as @e[type=gvlcc:soundexplode] at @s as @a[scores={temp=1}] at @s run particle minecraft:soul_particle ~~2~
execute as @e[type=gvlcc:soundexplode] at @s run title @a[scores={temp=1}] actionbar §c受到监守者的音爆技能影响，暂时无法使用道具

kill @e[type=gvlcc:soundexplode]