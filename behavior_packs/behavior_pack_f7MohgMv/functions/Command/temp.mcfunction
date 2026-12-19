function Command/Difficulty/moment
function Command/Difflock/moment
function Command/Chapter/moment
function Command/Chaplock/moment
function Command/Others

execute as @a[tag=lock] run tell @s 神器已锁定快捷栏第九格！
execute as @a[tag=lock] run tag @s remove unlock
execute as @a[tag=lock] run tag @s remove lock

execute as @a[tag=ulock] run tell @s 神器已解除锁定快捷栏第九格！
execute as @a[tag=ulock] run tag @s add unlock
execute as @a[tag=ulock] run tag @s remove ulock

execute as @a[tag=skilldrop,tag=!outgame] run tellraw @s {"rawtext":[{"text":"§c当前禁止使用神器掉落指令！"}]}
execute as @a[tag=!outgame] run tag @a remove skilldrop
execute as @a[tag=skilldrop,tag=outgame] run scoreboard players add skilldrop data 1

execute if score skilldrop data matches 2.. run scoreboard players set skilldrop data 0
execute if score skilldrop data matches 1 run execute as @a[tag=skilldrop,tag=outgame] run say §a使用神器掉落指令，已开启神器掉落
execute if score skilldrop data matches 0 run execute as @a[tag=skilldrop,tag=outgame] run say §c使用神器掉落指令，已关闭神器掉落
execute as @a[tag=skilldrop,tag=outgame] run tag @s remove skilldrop