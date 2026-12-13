#冷却时间流动
xp -1l @a[scores={cd=0..,player=2}]
scoreboard players add @a[scores={cd=0..}] cd -1
scoreboard players add @a[scores={duration=0..}] duration -1

#检索技能
replaceitem entity @a[scores={cd=-1,skill=1..,player=1}] slot.hotbar 8 keep diamond 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
execute as @a[hasitem={item=splash_potion,location=slot.weapon.mainhand,data=16}] at @s run function Skill/Find
execute as @a[hasitem={item=splash_potion,location=slot.weapon.mainhand,data=18}] at @s run function Skill/Find
execute as @a[hasitem={item=splash_potion,location=slot.weapon.mainhand,data=11}] at @s run function Skill/Find
execute as @a[hasitem={item=splash_potion,location=slot.weapon.mainhand,data=8}] at @s run function Skill/Find
execute as @a[hasitem={item=splash_potion,location=slot.weapon.mainhand,data=30}] at @s run function Skill/Find
execute as @a[hasitem={item=diamond,location=slot.hotbar,slot=8}] at @s run function Skill/Find
clear @a diamond
kill @e[type=splash_potion]

execute as @e[type=lingering_potion] at @s as @p[scores={player=1,skill=3}] at @s run function Skill/Humans/blackhole
execute as @e[type=thrown_trident] at @s as @p[scores={player=2,zombie=3}] at @s run function Skill/Zombies/drowned
execute as @e[type=arrow] at @s as @p[scores={player=2,zombie=-2}] at @s run function Skill/Zombies/warden

#僵尸技能恢复
replaceitem entity @a[scores={cd=0,zombie=1}] slot.hotbar 8 splash_potion 1 16 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=0,zombie=2}] slot.hotbar 8 splash_potion 1 18 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=0,zombie=3}] slot.hotbar 8 trident 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=0,zombie=4}] slot.hotbar 8 splash_potion 1 11 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=0,zombie=5}] slot.hotbar 8 splash_potion 1 30 {"minecraft:item_lock":{"mode":"lock_in_slot"}}

replaceitem entity @a[scores={cd=0,zombie=-1}] slot.hotbar 8 splash_potion 1 8 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=0,zombie=-2}] slot.hotbar 8 bow 1 1000 {"minecraft:item_lock":{"mode":"lock_in_slot"}}

#人类神器恢复
replaceitem entity @a[scores={cd=1,skill=1,player=1}] slot.hotbar 8 splash_potion 1 5 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=2,player=1}] slot.hotbar 8 splash_potion 1 20 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=3,player=1}] slot.hotbar 8 lingering_potion 1 12 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=4,player=1}] slot.hotbar 8 splash_potion 1 22 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=5,player=1}] slot.hotbar 8 splash_potion 1 33 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=6,player=1}] slot.hotbar 7 wind_charge 1 27 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={cd=1,skill=7,player=1}] slot.hotbar 8 splash_potion 1 41 {"minecraft:item_lock":{"mode":"lock_in_slot"}}

scoreboard players set @a[scores={player=1,skill=6}] temp 0
execute as @a[scores={player=1,skill=1..,skill=!6}] at @s run scoreboard players set @a[r=7,scores={player=1,skill=6}] temp 1
replaceitem entity @a[scores={temp=0,cd=..1,skill=6,player=1}] slot.hotbar 8 barrier 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @a[scores={temp=1,cd=..1,skill=6,player=1}] slot.hotbar 8 splash_potion 1 27 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
execute as @a[scores={cd=0,skill=3,player=1}] at @s run function Skill/blackhole


#粒子特效
execute at @a[scores={cd=380..500,zombie=1}] run particle minecraft:rising_border_dust_particle ~~~
execute at @a[scores={cd=441..500,zombie=4}] positioned ~~2~ run particle minecraft:dragon_destroy_block ~~~

