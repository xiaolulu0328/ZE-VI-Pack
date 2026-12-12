scoreboard objectives add blackhole dummy
scoreboard players add @s blackhole 0
scoreboard players set @s[scores={blackhole=..0}] blackhole 1
scoreboard players set @s[scores={blackhole=5..}] blackhole 4
replaceitem entity @s[scores={blackhole=1}] slot.hotbar 8 lingering_potion 1 13 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @s[scores={blackhole=2}] slot.hotbar 8 lingering_potion 1 35 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @s[scores={blackhole=3}] slot.hotbar 8 lingering_potion 1 30 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
replaceitem entity @s[scores={blackhole=4}] slot.hotbar 8 lingering_potion 1 24 {"minecraft:item_lock":{"mode":"lock_in_slot"}}