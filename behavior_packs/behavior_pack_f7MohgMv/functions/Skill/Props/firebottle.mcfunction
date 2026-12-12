#particle
fill ~-1~2~-1 ~1~2~1 blue_ice keep

execute positioned ~1~2~ if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-1~2~ if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~1~2~-1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~1~2~1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-1~2~1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-1~2~-1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~~2~1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~~2~-1 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~~2~ if block ~~~ blue_ice run setblock ~~~ air destroy

setblock ~6~2~ blue_ice keep
setblock ~5~2~-2 blue_ice keep
setblock ~4~2~-4 blue_ice keep
setblock ~2~2~-5 blue_ice keep
setblock ~~2~-6 blue_ice keep
setblock ~-2~2~-5 blue_ice keep
setblock ~-4~2~-4 blue_ice keep
setblock ~-5~2~-2 blue_ice keep
setblock ~-6~2~ blue_ice keep
setblock ~-5~2~2 blue_ice keep
setblock ~-4~2~4 blue_ice keep
setblock ~-2~2~5 blue_ice keep
setblock ~~2~6 blue_ice keep
setblock ~2~2~5 blue_ice keep
setblock ~4~2~4 blue_ice keep
setblock ~5~2~2 blue_ice keep

execute positioned ~6~2~ if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~5~2~-2 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~4~2~-4 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~2~2~-5 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~~2~-6 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-2~2~-5 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-4~2~-4 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-5~2~-2 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-6~2~ if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-5~2~2 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-4~2~4 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~-2~2~5 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~~2~6 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~2~2~5 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~4~2~4 if block ~~~ blue_ice run setblock ~~~ air destroy
execute positioned ~5~2~2 if block ~~~ blue_ice run setblock ~~~ air destroy
fill ~-6~-2~-6 ~6~4~6 air replace blue_ice