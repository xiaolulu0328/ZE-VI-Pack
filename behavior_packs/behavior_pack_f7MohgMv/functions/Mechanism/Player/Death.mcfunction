scoreboard players add @a player 0

scoreboard players add @a death 0

scoreboard players set @a[scores={death=!2}] death 0

scoreboard players set @e[type=player,scores={death=2}] death 1

scoreboard players set @e[type=player,scores={death=0}] death 4

execute at @e[type=lightning_bolt] as @a[r=4,scores={player=2,death=0}] run say 因 §e雷霆 §e落下§c无处可逃

execute as @a[scores={player=!3,death=0}] at @s run function Mechanism/Player/Revive

#僵尸属性
execute as @a[scores={player=!3,death=1}] run function Mechanism/sub/attribute

execute as @a[scores={player=!3,death=1}] run effect @s instant_health 1 10 true

scoreboard players set @e[type=player,scores={death=!3}] death 3

scoreboard players set @a[scores={death=0}] death 2