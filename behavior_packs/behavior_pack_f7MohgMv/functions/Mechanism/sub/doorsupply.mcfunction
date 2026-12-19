#DDA启用 道具分配
scoreboard players add DDArank data 0

execute if score DDArank data matches 8.. run scoreboard players set DDArank data 8

execute if score DDArank data matches 0.. run scoreboard players set DDArank data 0

#道具给予
#hard
execute if score DDArank data matches ..5 run give @r[scores={player=1}] snowball
#normal
execute if score DDArank data matches ..3 run give @r[scores={player=1}] ender_pearl
execute if score DDArank data matches ..3 run give @r[scores={player=1}] snowball
#easy
execute if score DDArank data matches ..1 run give @r[scores={player=1}] snowball
execute if score DDArank data matches ..1 run give @r[scores={player=1}] ender_pearl
execute if score DDArank data matches ..1 run give @r[scores={player=1}] ender_pearl
#baka

#系数分配
execute if score grenade mapargs matches 1.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 2.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 3.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 4.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 5.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 6.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 7.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 8.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 9.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 10.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 11.. run give @r[scores={player=1}] ender_pearl
execute if score grenade mapargs matches 12.. run give @r[scores={player=1}] ender_pearl

execute if score ice mapargs matches 1.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 2.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 3.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 4.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 5.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 6.. run give @r[scores={player=1}] snowball
execute if score ice mapargs matches 7.. run give @r[scores={player=1}] snowball

execute if score fire mapargs matches 1.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 2.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 3.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 4.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 5.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 6.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 7.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 8.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 9.. run give @r[scores={player=1}] egg
execute if score fire mapargs matches 10.. run give @r[scores={player=1}] egg