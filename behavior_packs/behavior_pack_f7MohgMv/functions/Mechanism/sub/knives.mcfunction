scoreboard objectives add knife1 dummy
scoreboard players add @s knife 0
scoreboard players set @a[scores={knife=30..}] knife 29
execute as @s[scores={knife=1..29}] run scoreboard players operation @s knife1 = @s knife
scoreboard players random @a[scores={knife=..0}] knife1 1 29

give @s[scores={knife1=1}] gvlcc:knife1 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=2}] gvlcc:knife2 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=3}] gvlcc:knife3 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=4}] gvlcc:knife4 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=5}] gvlcc:knife5 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=6}] gvlcc:knife6 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=7}] gvlcc:knife7 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=8}] gvlcc:knife8 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=9}] gvlcc:knife9 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=10}] gvlcc:knife10 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=11}] gvlcc:knife11 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=12}] gvlcc:knife12 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=13}] gvlcc:knife13 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=14}] gvlcc:knife14 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=15}] gvlcc:knife15 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=16}] gvlcc:knife16 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=17}] gvlcc:knife17 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=18}] gvlcc:knife18 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=19}] gvlcc:knife19 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=20}] gvlcc:knife20 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=21}] gvlcc:knife21 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=22}] gvlcc:knife22 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=23}] gvlcc:knife23 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=24}] gvlcc:knife24 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=25}] gvlcc:knife25 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=26}] gvlcc:knife26 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=27}] gvlcc:knife27 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=28}] gvlcc:knife28 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}
give @s[scores={knife1=29}] gvlcc:knife29 1 0 {"minecraft:item_lock":{"mode":"lock_in_slot"}}