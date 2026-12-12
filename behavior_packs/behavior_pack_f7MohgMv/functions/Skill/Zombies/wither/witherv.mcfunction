execute as @a[scores={zombie=-1}] at @s positioned ~~300~ run tp @e[tag=barrier,c=9] ~~~

execute as @e[tag=barrier] at @s positioned ~~-298.5~ run particle minecraft:blue_flame_particle ^ ^ ^1.6

execute as @e[tag=barrier] at @s run tp ~~~ ~4.5~9
execute as @e[tag=barrier,rxm=89] at @s run tp ~~~ ~ -90
#clear zombie5 slow
effect @a[scores={zombie=-1,duration=0..}] slowness 0 0 true
#
scoreboard players add @e[tag=barrier] tempb 1
kill @e[tag=barrier,scores={tempb=80}]
#