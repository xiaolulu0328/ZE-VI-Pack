scoreboard players set @s cd 900
execute as @e[type=command_block_minecart,scores={storm=0}] as @a[scores={player=1,skill=3}] run scoreboard players set @s cd 900
execute as @e[type=command_block_minecart,scores={storm=1..}] as @a[scores={player=1,skill=3}] run scoreboard players set @s cd 960

execute as @e[type=command_block_minecart,scores={storm=0}] run title @a[scores={skill=3}] actionbar §0黑洞§a释放成功，冷却45秒后可再次使用
execute as @e[type=command_block_minecart,scores={storm=1..}] run title @a[scores={skill=3}] actionbar §0黑洞§a释放成功，冷却48秒后可再次使用