#Seven
setworldspawn -1034.00 177 482.00
spawnpoint @a -1034.00 177 482.00
#门按钮激活检测
#第一个 _ 填按钮所在坐标
#第二个 _ 填该按钮方向数值+8
execute if block -1037 181 566 stone_button ["button_pressed_bit"=true,"facing_direction"=5] run scoreboard players set door data 1
execute if block -1013 188 593 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set door data 2
execute if block -949 189 575 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set door data 3
execute if block -851 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set door data 4
execute if block -787 188 571 stone_button ["button_pressed_bit"=true,"facing_direction"=1] run scoreboard players set door data 5
execute if block -695 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set door data 6
execute if block -627 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set door data 7
execute if block -666 192 604 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set door data 8
execute if block -687 193 647 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set door data 9
execute if block -635 196 705 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set door data 10
execute if block -666 206 873 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set door data 11
execute if block -641 217 852 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set door data 12
execute if block -567 227 809 stone_button ["button_pressed_bit"=true,"facing_direction"=3] run scoreboard players set door data 13
execute if block -464 235 798 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set door data 14
execute if block -363 220 794 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set door data 15
execute if block -354 217 885 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set door data 16

#设置大门时间
execute if block -1037 181 566 stone_button ["button_pressed_bit"=true,"facing_direction"=5] run scoreboard players set t data 15
execute if block -1013 188 593 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set t data 30
execute if block -949 189 575 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set t data 20
execute if block -851 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set t data 30
execute if block -787 188 571 stone_button ["button_pressed_bit"=true,"facing_direction"=1] run scoreboard players set t data 25
execute if block -695 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set t data 60
execute if block -627 189 571 stone_pressure_plate ["redstone_signal"=1] run scoreboard players set t data 30
execute if block -666 192 604 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set t data 30
execute if block -687 193 647 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set t data 35
execute if block -635 196 705 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set t data 20
execute if block -666 206 873 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set t data 30
execute if block -641 217 852 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set t data 32
execute if block -567 227 809 stone_button ["button_pressed_bit"=true,"facing_direction"=3] run scoreboard players set t data 35
execute if block -464 235 798 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set t data 40
execute if block -363 220 794 stone_button ["button_pressed_bit"=true,"facing_direction"=4] run scoreboard players set t data 30
execute if block -354 217 885 stone_button ["button_pressed_bit"=true,"facing_direction"=2] run scoreboard players set t data 100

#按钮激活后消除 填按钮坐标
execute if score door data matches 1 run setblock -1037 181 566 air
execute if score door data matches 2 run setblock -1013 188 593 air
execute if score door data matches 3 run setblock -949 189 575 air
execute if score door data matches 4 run setblock -851 189 571 air
execute if score door data matches 5 run setblock -787 188 571 air
execute if score door data matches 6 run setblock -695 189 571 air
execute if score door data matches 7 run setblock -627 189 571 air
execute if score door data matches 8 run setblock -666 192 604 air
execute if score door data matches 9 run setblock -687 193 647 air
execute if score door data matches 10 run setblock -635 196 705 air
execute if score door data matches 11 run setblock -666 206 873 air
execute if score door data matches 12 run setblock -641 217 852 air
execute if score door data matches 13 run setblock -567 227 809 air
execute if score door data matches 14 run setblock -464 235 798 air
execute if score door data matches 15 run setblock -363 220 794 air
execute if score door data matches 16 run setblock -354 217 885 air

