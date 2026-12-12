tag @e[type=husk] add NPC

replaceitem entity @e[type=husk] slot.weapon.mainhand 0 diamond_sword
effect @e[type=husk] weakness 114514 255 true
execute as @e[type=husk] at @s run tag @p[r=2,scores={player=1}] add npc
execute as @e[type=husk] at @s run kill @p[r=2,scores={player=1}]