#苦力怕字幕
execute as @a[scores={cd=0,zombie=4,creeper=2}] run title @s title §d高压苦力怕
execute as @a[scores={cd=0,zombie=4,creeper=2}] run title @s subtitle §f技能 -> 高爆
execute as @a[scores={cd=0,zombie=4,creeper=0}] run title @s title §a苦力怕
execute as @a[scores={cd=0,zombie=4,creeper=0}] run title @s subtitle §f技能 -> 自爆

#风神器
execute as @e[name=wind,c=1] at @s run function Skill/Humans/wind/winds
execute as @e[tag=wind,c=1] at @s run function Skill/Humans/wind/windv
#火神器
execute as @e[scores={skill=5}] at @s run function Skill/Humans/fire/firev
#凋零护盾
execute as @e[tag=barrier,c=1] at @s run function Skill/Zombies/wither/witherv
#女巫效果云
execute as @e[name=area_effect_cloud] at @s run function Skill/Zombies/witch/witchv

#技能实体固定
execute as @e[type=gvlcc:blackhole] at @s run tp ~~~
execute as @e[type=gvlcc:ice] at @s run tp ~~~

execute as @e[tag=tp] at @s run tp ~~~
execute as @e[type=gvlcc:skillfire] at @s run tp ~~~
execute as @e[type=gvlcc:skillfire] run effect @s resistance 255 255 true

#苦力怕爆炸
scoreboard objectives add creeper dummy
execute as @a[scores={cd=440,zombie=4,creeper=1..2}] at @s run function Skill/Zombies/creeper_explode
execute as @a[scores={cd=440,zombie=4,creeper=0}] at @s run function Skill/Zombies/creeper_EX_explode
execute as @a[scores={cd=441..500,zombie=4,creeper=1..2}] at @s run title @a[r=6,scores={player=1}] actionbar §c▲危险！处于苦力怕自爆范围内！快逃开！▲
execute as @a[scores={cd=441..500,zombie=4,creeper=0}] at @s run title @a[r=9,scores={player=1}] actionbar §c▲危险！！处于高压苦力怕高爆范围内！！快逃开！！▲
execute as @a[scores={cd=441..500,zombie=4,creeper=0}] at @s run title @a[r=4,scores={player=1}] actionbar §c▲危险！！！处于高压苦力怕高爆致死范围内！！！快逃开！！！▲
execute as @a[scores={cd=441..500,zombie=4}] at @s run title @a[r=7,rm=6,scores={player=1}] actionbar §a
scoreboard players add @a[scores={zombie=4}] creeper 0

#神器运行
execute as @e[type=gvlcc:skillice] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d冰
execute as @e[type=gvlcc:skillice] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillice] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d冰
execute as @e[type=gvlcc:skillice] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillice] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 1
execute as @e[type=gvlcc:skillice] at @s run tellraw @p[scores={player=1,skill=1},r=2] {"rawtext":[{"text":"§b冰神器介绍\n神器冷却CD：45s\n定位：辅助\n使用后在前方两格位置生成一堵长7格高6格的冰墙 10秒后消失 期间队友在冰墙附近可以抬头传送至冰神器持有者\n\n§2草神器强化效果：\n大小变为11*9\n持续时间+5"}]}
execute as @a[scores={player=1,skill=1}] at @s run kill @e[type=gvlcc:skillice]

execute as @e[type=gvlcc:skillwater] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d水
execute as @e[type=gvlcc:skillwater] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillwater] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d水
execute as @e[type=gvlcc:skillwater] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillwater] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 2
execute as @e[type=gvlcc:skillwater] at @s run tellraw @p[scores={player=1,skill=2},r=2] {"rawtext":[{"text":"§9水神器介绍\n神器冷却CD：25s\n定位：辅助\n使用后在视角前方7格生成一个冰冻弹 效果同普通冰冻弹\n\n§2草神器强化效果：\n范围*3\n控制时间*2"}]}
execute as @a[scores={player=1,skill=2}] at @s run kill @e[type=gvlcc:skillwater]