#门打开清除方块 填门的坐标(x1 y1 z1 x2 y2 z2)
execute if score door data matches 1 if score t data matches 0 run fill -1032 181 567 -1037 184 567 air
execute if score door data matches 2 if score t data matches 0 run fill -1012 187 592 -1012 190 589 air
execute if score door data matches 3 if score t data matches 0 run fill -947 188 569 -947 190 573 air
execute if score door data matches 4 if score t data matches 0 run fill -848 189 566 -848 203 576 air
execute if score door data matches 5 if score t data matches 0 run fill -780 187 570 -780 189 572 air
execute if score door data matches 6 if score t data matches 0 run fill -693 190 567 -693 199 575 air
execute if score door data matches 7 if score t data matches 0 run fill -625 199 575 -625 190 567 air
execute if score door data matches 8 if score t data matches 0 run fill -655 190 605 -663 199 605 air
execute if score door data matches 9 if score t data matches 0 run fill -683 193 648 -686 196 648 air
execute if score door data matches 10 if score t data matches 0 run fill -630 196 706 -634 200 706 air
execute if score door data matches 11 if score t data matches 0 run fill -663 206 874 -665 208 874 air
execute if score door data matches 12 if score t data matches 0 run fill -640 217 849 -640 219 851 air
execute if score door data matches 13 if score t data matches 0 run fill -569 234 805 -572 229 805 air
execute if score door data matches 14 if score t data matches 0 run fill -462 235 792 -462 241 797 air
execute if score door data matches 15 if score t data matches 0 run fill -362 220 795 -362 222 797 air
execute if score door data matches 16 if score t data matches 0 run fill -350 217 886 -352 219 886 air

#生成新按钮
execute if score door data matches 0 if score t data matches ..0 run setblock -1037 181 566 stone_button ["button_pressed_bit"=false,"facing_direction"=5]
execute if score door data matches 1 if score t data matches ..0 run setblock -1013 188 593 stone_button ["button_pressed_bit"=false,"facing_direction"=4]
execute if score door data matches 2 if score t data matches ..0 run setblock -949 189 575 stone_button ["button_pressed_bit"=false,"facing_direction"=4]
execute if score door data matches 3 if score t data matches ..0 run setblock -851 189 571 stone_pressure_plate
execute if score door data matches 4 if score t data matches ..0 run setblock -787 188 571 stone_button ["button_pressed_bit"=false,"facing_direction"=1]
execute if score door data matches 5 if score t data matches ..0 run setblock -695 189 571 stone_pressure_plate
execute if score door data matches 6 if score t data matches ..0 run setblock -627 189 571 stone_pressure_plate
execute if score door data matches 7 if score t data matches ..0 run setblock -666 192 604 stone_button ["button_pressed_bit"=false,"facing_direction"=2]
execute if score door data matches 8 if score t data matches ..0 run setblock -687 193 647 stone_button ["button_pressed_bit"=false,"facing_direction"=2]
execute if score door data matches 9 if score t data matches ..0 run setblock -635 196 705 stone_button ["button_pressed_bit"=false,"facing_direction"=2]
execute if score door data matches 10 if score t data matches ..0 run setblock -666 206 873 stone_button ["button_pressed_bit"=false,"facing_direction"=2]
execute if score door data matches 11 if score t data matches ..0 run setblock -641 217 852 stone_button ["button_pressed_bit"=false,"facing_direction"=4]
execute if score door data matches 12 if score t data matches ..0 run setblock -567 227 809 stone_button ["button_pressed_bit"=false,"facing_direction"=3]
execute if score door data matches 13 if score t data matches ..0 run setblock -464 235 798 stone_button ["button_pressed_bit"=false,"facing_direction"=4]
execute if score door data matches 14 if score t data matches ..0 run setblock -363 220 794 stone_button ["button_pressed_bit"=false,"facing_direction"=4]
execute if score door data matches 15 if score t data matches ..0 run setblock -354 217 885 stone_button ["button_pressed_bit"=false,"facing_direction"=2]

