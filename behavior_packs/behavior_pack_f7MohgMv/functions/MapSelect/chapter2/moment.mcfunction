execute as @a at @s positioned -1034.00 427 482.00 run tp @s[x=-1034.00,y=177,z=482.00,r=6] @e[type=pig,rm=6,c=1]

#假摔
#door 为 data 假玩家
execute if score door data matches 10.. as @a at @s positioned ~ ~ ~ as @s[y=185,dy=-20] at @s positioned ~ ~ ~ run tp @s @e[type=pig]
tp @a[x=-566,y=224,z=844,dx=-11,dy=-4,dz=-29] @e[type=pig]
