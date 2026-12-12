#弓赋予
#give @a bow
#replaceitem entity @a slot.inventory 26 arrow 10

#DDA启用 初始道具分配
scoreboard players add DDArank date 0

execute if score DDArank date matches 8.. run scoreboard players set DDArank date 8

execute if score DDArank date matches 0.. run scoreboard players set DDArank date 0

execute if score DDArank date matches 0 run give @a ender_pearl 5
execute if score DDArank date matches 0 run give @a snowball 3
execute if score DDArank date matches 0 run give @a gvlcc:adrenaline 6
execute if score DDArank date matches 0 run give @a egg 4

execute if score DDArank date matches 1 run give @a ender_pearl 4
execute if score DDArank date matches 1 run give @a snowball 3
execute if score DDArank date matches 1 run give @a gvlcc:adrenaline 5
execute if score DDArank date matches 1 run give @a egg 3

execute if score DDArank date matches 2 run give @a ender_pearl 3
execute if score DDArank date matches 2 run give @a snowball 2
execute if score DDArank date matches 2 run give @a gvlcc:adrenaline 4
execute if score DDArank date matches 2 run give @a egg 2

execute if score DDArank date matches 3 run give @a ender_pearl 2
execute if score DDArank date matches 3 run give @a snowball 2
execute if score DDArank date matches 3 run give @a gvlcc:adrenaline 3
execute if score DDArank date matches 3 run give @a egg 2

execute if score DDArank date matches 4 run give @a ender_pearl 2
execute if score DDArank date matches 4 run give @a snowball 1
execute if score DDArank date matches 4 run give @a gvlcc:adrenaline 2
execute if score DDArank date matches 4 run give @a egg 2

execute if score DDArank date matches 5 run give @a ender_pearl 1
execute if score DDArank date matches 5 run give @a snowball 1
execute if score DDArank date matches 5 run give @a gvlcc:adrenaline 1
execute if score DDArank date matches 5 run give @a egg 2

execute if score DDArank date matches 6 run give @a ender_pearl 1
execute if score DDArank date matches 6 run give @a snowball 1
execute if score DDArank date matches 6 run give @a gvlcc:adrenaline 1
execute if score DDArank date matches 6 run give @a egg 1

execute if score DDArank date matches 7 run give @a ender_pearl 1
execute if score DDArank date matches 7 run give @a snowball 1
execute if score DDArank date matches 7 run give @a gvlcc:adrenaline 0
execute if score DDArank date matches 7 run give @a egg 1

gamerule keepinventory true

#PLAYER SCORE