execute as @e[type=gvlcc:skillblackhole] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d黑洞
execute as @e[type=gvlcc:skillblackhole] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillblackhole] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d黑洞
execute as @e[type=gvlcc:skillblackhole] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillblackhole] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 3
execute as @e[type=gvlcc:skillblackhole] at @s run tellraw @p[scores={player=1,skill=3},r=2] {"rawtext":[{"text":"§d黑洞神器介绍\n神器冷却CD：45s\n定位：控制\n使用后碰撞吸附半径7格的僵尸 持续时间5秒\n\n§2草神器强化效果：\n吸取范围+2\n持续时间+3\n附带对人类净化效果"}]}
execute as @a[scores={player=1,skill=3}] at @s run kill @e[type=gvlcc:skillblackhole]

execute as @e[type=gvlcc:skillwind] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d风
execute as @e[type=gvlcc:skillwind] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillwind] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d风
execute as @e[type=gvlcc:skillwind] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillwind] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 4
execute as @e[type=gvlcc:skillwind] at @s run tellraw @p[scores={player=1,skill=4},r=2] {"rawtext":[{"text":"§a风神器介绍\n神器冷却CD：45s\n定位：控制\n使用后生成一道龙卷风 朝视角方向吹走周围僵尸 碰到实体方块后停止\n\n§2草神器强化效果：\n范围+2"}]}
execute as @a[scores={player=1,skill=4}] at @s run kill @e[type=gvlcc:skillwind]

execute as @e[type=gvlcc:skillfire] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d火
execute as @e[type=gvlcc:skillfire] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillfire] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d火
execute as @e[type=gvlcc:skillfire] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillfire] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 5
execute as @e[type=gvlcc:skillfire] at @s run tellraw @p[scores={player=1,skill=5},r=2] {"rawtext":[{"text":"§c火神器介绍\n神器冷却CD：50s\n定位：伤害\n使用后以火神器持有者为中心生成一个半径10格的火圈 对里面僵尸每秒造成高额伤害并附带中强度减速 对内部的人类给予小幅度加速效果\n\n§2草神器强化效果：\n火圈结束后产生爆炸并净化人类"}]}
execute as @a[scores={player=1,skill=5}] at @s run kill @e[type=gvlcc:skillfire]

execute as @e[type=gvlcc:skillgrass] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d草
execute as @e[type=gvlcc:skillgrass] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillgrass] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d草
execute as @e[type=gvlcc:skillgrass] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillgrass] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 6
execute as @e[type=gvlcc:skillgrass] at @s run tellraw @p[scores={player=1,skill=6},r=2] {"rawtext":[{"text":"§2草神器介绍\n使用任意一个技能同时进入cd\n定位：辅助\n一技能：草球\n使用后碰撞生成草圈，人类进入草圈清除debuff，冷却35s\n二技能：强化\n对最近一个神器持有者进行强化，冷却55s"}]}
execute as @a[scores={player=1,skill=6}] at @s run kill @e[type=gvlcc:skillgrass]

execute as @e[type=gvlcc:skillfeather] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a subtitle §9@p §b获得神器 §d羽
execute as @e[type=gvlcc:skillfeather] at @s as @p[scores={player=1,skill=0},r=2] at @s run title @a title §f
execute as @e[type=gvlcc:skillfeather] at @s as @p[scores={player=1,skill=0},r=2] at @s run say §b获得神器 §d羽
execute as @e[type=gvlcc:skillfeather] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] cd 2
execute as @e[type=gvlcc:skillfeather] at @s run scoreboard players set @p[scores={player=1,skill=0},r=2] skill 7
execute as @e[type=gvlcc:skillfeather] at @s run tellraw @p[scores={player=1,skill=7},r=2] {"rawtext":[{"text":"§b羽神器介绍\n神器冷却CD：91s\n定位：滚木\n使用后生成滚木\n对滚木造成78s的漂浮效果"}]}
execute as @a[scores={player=1,skill=7}] at @s run kill @e[type=gvlcc:skillfeather]

scoreboard players set @a[scores={player=1}] creeper 0