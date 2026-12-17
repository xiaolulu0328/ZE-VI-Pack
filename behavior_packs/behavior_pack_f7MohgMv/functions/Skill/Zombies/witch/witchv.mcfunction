tp @s ~ ~ ~

execute positioned ~ ~-250 ~ run effect @a[scores={player=2},r=3] regeneration 7 1 true
execute positioned ~ ~-250 ~ run effect @a[scores={player=2},r=3] speed 7 0 true

scoreboard players add @s tempc 1
kill @s[scores={tempc=200..}]