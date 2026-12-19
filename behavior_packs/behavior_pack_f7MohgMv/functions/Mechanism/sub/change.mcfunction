#击杀特效

#清除背包
clear @s
xp -9999l @s
#抽刀
function Mechanism/sub/knives
#僵尸类型
function Mechanism/sub/zombies
#END
scoreboard players set @s[scores={zombie=4}] creeper 0
scoreboard players set @s player 2

#神器掉落
execute if score skilldrop data matches 1 as @a[scores={skill=1..6,player=!3,death=0}] run function Mechanism/sub/skilldrop

execute as @s[scores={skill=5}] run tag @a remove fire
scoreboard players set @s skill 0
