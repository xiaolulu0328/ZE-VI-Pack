#每游戏刻执行

#重生点tp
#0 256 0为出生点坐标将y+250格得来，即pig的原始坐标
#@s[x=0,y=6,z=0,r=6]为玩家出生点坐标
#被tp到pig的玩家会在MapSelect/moment再次传送到新出生点
execute as @a at @s positioned 0 256 0 run tp @s[x=0,y=6,z=0,r=6] @e[type=pig,rm=6,c=1]

#door 改为 date 假玩家
execute if score door date matches 9.. run effect @a[x=-99,y=7,z=6,dx=4,dy=0,dz=4] levitation 3 3
