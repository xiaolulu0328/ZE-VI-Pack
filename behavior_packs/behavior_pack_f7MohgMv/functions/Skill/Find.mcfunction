execute as @s[scores={player=1,skill=1}] at @s run function Skill/Humans/ice
execute as @s[scores={player=1,skill=2}] at @s run function Skill/Humans/water
execute as @s[scores={player=1,skill=4}] at @s run function Skill/Humans/wind/wind
execute as @s[scores={player=1,skill=5}] at @s run function Skill/Humans/fire/fire
execute as @s[scores={player=1,skill=6}] at @s run function Skill/Humans/grass/grass
execute as @s[scores={player=1,skill=7}] at @s run function Skill/Humans/feather/feather

execute as @s[scores={player=2,zombie=1}] at @s run function Skill/Zombies/zombie
execute as @s[scores={player=2,zombie=2}] at @s run function Skill/Zombies/husk
execute as @s[scores={player=2,zombie=4}] at @s run function Skill/Zombies/creeper
execute as @s[scores={player=2,zombie=5}] at @s run function Skill/Zombies/witch/witch

execute as @s[scores={player=2,zombie=-1}] at @s run function Skill/Zombies/wither/wither

clear @s splash_potion