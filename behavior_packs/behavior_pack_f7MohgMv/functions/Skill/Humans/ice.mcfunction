scoreboard players set @s cd 1000
execute if score storm data matches 0 as @a[scores={player=1,skill=1}] at @s run scoreboard players set @s cd 1000
execute if score storm data matches 1 as @a[scores={player=1,skill=1}] at @s run scoreboard players set @s cd 1200
execute if score storm data matches 2 as @a[scores={player=1,skill=1}] at @s run scoreboard players set @s cd 900

execute as @a[tag=!grass,scores={skill=1},rym=-45.01,ry=45] at @s run fill ~-3~~3 ~3~5~3 stained_glass 3 keep
execute as @a[tag=!grass,scores={skill=1},rym=45.01,ry=135] at @s run fill ~-3~~-3 ~-3~5~3 stained_glass 3 keep
execute as @a[tag=!grass,scores={skill=1},ry=-135] at @s run fill ~3~~-3 ~-3~5~-3 stained_glass 3 keep
execute as @a[tag=!grass,scores={skill=1},rym=135.01] at @s run fill ~3~~-3 ~-3~5~-3 stained_glass 3 keep
execute as @a[tag=!grass,scores={skill=1},rym=-135.01,ry=-45] at @s run fill ~3~~-3 ~3~5~3 stained_glass 3 keep

execute as @a[tag=grass,scores={skill=1},rym=-45.01,ry=45] at @s run fill ~-5~~5 ~5~8~5 stained_glass 13 keep
execute as @a[tag=grass,scores={skill=1},rym=45.01,ry=135] at @s run fill ~-5~~-5 ~-5~8~5 stained_glass 13 keep
execute as @a[tag=grass,scores={skill=1},ry=-135] at @s run fill ~5~~-5 ~-5~8~-5 stained_glass 13 keep
execute as @a[tag=grass,scores={skill=1},rym=135.01] at @s run fill ~5~~-5 ~-5~8~-5 stained_glass 13 keep
execute as @a[tag=grass,scores={skill=1},rym=-135.01,ry=-45] at @s run fill ~5~~-5 ~5~8~5 stained_glass 13 keep

execute as @a[tag=!grass,scores={skill=1},rym=-45.01,ry=45] at @s positioned ~~300~ run summon gvlcc:ice ~~~3 0 0
execute as @a[tag=!grass,scores={skill=1},rym=45.01,ry=135] at @s positioned ~~300~ run summon gvlcc:ice ~-3~~ 0 0
execute as @a[tag=!grass,scores={skill=1},ry=-135] at @s positioned ~~300~ run summon gvlcc:ice ~~~-3 0 0
execute as @a[tag=!grass,scores={skill=1},rym=135.01] at @s positioned ~~300~ run summon gvlcc:ice ~~~-3 0 0
execute as @a[tag=!grass,scores={skill=1},rym=-135.01,ry=-45] at @s positioned ~~300~ run summon gvlcc:ice ~3~~ 0 0

execute as @a[tag=grass,scores={skill=1},rym=-45.01,ry=45] at @s positioned ~~300~ run summon gvlcc:ice ~~~5 0 0
execute as @a[tag=grass,scores={skill=1},rym=45.01,ry=135] at @s positioned ~~300~ run summon gvlcc:ice ~-5~~ 0 0
execute as @a[tag=grass,scores={skill=1},ry=-135] at @s positioned ~~300~ run summon gvlcc:ice ~~~-5 0 0
execute as @a[tag=grass,scores={skill=1},rym=135.01] at @s positioned ~~300~ run summon gvlcc:ice ~~~-5 0 0
execute as @a[tag=grass,scores={skill=1},rym=-135.01,ry=-45] at @s positioned ~~300~ run summon gvlcc:ice ~5~~ 0 0

execute as @a[tag=grass,scores={skill=1}] at @s positioned ~~300~ run tag @e[type=gvlcc:ice] add grass
tag @s remove grass
tag @s remove grass

execute if score storm data matches 0 run title @a[scores={skill=1}] actionbar §b冰§a释放成功，冷却50秒后可再次使用
execute if score storm data matches 1 run title @a[scores={skill=1}] actionbar §b冰§a释放成功，冷却60秒后可再次使用
execute if score storm data matches 2 run title @a[scores={skill=1}] actionbar §b冰§a释放成功，冷却45秒后可再次使用