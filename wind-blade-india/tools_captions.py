"""Caption phrases transcribed from the reference (word, start s, highlighted)."""
import json
H = set("giant wind turbine blade mountain lifter first sharp turn tip swings smashes house hydraulic arm lifts sky rooftops without touching sail tips over ring root turns thin edge slips right past stay wheels spinner not mistake measures roll big horn sandwich oversize sign seventy meters congratulations".split())
NOT_H = {("right", "through"), }
P = [
 [("If",0.0),("you",0.25),("haul",0.25)],
 [("a",0.5),("giant",0.75),("wind",1.0)],
 [("turbine",1.25),("blade",1.75),("up",2.0)],
 [("a",2.25),("mountain",2.5),("road",2.75)],
 [("you",3.5),("have",3.75),("a",3.75)],
 [("blade",4.0),("lifter",4.25)],
 [("But",5.0),("at",5.0),("the",5.25)],
 [("first",5.5),("sharp",5.5),("turn",6.0)],
 [("the",6.75),("tip",6.75),("swings",7.0)],
 [("out",7.25),("and",7.75),("smashes",8.0)],
 [("right*",8.25),("through",8.75),("a",9.0)],
 [("house",9.25)],
 [("So",9.75),("you",10.25),("put",10.5)],
 [("a",10.75),("hydraulic",10.75),("arm",11.25)],
 [("on",11.75),("the",11.75),("back",11.75)],
 [("that",12.25),("lifts",12.25),("the",12.75)],
 [("blade",13.0),("up",13.25),("toward",13.5)],
 [("the",13.75),("sky",14.0)],
 [("This",14.75),("is",15.0),("a",15.25)],
 [("blade",15.5),("lifter",15.75)],
 [("Now",16.5),("the*",16.75),("blade*",16.75)],
 [("swings",17.25),("over",17.5),("the",17.75)],
 [("rooftops",18.0)],
 [("and",18.5),("you",18.75),("take",19.0)],
 [("the*",19.25),("turn*",19.25),("without",19.5)],
 [("touching",20.0),("a",20.5),("thing",20.5)],
 [("But",21.25),("standing",21.25),("up",21.75)],
 [("the",22.25),("blade*",22.5),("catches",22.75)],
 [("the",23.0),("wind",23.25),("like",23.5)],
 [("a",23.75),("sail",23.75)],
 [("and",24.25),("your",24.75),("whole",24.75)],
 [("truck",25.0),("tips",25.25),("over",25.75)],
 [("So",26.5),("you",26.75)],
 [("a",27.25),("ring",27.5),("to",27.75)],
 [("the",28.0),("root",28.0),("that",28.25)],
 [("turns",28.5),("the",28.75),("blade*",29.0)],
 [("so",29.25),("its",29.75),("thin",29.75)],
 [("edge",30.25),("faces",30.5),("the",31.0)],
 [("wind",31.25)],
 [("Now",31.75),("the",32.0),("wind*",32.25)],
 [("slips",32.5),("right",32.75),("past",33.25)],
 [("the",33.5),("blade*",33.75)],
 [("and",34.0),("you",34.25),("stay",34.5)],
 [("on",34.75),("your",35.0),("wheels",35.0)],
 [("And",35.75),("that",36.0)],
 [("spinner",36.25),("on",36.75),("the",36.75)],
 [("tip",37.0)],
 [("It's",37.75),("not",37.75)],
 [("mistake",38.0)],
 [("It",38.75),("measures",39.0),("the",39.25)],
 [("wind",39.75)],
 [("so",40.0),("you",40.5),("know",40.5)],
 [("when",40.75),("to",41.0),("roll",41.25)],
 [("the",41.5),("blade*",41.5)],
 [("Add",42.25),("a",42.5),("big",42.5)],
 [("horn",42.75)],
 [("a",43.25),("sandwich",43.5)],
 [("and",44.0),("an",44.25),("oversize",44.25)],
 [("sign",44.75)],
 [("Real",45.75),("trucks",45.75),("like",46.0)],
 [("this",46.25),("carry",46.5),("blades*",46.75)],
 [("longer",47.25),("than",47.5),("seventy",48.0)],
 [("meters",48.25),("through",48.75),("the",49.0)],
 [("mountains",49.25)],
 [("Congratulations",50.0)],
 [("you",51.25),("have",51.5),("built",51.75)],
 [("a",52.0),("blade",52.25),("lifter",52.75)],
]
out = []
for i, ph in enumerate(P):
    end = P[i + 1][0][1] if i + 1 < len(P) else 53.73
    words = []
    for w, t in ph:
        plain = w.rstrip("*")
        hl = (plain.lower().strip("'s") in H or plain.lower() in H) and not w.endswith("*")
        if plain == "It's": hl = False
        words.append(dict(w=plain, t=t, hl=hl))
    out.append(dict(start=ph[0][1], end=end, words=words))
json.dump(out, open("remotion/captions.json", "w"), indent=0)
print(len(out), "phrases")