#生成新大门
execute if score door data matches 0 if score t data matches ..0 run fill -1032 181 567 -1037 184 567 white_stained_glass
execute if score door data matches 1 if score t data matches ..0 run fill -1012 187 592 -1012 190 589 white_stained_glass
execute if score door data matches 2 if score t data matches ..0 run fill -947 188 569 -947 190 573 white_stained_glass
execute if score door data matches 3 if score t data matches ..0 run fill -848 189 566 -848 203 576 white_stained_glass
execute if score door data matches 4 if score t data matches ..0 run fill -780 187 570 -780 189 572 white_stained_glass
execute if score door data matches 4..5 run fill -693 190 567 -693 199 575 white_stained_glass
execute if score door data matches 6 if score t data matches ..0 run fill -625 199 575 -625 190 567 white_stained_glass
execute if score door data matches 7 if score t data matches ..0 run fill -655 190 605 -663 199 605 white_stained_glass
execute if score door data matches 8 if score t data matches ..0 run fill -683 193 648 -686 196 648 white_stained_glass
execute if score door data matches 9 if score t data matches ..0 run fill -630 196 706 -634 200 706 white_stained_glass
execute if score door data matches 10 if score t data matches ..0 run fill -663 206 874 -665 208 874 white_stained_glass
execute if score door data matches 11 if score t data matches ..0 run fill -640 217 849 -640 219 851 white_stained_glass
execute if score door data matches 12 if score t data matches ..0 run fill -569 234 805 -572 229 805 white_stained_glass
execute if score door data matches 13 if score t data matches ..0 run fill -462 235 792 -462 241 797 white_stained_glass
execute if score door data matches 14 if score t data matches ..0 run fill -362 220 795 -362 222 797 white_stained_glass
execute if score door data matches 15 if score t data matches ..0 run fill -350 217 886 -352 219 886 white_stained_glass

#神器刷新
execute if score door data matches 1 if score t data matches 0 run summon gvlcc:skillice -1030 182 593
execute if score door data matches 1 if score t data matches 0 run summon gvlcc:skillfire -1033 182 595
execute if score door data matches 1 if score t data matches 0 run summon gvlcc:skillgrass -1036 182 595
execute if score door data matches 1 if score t data matches 0 run summon gvlcc:skillwater -1039 182 593

#特殊机制，作为函数模板时一般直接清空
# execute @e[scores={door=11,t=0}] ~~~ structure load map -586 231 860

#复活点激活
execute if score door data matches 2 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 2 if score t data matches 0 run scoreboard players set seven data 1
execute if score door data matches 2 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 2 if score t data matches 0 run title @a title §f

execute if score door data matches 3 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 3 if score t data matches 0 run scoreboard players set seven data 2
execute if score door data matches 3 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 3 if score t data matches 0 run title @a title §f

execute if score door data matches 4 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 4 if score t data matches 0 run scoreboard players set seven data 3
execute if score door data matches 4 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 4 if score t data matches 0 run title @a title §f

execute if score door data matches 5 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 5 if score t data matches 0 run scoreboard players set seven data 14
execute if score door data matches 5 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 5 if score t data matches 0 run title @a title §f

execute if score door data matches 6 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 6 if score t data matches 0 run scoreboard players set seven data 13
execute if score door data matches 6 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 6 if score t data matches 0 run title @a title §f

execute if score door data matches 7 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 7 if score t data matches 0 run scoreboard players set seven data 4
execute if score door data matches 7 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 7 if score t data matches 0 run title @a title §f

execute if score door data matches 8 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 8 if score t data matches 0 run scoreboard players set seven data 5
execute if score door data matches 8 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 8 if score t data matches 0 run title @a title §f

execute if score door data matches 9 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 9 if score t data matches 0 run scoreboard players set seven data 6
execute if score door data matches 9 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 9 if score t data matches 0 run title @a title §f

execute if score door data matches 10 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 35
execute if score door data matches 10 if score t data matches 0 run scoreboard players set seven data 7
execute if score door data matches 10 if score t data matches 0 run title @a subtitle §a注意 35秒后传送滞后玩家至新复活点
execute if score door data matches 10 if score t data matches 0 run title @a title §f

