#TITLE显示
execute as @s[scores={player=1}] run title @a subtitle §a@s §c被感染为僵尸
execute as @s[scores={player=0}] run title @a subtitle §a@s §c作为僵尸中途加入
execute as @s[scores={player=0..1}] run title @a title §f

execute as @s[scores={player=1}] run function Mechanism/sub/award
execute as @s[scores={player=0..1}] run function Mechanism/sub/supply
execute as @s[scores={player=0..1}] run function Mechanism/sub/change