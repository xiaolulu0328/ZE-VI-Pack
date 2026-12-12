scoreboard objectives add death dummy
scoreboard objectives add tempb dummy
scoreboard objectives add temp dummy
scoreboard objectives add date dummy
scoreboard objectives add zombie dummy
scoreboard objectives add skill dummy
scoreboard objectives add knife dummy
scoreboard objectives add player dummy
scoreboard objectives add show dummy §f
scoreboard objectives add ability dummy
scoreboard objectives add slow dummy
scoreboard objectives add disarm dummy
scoreboard objectives add fire dummy
scoreboard objectives add t dummy
scoreboard objectives add tt dummy
scoreboard objectives add door dummy
scoreboard objectives add seven dummy
scoreboard objectives add cd dummy
scoreboard objectives add grenade dummy
scoreboard objectives add freeze dummy
scoreboard objectives add level dummy
scoreboard objectives add score dummy
scoreboard objectives add chapter dummy
scoreboard objectives add mapargs dummy
scoreboard objectives add duration dummy
scoreboard objectives add skilldate dummy

scoreboard objectives add storm dummy
scoreboard objectives add ice dummy
scoreboard objectives add ttt dummy
scoreboard objectives add cold dummy
scoreboard objectives add cold1 dummy
scoreboard objectives add warm dummy
scoreboard objectives add route dummy

scoreboard objectives setdisplay sidebar show

scoreboard players set DDArank date 2
scoreboard players set DDAnum date 2
scoreboard players set GAMEOVER date 10

gamerule commandblockoutput false
gamerule commandblocksenabled true
gamerule dodaylightcycle false
gamerule doentitydrops false
gamerule dofiretick false
gamerule doimmediaterespawn true
gamerule doinsomnia false
gamerule domobloot true
gamerule domobspawning false
gamerule dotiledrops false
gamerule doweathercycle false
gamerule drowningdamage true
gamerule falldamage false
gamerule firedamage false
gamerule keepinventory true
gamerule mobgriefing false
gamerule naturalregeneration true
gamerule pvp true
gamerule sendcommandfeedback false
gamerule showcoordinates false
gamerule showdeathmessages false
gamerule tntexplodes false

kill @e
tickingarea add 1600 6 0 1606 6 6 ze
fill 1600 0 0 1606 6 6 air
fill 1600 3 0 1606 3 6 stained_glass 3
summon command_block_minecart 1600 6 0
setblock 1600 4 2 repeating_command_block
setblock 1600 4 3 repeating_command_block
say ZE初始化完成