execute if score door data matches 11 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 25
execute if score door data matches 11 if score t data matches 0 run scoreboard players set seven data 8
execute if score door data matches 11 if score t data matches 0 run title @a subtitle §a注意 25秒后传送滞后玩家至新复活点
execute if score door data matches 11 if score t data matches 0 run title @a title §f

execute if score door data matches 12 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 35
execute if score door data matches 12 if score t data matches 0 run scoreboard players set seven data 9
execute if score door data matches 12 if score t data matches 0 run title @a subtitle §a注意 35秒后传送滞后玩家至新复活点
execute if score door data matches 12 if score t data matches 0 run title @a title §f

execute if score door data matches 13 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 13 if score t data matches 0 run scoreboard players set seven data 10
execute if score door data matches 13 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 13 if score t data matches 0 run title @a title §f

execute if score door data matches 14 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 30
execute if score door data matches 14 if score t data matches 0 run scoreboard players set seven data 11
execute if score door data matches 14 if score t data matches 0 run title @a subtitle §a注意 30秒后传送滞后玩家至新复活点
execute if score door data matches 14 if score t data matches 0 run title @a title §f

execute if score door data matches 15 if score t data matches 0 run scoreboard players set §a滞后玩家传送 show 20
execute if score door data matches 15 if score t data matches 0 run scoreboard players set seven data 12
execute if score door data matches 15 if score t data matches 0 run title @a subtitle §a注意 20秒后传送滞后玩家至新复活点
execute if score door data matches 15 if score t data matches 0 run title @a title §f

execute if score door data matches 16 if score t data matches 0 run scoreboard players set §b进入撤离区 show 25
execute if score door data matches 16 if score t data matches 0 run title @a subtitle §b撤离！ 进入蓝色信标范围内，未进入撤离区的人类将变为僵尸
execute if score door data matches 16 if score t data matches 0 run title @a title §f


#传送点
scoreboard players reset temp data
scoreboard players operation temp data = §a滞后玩家传送 show
execute if score temp data matches 1.. run scoreboard players add §a滞后玩家传送 show -1
execute if score temp data matches ..0 run scoreboard players reset §a滞后玩家传送 show
execute if score temp data matches ..0 run scoreboard players set @a temp 0

execute if score seven data matches 1 if score temp data matches 0 run scoreboard players set @a[x=-998,y=171,z=606,dx=51,dy=50,dz=-73] temp 1
execute if score seven data matches 1 if score temp data matches 0 run tp @e[type=pig] -1002 187 590

execute if score seven data matches 2 if score temp data matches 0 run scoreboard players set @a[x=-916,y=187,z=590,dx=66,dy=38,dz=-40] temp 1
execute if score seven data matches 2 if score temp data matches 0 run tp @e[type=pig] -917 187 571

execute if score seven data matches 3 if score temp data matches 0 run scoreboard players set @a[x=-846,y=170,z=543,dx=153,dy=50,dz=56] temp 1
execute if score seven data matches 3 if score temp data matches 0 run tp @e[type=pig] -840 189 571

execute if score seven data matches 14 if score temp data matches 0 run scoreboard players set @a[x=-780,y=170,z=543,dx=87,dy=50,dz=56] temp 1
execute if score seven data matches 14 if score temp data matches 0 run tp @e[type=pig] -752 185 573

execute if score seven data matches 13 if score temp data matches 0 run scoreboard players set @a[x=-675,y=179,z=547,dx=47,dy=18,dz=56] temp 1
execute if score seven data matches 13 if score temp data matches 0 run tp @e[type=pig] -667 180 543

execute if score seven data matches 4 if score temp data matches 0 run scoreboard players set @a[x=-656,y=187,z=546,dx=-22,dy=38,dz=72] temp 1
execute if score seven data matches 4 if score temp data matches 0 run tp @e[type=pig] -659 189 542

