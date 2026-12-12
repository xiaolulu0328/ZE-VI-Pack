#僵尸武器攻击范围
effect @a[scores={player=1..2}] weakness 20 255 true
execute as @a[scores={player=1}] at @s run effect @a[scores={player=2},r=3.5] weakness 0 0 true
execute as @a[scores={player=2}] at @s run effect @a[scores={player=1},r=5] weakness 0 0 true
execute as @e[tag=NPC] at @s run effect @a[scores={player=2},r=3.5] weakness 0 0 true
effect @a[scores={player=2,disarm=1..}] weakness 20 255 true
effect @a[scores={player=2,freeze=1..}] weakness 20 255 true
scoreboard players add @a[scores={player=2,disarm=1..}] disarm -1