#计分板减少
scoreboard objectives add prop1 dummy
scoreboard objectives add prop2 dummy
scoreboard objectives add prop3 dummy

#道具清理
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=128..}] prop1 128
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=128..}] ender_pearl 0 128
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=64..}] prop1 64
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=64..}] ender_pearl 0 64
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=32..}] prop1 32
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=32..}] ender_pearl 0 32
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=16..}] prop1 16
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=16..}] ender_pearl 0 16
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=8..}] prop1 8
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=8..}] ender_pearl 0 8
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=4..}] prop1 4
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=4..}] ender_pearl 0 4
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=2..}] prop1 2
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=2..}] ender_pearl 0 2
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=1..}] prop1 1
clear @a[scores={Edisarm=1..},hasitem={item=ender_pearl,quantity=1..}] ender_pearl 0 1
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=128..}] prop2 128
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=128..}] snowball 0 128
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=64..}] prop2 64
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=64..}] snowball 0 64
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=32..}] prop2 32
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=32..}] snowball 0 32
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=16..}] prop2 16
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=16..}] snowball 0 16
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=8..}] prop2 8
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=8..}] snowball 0 8
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=4..}] prop2 4
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=4..}] snowball 0 4
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=2..}] prop2 2
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=2..}] snowball 0 2
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=1..}] prop2 1
clear @a[scores={Edisarm=1..},hasitem={item=snowball,quantity=1..}] snowball 0 1
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=128..}] prop3 128
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=128..}] egg 0 128
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=64..}] prop3 64
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=64..}] egg 0 64
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=32..}] prop3 32
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=32..}] egg 0 32
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=16..}] prop3 16
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=16..}] egg 0 16
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=8..}] prop3 8
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=8..}] egg 0 8
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=4..}] prop3 4
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=4..}] egg 0 4
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=2..}] prop3 2
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=2..}] egg 0 2
scoreboard players add @a[scores={Edisarm=1..},hasitem={item=egg,quantity=1..}] prop3 1
clear @a[scores={Edisarm=1..},hasitem={item=egg,quantity=1..}] egg 0 1

#道具归还
give @a[scores={Edisarm=0,prop1=128..}] ender_pearl 128
scoreboard players add @a[scores={Edisarm=0,prop1=128..}] prop1 -128
give @a[scores={Edisarm=0,prop1=64..}] ender_pearl 64
scoreboard players add @a[scores={Edisarm=0,prop1=64..}] prop1 -64
give @a[scores={Edisarm=0,prop1=32..}] ender_pearl 32
scoreboard players add @a[scores={Edisarm=0,prop1=32..}] prop1 -32
give @a[scores={Edisarm=0,prop1=16..}] ender_pearl 16
scoreboard players add @a[scores={Edisarm=0,prop1=16..}] prop1 -16
give @a[scores={Edisarm=0,prop1=8..}] ender_pearl 8
scoreboard players add @a[scores={Edisarm=0,prop1=8..}] prop1 -8
give @a[scores={Edisarm=0,prop1=4..}] ender_pearl 4
scoreboard players add @a[scores={Edisarm=0,prop1=4..}] prop1 -4
give @a[scores={Edisarm=0,prop1=2..}] ender_pearl 2
scoreboard players add @a[scores={Edisarm=0,prop1=2..}] prop1 -2
give @a[scores={Edisarm=0,prop1=1..}] ender_pearl 1
scoreboard players add @a[scores={Edisarm=0,prop1=1..}] prop1 -1
give @a[scores={Edisarm=0,prop2=128..}] snowball 128
scoreboard players add @a[scores={Edisarm=0,prop2=128..}] prop2 -128
give @a[scores={Edisarm=0,prop2=64..}] snowball 64
scoreboard players add @a[scores={Edisarm=0,prop2=64..}] prop2 -64
give @a[scores={Edisarm=0,prop2=32..}] snowball 32
scoreboard players add @a[scores={Edisarm=0,prop2=32..}] prop2 -32
give @a[scores={Edisarm=0,prop2=16..}] snowball 16
scoreboard players add @a[scores={Edisarm=0,prop2=16..}] prop2 -16
give @a[scores={Edisarm=0,prop2=8..}] snowball 8
scoreboard players add @a[scores={Edisarm=0,prop2=8..}] prop2 -8
give @a[scores={Edisarm=0,prop2=4..}] snowball 4
scoreboard players add @a[scores={Edisarm=0,prop2=4..}] prop2 -4
give @a[scores={Edisarm=0,prop2=2..}] snowball 2
scoreboard players add @a[scores={Edisarm=0,prop2=2..}] prop2 -2
give @a[scores={Edisarm=0,prop2=1..}] snowball 1
scoreboard players add @a[scores={Edisarm=0,prop2=1..}] prop2 -1
give @a[scores={Edisarm=0,prop3=128..}] egg 128
scoreboard players add @a[scores={Edisarm=0,prop3=128..}] prop3 -128
give @a[scores={Edisarm=0,prop3=64..}] egg 64
scoreboard players add @a[scores={Edisarm=0,prop3=64..}] prop3 -64
give @a[scores={Edisarm=0,prop3=32..}] egg 32
scoreboard players add @a[scores={Edisarm=0,prop3=32..}] prop3 -32
give @a[scores={Edisarm=0,prop3=16..}] egg 16
scoreboard players add @a[scores={Edisarm=0,prop3=16..}] prop3 -16
give @a[scores={Edisarm=0,prop3=8..}] egg 8
scoreboard players add @a[scores={Edisarm=0,prop3=8..}] prop3 -8
give @a[scores={Edisarm=0,prop3=4..}] egg 4
scoreboard players add @a[scores={Edisarm=0,prop3=4..}] prop3 -4
give @a[scores={Edisarm=0,prop3=2..}] egg 2
scoreboard players add @a[scores={Edisarm=0,prop3=2..}] prop3 -2
give @a[scores={Edisarm=0,prop3=1..}] egg 1
scoreboard players add @a[scores={Edisarm=0,prop3=1..}] prop3 -1

#重置计分板列表， 减少计分板占用
execute as @a[scores={Edisarm=0}] run scoreboard players reset * prop1
execute as @a[scores={Edisarm=0}] run scoreboard players reset * prop2
execute as @a[scores={Edisarm=0}] run scoreboard players reset * prop3
scoreboard players reset @a[scores={Edisarm=0}] Edisarm

#防止神犬
kill @a[hasitem={item=ender_pearl,quantity=256..}]
kill @a[hasitem={item=snowball,quantity=256..}]
kill @a[hasitem={item=egg,quantity=256..}]