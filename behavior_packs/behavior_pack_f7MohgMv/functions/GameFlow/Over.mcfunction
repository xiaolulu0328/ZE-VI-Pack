#下局开始倒计时
scoreboard players set GAMEOVER date 15

scoreboard players set GAME date 0

#玩家锁血
effect @a resistance 30 6 true
execute as @e[type=sheep] positioned ~~-300~ run fill ~7~7~7~-7~-7~-7 campfire 7 replace campfire 0
scoreboard players set @e[type=command_block_minecart] door 0
#scoreboard players set §a滞后玩家传送 show 1

scoreboard players reset §e飞船爆炸 show

execute as @e[type=command_block_minecart,scores={chaplock=!-1}] run scoreboard players operation chapter date = @e[type=command_block_minecart] chaplock
execute as @e[type=command_block_minecart,scores={difflock=!-1}] run scoreboard players operation DDArank date = @e[type=command_block_minecart] difflock