execute if score seven data matches 5 if score temp data matches 0 run scoreboard players set @a[x=-626,y=185,z=607,dx=-66,dy=44,dz=100] temp 1
execute if score seven data matches 5 if score temp data matches 0 run tp @e[type=pig] -661 189 616

execute if score seven data matches 6 if score temp data matches 0 run scoreboard players set @a[x=-626,y=193,z=651,dx=-66,dy=40,dz=56] temp 1
execute if score seven data matches 6 if score temp data matches 0 run tp @e[type=pig] -658 197 655

execute if score seven data matches 7 if score temp data matches 0 run scoreboard players set @a[x=-693,y=177,z=821,dx=58,dy=100,dz=58] temp 1
execute if score seven data matches 7 if score temp data matches 0 run tp @e[type=pig] -691 196 846

execute if score seven data matches 8 if score temp data matches 0 run scoreboard players set @a[x=-693,y=206,z=821,dx=58,dy=100,dz=58] temp 1
execute if score seven data matches 8 if score temp data matches 0 run tp @e[type=pig] -663 206 823

execute if score seven data matches 9 if score temp data matches 0 run scoreboard players set @a[x=-591,y=226,z=874,dx=25,dy=400,dz=-63] temp 1
execute if score seven data matches 9 if score temp data matches 0 run tp @e[type=pig] -573 227 873

execute if score seven data matches 10 if score temp data matches 0 run scoreboard players set @a[x=-519,y=224,z=790,dx=55,dy=40,dz=9] temp 1
execute if score seven data matches 10 if score temp data matches 0 run tp @e[type=pig] -515 235 794

execute if score seven data matches 11 if score temp data matches 0 run scoreboard players set @a[x=-421,y=212,z=818,dx=58,dy=40,dz=-30] temp 1
execute if score seven data matches 11 if score temp data matches 0 run tp @e[type=pig] -409 217 812

execute if score seven data matches 12 if score temp data matches 0 run scoreboard players set @a[x=-378,y=215,z=816,dx=37,dy=40,dz=69] temp 1
execute if score seven data matches 12 if score temp data matches 0 run tp @e[type=pig] -350 217 815

#传送狼300
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run tp @a[scores={temp=0},m=2] ~~~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run tp ~~250~
execute if score seven data matches 1.. if score temp data matches 0 as @e[type=pig] at @s positioned ~ ~ ~ run spawnpoint @a ~~-250~

#人类胜利
scoreboard players reset temp data
scoreboard players operation temp data = §b进入撤离区 show
execute if score temp data matches 1.. run scoreboard players add §b进入撤离区 show -1
execute if score temp data matches ..0 run scoreboard players reset §b进入撤离区 show
execute if score temp data matches ..0 run scoreboard players set @a temp 0
execute if score temp data matches 0 run scoreboard players set @a[x=-273,y=217,z=850,r=3] temp 1
execute if score temp data matches 0 run say §7未进入的人类撤离失败，被感染为僵尸：§c@a[scores={temp=0,player=1}]
execute if score temp data matches 0 run scoreboard players set @a[scores={temp=0,player=1}] zombie 1
execute if score temp data matches 0 run scoreboard players set @a[scores={temp=0,player=1}] player 2
execute if score temp data matches 0 run scoreboard players reset tempb data
execute if score temp data matches 0 as @a[scores={player=1}] run scoreboard players add tempb data 1
execute if score temp data matches 0 if score tempb data matches 1.. run function GameFlow/HWin
execute if score temp data matches 0 run title @a[scores={temp=0,player=1}] subtitle §c未进入撤离区 撤离失败 被感染为僵尸
execute if score temp data matches 0 run title @a[scores={temp=0,player=1}] title §f

#门消除重复
# execute @e[scores={door=1..,t=0}] ~~~ scoreboard players add @s door 0
scoreboard players add door data 0
# chapter 已改为假玩家 chapter data，无需清理实体 chapter
