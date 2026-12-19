function MapSelect/seven
function Mechanism/doortime
execute if score chapter data matches 1 run function MapSelect/chapter1/seven
execute if score chapter data matches 2 run function MapSelect/chapter2/seven
# execute if score chapter data matches 3 run function MapSelect/chapter3/seven
# execute if score chapter data matches 4 run function MapSelect/chapter4/seven
# execute if score chapter data matches 5 run function MapSelect/chapter5/seven
# execute if score chapter data matches 6 run function MapSelect/chapter6/seven
# execute if score chapter data matches 7 run function MapSelect/chapter7/seven

#玩家中途加入游戏 清除数据
scoreboard players reset @a temp

execute as @a run scoreboard players operation @s temp = @s player

scoreboard players reset * player

execute as @a run scoreboard players operation @s player = @s temp

scoreboard players add @a player 0

clearspawnpoint @a[scores={player=0}]

kill @a[scores={player=0}]

#存活人类显示
scoreboard players set §d存活人类 show 0

execute as @e[type=player,scores={player=1}] run scoreboard players add §d存活人类 show 1
scoreboard players set §2僵尸人数 show 0

execute as @e[type=player,scores={player=2}] run scoreboard players add §2僵尸人数 show 1

execute if score §d存活人类 show matches 0 if score GAME data matches 1 run function GameFlow/ZWin

#每秒技能处理
#冰墙
scoreboard players add storm data 0
scoreboard players add @e[type=gvlcc:ice] tempb 1
execute if score storm data matches 0 at @e[tag=!grass,type=gvlcc:ice,scores={tempb=11..}] run fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass
execute if score storm data matches 0 as @e[tag=!grass,type=gvlcc:ice,scores={tempb=11..}] run kill
execute if score storm data matches 1 at @e[tag=!grass,type=gvlcc:ice,scores={tempb=8..}] run fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass
execute if score storm data matches 1 as @e[tag=!grass,type=gvlcc:ice,scores={tempb=8..}] run kill
execute if score storm data matches 2 at @e[tag=!grass,type=gvlcc:ice,scores={tempb=16..}] run fill ~3~-300~3 ~-3~-295~-3 air replace light_blue_stained_glass
execute if score storm data matches 2 as @e[tag=!grass,type=gvlcc:ice,scores={tempb=16..}] run kill

execute if score storm data matches 0 at @e[tag=grass,type=gvlcc:ice,scores={tempb=16..}] run fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass
execute if score storm data matches 0 as @e[tag=grass,type=gvlcc:ice,scores={tempb=16..}] run kill
execute if score storm data matches 1 at @e[tag=grass,type=gvlcc:ice,scores={tempb=13..}] run fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass
execute if score storm data matches 1 as @e[tag=grass,type=gvlcc:ice,scores={tempb=13..}] run kill
execute if score storm data matches 2 at @e[tag=grass,type=gvlcc:ice,scores={tempb=21..}] run fill ~5~-300~5 ~-5~-292~-5 air replace green_stained_glass
execute if score storm data matches 2 as @e[tag=grass,type=gvlcc:ice,scores={tempb=21..}] run kill

#火伤害
execute at @e[name=fire] positioned ~~-300~ as @a[r=12,scores={player=2}] run damage @s 9 override entity @s

execute at @e[type=gvlcc:ice] positioned ~~-300~ as @a[r=5,rx=-88,scores={player=1,skill=!1}] run tp @p[scores={player=1,skill=1}]
execute as @p[scores={player=1,skill=1}] as @e[type=gvlcc:ice] positioned ~~-300~ run title @a[r=5,scores={player=1,skill=!1}] actionbar §b处于冰神器冰墙范围 将视角抬至最高可传送至冰神器持有者位置

#效果赋予
effect @a saturation 60 255 true
effect @a[scores={player=1}] instant_health 20 10 true
effect @e[type=sheep] instant_health 20 255 true
effect @a[scores={player=3}] instant_health 20 10 true
effect @a[scores={player=2}] strength 20 5 true

#经验瓶武器赋予
scoreboard objectives add Edisarm dummy
replaceitem entity @a[scores={player=1}] slot.hotbar 0 experience_bottle 64
replaceitem entity @a[scores={player=1,disarm=1..}] slot.hotbar 0 fireball
title @a[scores={player=1,disarm=1..}] actionbar §c受到僵尸的缴械技能影响，暂时无法使用主武器
scoreboard players add @a[scores={player=1,disarm=1..}] disarm -1
title @a[scores={player=1,Edisarm=1..}] actionbar §c受到监守者的音爆技能影响，暂时无法使用道具
scoreboard players add @a[scores={player=1,Edisarm=1..}] Edisarm -1
replaceitem entity @a[scores={zombie=-2}] slot.inventory 26 arrow 3 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
function Skill/Props/Edisarm

#弓箭 已移除
kill @e[type=arrow,scores={temp=1}]
scoreboard players set @e[type=arrow] temp 1

