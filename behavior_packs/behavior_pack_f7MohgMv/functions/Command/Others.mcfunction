execute as @a[tag=preload] run function Skill/Props/blackhole
execute as @a[tag=start] run function GameFlow/Start
tag @a remove preload
tag @a remove start