#伙伴背包
clear @a[scores={player=2}] experience_bottle
clear @a[scores={player=2}] snowball
clear @a[scores={player=2}] egg
clear @a[scores={player=2}] ender_pearl
clear @a[scores={player=2}] gvlcc:adrenaline

#皮肤显示
replaceitem entity @a[scores={player=2,zombie=1}] slot.armor.head 0 gvlcc:a1
replaceitem entity @a[scores={player=2,zombie=1}] slot.armor.chest 0 gvlcc:a2
replaceitem entity @a[scores={player=2,zombie=1}] slot.armor.legs 0 gvlcc:a3
replaceitem entity @a[scores={player=2,zombie=1}] slot.armor.feet 0 gvlcc:a4

replaceitem entity @a[scores={player=2,zombie=2}] slot.armor.head 0 gvlcc:b1
replaceitem entity @a[scores={player=2,zombie=2}] slot.armor.chest 0 gvlcc:b2
replaceitem entity @a[scores={player=2,zombie=2}] slot.armor.legs 0 gvlcc:b3
replaceitem entity @a[scores={player=2,zombie=2}] slot.armor.feet 0 gvlcc:b4

replaceitem entity @a[scores={player=2,zombie=3}] slot.armor.head 0 gvlcc:c1
replaceitem entity @a[scores={player=2,zombie=3}] slot.armor.chest 0 gvlcc:c2
replaceitem entity @a[scores={player=2,zombie=3}] slot.armor.legs 0 gvlcc:c3
replaceitem entity @a[scores={player=2,zombie=3}] slot.armor.feet 0 gvlcc:c4

replaceitem entity @a[scores={player=2,zombie=4,creeper=1}] slot.armor.head 0 gvlcc:d1
replaceitem entity @a[scores={player=2,zombie=4,creeper=1}] slot.armor.chest 0 gvlcc:d2
replaceitem entity @a[scores={player=2,zombie=4,creeper=0,cd=-1..439}] slot.armor.head 0 gvlcc:d1
replaceitem entity @a[scores={player=2,zombie=4,creeper=0,cd=-1..439}] slot.armor.chest 0 gvlcc:d2
replaceitem entity @a[scores={player=2,zombie=4,creeper=2,cd=440..499}] slot.armor.head 0 gvlcc:d1
replaceitem entity @a[scores={player=2,zombie=4,creeper=2,cd=440..499}] slot.armor.chest 0 gvlcc:d2
replaceitem entity @a[scores={player=2,zombie=4,creeper=2,cd=-1..439}] slot.armor.head 0 gvlcc:d5
replaceitem entity @a[scores={player=2,zombie=4,creeper=2,cd=-1..439}] slot.armor.chest 0 gvlcc:d6
replaceitem entity @a[scores={player=2,zombie=4,creeper=0,cd=440..499}] slot.armor.head 0 gvlcc:d5
replaceitem entity @a[scores={player=2,zombie=4,creeper=0,cd=440..499}] slot.armor.chest 0 gvlcc:d6
replaceitem entity @a[scores={player=2,zombie=4}] slot.armor.legs 0 gvlcc:d3
replaceitem entity @a[scores={player=2,zombie=4}] slot.armor.feet 0 gvlcc:d4

replaceitem entity @a[scores={player=2,zombie=5}] slot.armor.head 0 gvlcc:g1
replaceitem entity @a[scores={player=2,zombie=5}] slot.armor.chest 0 gvlcc:g2
replaceitem entity @a[scores={player=2,zombie=5}] slot.armor.legs 0 gvlcc:g3
replaceitem entity @a[scores={player=2,zombie=5}] slot.armor.feet 0 gvlcc:g4

replaceitem entity @a[scores={player=2,zombie=6}] slot.armor.head 0 gvlcc:h1
replaceitem entity @a[scores={player=2,zombie=6}] slot.armor.chest 0 gvlcc:h2
replaceitem entity @a[scores={player=2,zombie=6}] slot.armor.legs 0 gvlcc:h3
replaceitem entity @a[scores={player=2,zombie=6}] slot.armor.feet 0 gvlcc:h4

replaceitem entity @a[scores={player=2,zombie=-1}] slot.armor.head 0 gvlcc:e1
replaceitem entity @a[scores={player=2,zombie=-1}] slot.armor.chest 0 gvlcc:e2
replaceitem entity @a[scores={player=2,zombie=-1}] slot.armor.legs 0 gvlcc:e3
replaceitem entity @a[scores={player=2,zombie=-1}] slot.armor.feet 0 gvlcc:e4

replaceitem entity @a[scores={player=2,zombie=-2}] slot.armor.head 0 gvlcc:f1
replaceitem entity @a[scores={player=2,zombie=-2}] slot.armor.chest 0 gvlcc:f2
replaceitem entity @a[scores={player=2,zombie=-2}] slot.armor.legs 0 gvlcc:f3
replaceitem entity @a[scores={player=2,zombie=-2}] slot.armor.feet 0 gvlcc:f4

tickingarea add circle -50 1 -179 4 debug_a

tickingarea add circle 0 0 0 4 debug_b

tickingarea add circle -1034 177 482 4 debug_c
