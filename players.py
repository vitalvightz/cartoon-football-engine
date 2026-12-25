import random
from utils import clamp

# name, position, overall; traits alter action selection or execution.
ROSTERS = {
'Omnitrix': 'Ben 10:ST:94,Heatblast:ST:89,Gwen:AM:92,XLR8:LM:90,Upgrade:CM:88,Grey Matter:CM:86,Stinkfly:RM:79,Four Arms:CB:91,Diamondhead:CB:92,Kevin:CB:88,Cannonbolt:GK:87',
'Titans': 'Starfire:ST:92,Beast Boy:ST:88,Kid Flash:LM:90,Robin:CM:89,Raven:AM:94,Jinx:CM:85,Speedy:RM:83,Terra:CB:86,Cyborg:CB:91,Bumblebee:CB:84,Aqualad:GK:83',
'Horrid Henry': 'Henry:ST:79,Rude Ralph:LM:72,Clever Clare:CM:76,Margaret:CM:78,Perfect Peter:CM:70,Sour Susan:RM:65,Gorgeous Gurinder:LB:61,Moody Mike:CB:63,Aerobic Al:CB:74,Anxious Andrew:RB:49,Brainy Brian:GK:55',
'Peppa Pig': 'Suzy Sheep:LW:72,Peppa:ST:78,Rebecca Rabbit:RW:75,Pedro Pony:CM:56,Miss Rabbit:AM:94,Mummy Pig:CM:85,Danny Dog:LB:74,Daddy Pig:CB:73,Grandpa Pig:CB:81,Emily Elephant:RB:76,Grampy Rabbit:GK:84',
'Bikini Bottom': 'Larry:LW:87,SpongeBob:ST:93,Sandy:RW:91,Plankton:CM:81,Pearl:AM:76,Squidward:CM:64,Gary:LB:75,Patrick:CB:35,Mrs Puff:CB:78,Karen:RB:88,Flying Dutchman:GK:90',
'Cul-de-sac': 'Eddy:ST:76,Kevin:ST:82,Nazz:LM:74,Double D:CM:91,Sarah:CM:70,Marie Kanker:RM:72,Lee Kanker:LB:71,Ed:CB:84,Rolf:CB:85,May Kanker:RB:64,Jimmy:GK:38',
'Elmore': 'Darwin:LW:84,Gumball:ST:86,Penny:RW:87,Bobert:CM:90,Anais:AM:92,Mr Small:CM:73,Tobias:LB:68,Tina Rex:CB:89,Hector:CB:91,Carrie:RB:83,Richard:GK:76',
'Danville': 'Perry:ST:94,Isabella:LW:85,Phineas:AM:93,Candace:RW:72,Ferb:DM:93,Baljeet:DM:84,Stacy:LB:74,Buford:CB:82,Doofenshmirtz:CB:88,Vanessa:RB:81,Norm:GK:89',
'The Park': 'Rigby:LW:74,Pops:ST:94,Death:RW:91,Mordecai:CM:82,Techmo:AM:87,Eileen:CM:80,Margaret:LB:76,Skips:CB:93,Muscle Man:CB:85,Hi Five Ghost:RB:79,Gary:GK:90',
'Land of Ooo': 'Marceline:LW:92,Finn:ST:93,Flame Princess:RW:89,Ice King:CM:84,Jake:AM:94,BMO:CM:79,Lady Rainicorn:LB:85,Billy:CB:91,Lich:CB:94,Huntress Wizard:RB:86,Magic Man:GK:86',
"Survey Corps": "Levi:RW:97,Eren:ST:90,Mikasa:LW:95,Armin:AM:89,Hange:CM:86,Jean:CM:85,Sasha:LB:82,Reiner:CB:91,Annie:CB:90,Connie:RB:77,Zeke:GK:94",
"Blue Lock": "Rin:ST:96,Bachira:LW:91,Isagi:AM:94,Nagi:RW:91,Reo:DM:89,Karasu:DM:87,Chigiri:LB:90,Aiku:CB:92,Niko:CB:85,Yukimiya:RB:86,Gagamaru:GK:89",
"Raimon": "Axel:ST:97,Shawn:ST:95,Nathan:LM:90,Jude:CM:96,Erik:CM:92,Bobby:RM:85,Tod:LB:77,Jack:CB:87,Scotty:CB:81,Jim:RB:68,Mark:GK:95",
"Galactik Football": "D'Jok:ST:96,Micro-Ice:LW:90,Sinedd:RW:95,Rocket:AM:97,Tia:CM:94,Mark:CM:86,Mei:LB:91,Thran:CB:88,Luur:CB:94,Lun-Zia:RB:90,Ahito:GK:91",
"Naruto": "Naruto:ST:89,Rock Lee:LW:84,Minato:AM:88,Sasuke:RW:90,Shikamaru:DM:83,Kakashi:DM:87,Neji:LB:81,Choji:CB:76,Might Guy:CB:84,Kiba:RB:76,Gaara:GK:86",
"Dragon Ball": "Gohan:LW:85,Goku:ST:92,Vegeta:RW:90,Trunks:CM:82,Frieza:AM:88,Krillin:CM:76,Android 18:LB:80,Piccolo:CB:86,Android 16:CB:78,Yamcha:RB:68,Tien:GK:77",
"Sonic": "Sonic:LW:89,Silver:ST:82,Shadow:RW:88,Amy:CM:72,Tails:AM:81,Rouge:CM:76,Blaze:LB:79,Knuckles:CB:84,Vector:CB:72,Espio:RB:74,Big:GK:65",
"Kung Fu Panda": "Monkey:LW:76,Po:ST:85,Tai Lung:RW:88,Mantis:CM:72,Shifu:AM:84,Tigress:CM:85,Crane:LB:73,Ox:CB:70,Master Rhino:CB:79,Croc:RB:66,Li Shan:GK:64",
"Looney Tunes": "Bugs Bunny:ST:85,Taz:ST:77,Road Runner:LM:82,Coyote:CM:72,Daffy:CM:70,Speedy:RM:78,Lola:LB:79,Foghorn:CB:74,Sam:CB:63,Sylvester:RB:64,Barnyard Dawg:GK:64",
"Springfield": "Bart:ST:77,Nelson:ST:74,Otto:LM:66,Lisa:CM:78,Marge:CM:70,Apu:RM:72,Flanders:LB:75,Willie:CB:81,Wolfcastle:CB:80,Moe:RB:63,Carl:GK:64"
}
TRAITS={'Omnitrix/Ben 10': 'flair inconsistent', 'Omnitrix/Heatblast': 'power longshot', 'Omnitrix/Gwen': 'vision composed', 'Omnitrix/XLR8': 'rapid dribbler', 'Omnitrix/Upgrade': 'vision adaptable', 'Omnitrix/Grey Matter': 'vision composed', 'Omnitrix/Stinkfly': 'rapid crosser', 'Omnitrix/Four Arms': 'aerial physical', 'Omnitrix/Diamondhead': 'physical blocker', 'Omnitrix/Kevin': 'physical aggressive', 'Omnitrix/Cannonbolt': 'consistent reflexes', 'Titans/Starfire': 'power rapid', 'Titans/Beast Boy': 'flair adaptable', 'Titans/Kid Flash': 'rapid dribbler', 'Titans/Robin': 'leader press', 'Titans/Raven': 'composed vision', 'Titans/Jinx': 'flair longshot', 'Titans/Speedy': 'crosser vision', 'Titans/Terra': 'blocker inconsistent', 'Titans/Cyborg': 'physical leader', 'Titans/Bumblebee': 'rapid press', 'Titans/Aqualad': 'reflexes composed', 'Horrid Henry/Henry': 'argues flair', 'Horrid Henry/Rude Ralph': 'flair inconsistent', 'Horrid Henry/Clever Clare': 'vision composed', 'Horrid Henry/Margaret': 'argues aggressive', 'Horrid Henry/Perfect Peter': 'composed consistent', 'Horrid Henry/Sour Susan': 'aggressive press', 'Horrid Henry/Gorgeous Gurinder': 'crosser flair', 'Horrid Henry/Moody Mike': 'aggressive blocker', 'Horrid Henry/Aerobic Al': 'tireless physical', 'Horrid Henry/Anxious Andrew': 'nervous distracted', 'Horrid Henry/Brainy Brian': 'vision nervous', 'Peppa Pig/Suzy Sheep': 'press argues', 'Peppa Pig/Peppa': 'flair press', 'Peppa Pig/Rebecca Rabbit': 'crosser consistent', 'Peppa Pig/Pedro Pony': 'distracted slow', 'Peppa Pig/Miss Rabbit': 'tireless adaptable', 'Peppa Pig/Mummy Pig': 'leader composed', 'Peppa Pig/Danny Dog': 'press rapid', 'Peppa Pig/Daddy Pig': 'physical distracted', 'Peppa Pig/Grandpa Pig': 'leader aerial', 'Peppa Pig/Emily Elephant': 'physical aerial', 'Peppa Pig/Grampy Rabbit': 'reflexes leader', 'Bikini Bottom/Larry': 'physical rapid', 'Bikini Bottom/SpongeBob': 'press tireless', 'Bikini Bottom/Sandy': 'physical tireless', 'Bikini Bottom/Plankton': 'vision flair', 'Bikini Bottom/Pearl': 'aerial physical', 'Bikini Bottom/Squidward': 'lazy longshot', 'Bikini Bottom/Gary': 'slow composed', 'Bikini Bottom/Patrick': 'distracted physical', 'Bikini Bottom/Mrs Puff': 'blocker nervous', 'Bikini Bottom/Karen': 'vision consistent', 'Bikini Bottom/Flying Dutchman': 'reflexes inconsistent', 'Cul-de-sac/Eddy': 'flair argues', 'Cul-de-sac/Kevin': 'rapid power', 'Cul-de-sac/Nazz': 'composed crosser', 'Cul-de-sac/Double D': 'vision composed', 'Cul-de-sac/Sarah': 'aggressive argues', 'Cul-de-sac/Marie Kanker': 'flair press', 'Cul-de-sac/Lee Kanker': 'physical aggressive', 'Cul-de-sac/Ed': 'physical distracted', 'Cul-de-sac/Rolf': 'tireless physical', 'Cul-de-sac/May Kanker': 'nervous crosser', 'Cul-de-sac/Jimmy': 'nervous reflexes', 'Elmore/Darwin': 'press composed', 'Elmore/Gumball': 'flair inconsistent', 'Elmore/Penny': 'adaptable dribbler', 'Elmore/Bobert': 'consistent vision', 'Elmore/Anais': 'vision composed', 'Elmore/Mr Small': 'flair inconsistent', 'Elmore/Tobias': 'flair distracted', 'Elmore/Tina Rex': 'physical aggressive', 'Elmore/Hector': 'aerial physical', 'Elmore/Carrie': 'composed blocker', 'Elmore/Richard': 'lazy distracted', 'Danville/Perry': 'consistent composed', 'Danville/Isabella': 'press crosser', 'Danville/Phineas': 'vision flair', 'Danville/Candace': 'argues nervous', 'Danville/Ferb': 'vision composed', 'Danville/Baljeet': 'vision nervous', 'Danville/Stacy': 'composed crosser', 'Danville/Buford': 'physical aggressive', 'Danville/Doofenshmirtz': 'inconsistent flair', 'Danville/Vanessa': 'composed blocker', 'Danville/Norm': 'consistent reflexes', 'The Park/Rigby': 'lazy inconsistent', 'The Park/Pops': 'composed power', 'The Park/Death': 'composed rapid', 'The Park/Mordecai': 'flair nervous', 'The Park/Techmo': 'vision consistent', 'The Park/Eileen': 'vision composed', 'The Park/Margaret': 'crosser composed', 'The Park/Skips': 'blocker composed', 'The Park/Muscle Man': 'physical aggressive', 'The Park/Hi Five Ghost': 'rapid blocker', 'The Park/Gary': 'reflexes composed', 'Land of Ooo/Marceline': 'flair dribbler', 'Land of Ooo/Finn': 'press leader', 'Land of Ooo/Flame Princess': 'power aggressive', 'Land of Ooo/Ice King': 'inconsistent longshot', 'Land of Ooo/Jake': 'flair adaptable', 'Land of Ooo/BMO': 'vision consistent', 'Land of Ooo/Lady Rainicorn': 'crosser rapid', 'Land of Ooo/Billy': 'physical leader', 'Land of Ooo/Lich': 'physical aggressive', 'Land of Ooo/Huntress Wizard': 'composed blocker', 'Land of Ooo/Magic Man': 'inconsistent flair'}
TRAITS.update({
"Omnitrix/Wildmutt": "rapid aggressive",
"Omnitrix/Buzzshock": "rapid flair",
"Omnitrix/Blitzwolfer": "power rapid",
"Omnitrix/Ghostfreak": "vision flair",
"Omnitrix/Ripjaws": "power physical",
"Omnitrix/Wildvine": "blocker adaptable",
"Omnitrix/Ditto": "teamwork reflexes",
"Titans/Wonder Girl": "physical aerial",
"Titans/Jericho": "vision composed",
"Titans/Mas y Menos": "rapid teamwork",
"Titans/Argent": "blocker composed",
"Titans/Red Star": "power physical",
"Titans/Hot Spot": "power flair",
"Titans/Herald": "vision reflexes",
"Horrid Henry/Weepy William": "inconsistent reflexes",
"Horrid Henry/Spotless Sam": "consistent blocker",
"Horrid Henry/Goody Goody Gordon": "consistent teamwork",
"Horrid Henry/Stuck-up Steve": "flair aggressive",
"Horrid Henry/Tidy Ted": "consistent blocker",
"Horrid Henry/Lazy Linda": "lazy composed",
"Horrid Henry/Greedy Graham": "physical aggressive",
"Peppa Pig/Mr Bull": "physical blocker",
"Peppa Pig/Dr Hamster": "composed reflexes",
"Peppa Pig/Mr Potato": "flair leader",
"Peppa Pig/Freddy Fox": "rapid press",
"Peppa Pig/Candy Cat": "rapid flair",
"Peppa Pig/George": "inconsistent flair",
"Peppa Pig/Mr Dinosaur": "lazy blocker",
"Bikini Bottom/Mermaid Man": "leader physical",
"Bikini Bottom/Barnacle Boy": "blocker composed",
"Bikini Bottom/Man Ray": "power aggressive",
"Bikini Bottom/Dirty Bubble": "aerial blocker",
"Bikini Bottom/Patchy": "flair inconsistent",
"Bikini Bottom/King Neptune": "power leader",
"Bikini Bottom/Old Man Jenkins": "composed inconsistent",
"Cul-de-sac/Jonny": "flair adaptable",
"Cul-de-sac/Plank": "lazy blocker",
"Cul-de-sac/Victor": "physical aerial",
"Cul-de-sac/Wilfred": "physical blocker",
"Cul-de-sac/Gertrude": "press physical",
"Cul-de-sac/Nana": "composed leader",
"Cul-de-sac/Jib": "rapid inconsistent",
"Elmore/Rob": "vision adaptable",
"Elmore/Larry": "tireless reflexes",
"Elmore/Banana Joe": "flair inconsistent",
"Elmore/Principal Brown": "leader inconsistent",
"Elmore/Miss Simian": "vision aggressive",
"Elmore/Rocky": "composed blocker",
"Elmore/Sussie": "flair inconsistent",
"Danville/Jeremy": "composed teamwork",
"Danville/Ginger": "rapid press",
"Danville/Major Monogram": "leader reflexes",
"Danville/Carl": "vision consistent",
"Danville/Monty": "physical blocker",
"Danville/Irving": "vision inconsistent",
"Danville/Coltrane": "flair composed",
"The Park/Anti-Pops": "power aggressive",
"The Park/Guardians of Eternal Youth": "aerial reflexes",
"The Park/Thomas": "vision composed",
"The Park/Party Horse": "rapid flair",
"The Park/CJ": "power rapid",
"The Park/The Hammer": "physical blocker",
"The Park/Muscle Dad": "physical leader",
"Land of Ooo/Prismo": "vision composed",
"Land of Ooo/Death": "physical composed",
"Land of Ooo/Peppermint Butler": "vision reflexes",
"Land of Ooo/Susan Strong": "physical blocker",
"Land of Ooo/Lemongrab": "aggressive inconsistent",
"Land of Ooo/LSP": "flair lazy",
"Land of Ooo/Tree Trunks": "composed consistent",
"Omnitrix/Way Big": "physical aerial",
"Omnitrix/Swampfire": "power tireless",
"Titans/Blackfire": "rapid aggressive",
"Titans/Ravager": "rapid blocker",
"Horrid Henry/Prissy Polly": "argues consistent",
"Peppa Pig/Gerald Giraffe": "aerial blocker",
"Peppa Pig/Zoe Zebra": "consistent press",
"Bikini Bottom/Mr Krabs": "physical leader",
"Bikini Bottom/Bubble Bass": "physical lazy",
"Cul-de-sac/Eddy's Brother": "physical aggressive",
"Elmore/Nicole": "rapid physical",
"Elmore/Banana Barbara": "vision composed",
"Danville/Linda": "composed consistent",
"Danville/Lawrence": "composed blocker",
"The Park/Benson": "leader aggressive",
"The Park/Audrey": "composed consistent",
"Land of Ooo/Princess Bubblegum": "vision leader",
"Land of Ooo/Fionna": "rapid press",
"Land of Ooo/Cake": "adaptable rapid",
"Survey Corps/Erwin": "leader vision",
"Survey Corps/Moblit": "press consistent",
"Survey Corps/Floch": "aggressive blocker",
"Blue Lock/Kurona": "rapid press",
"Blue Lock/Tokimitsu": "physical tireless",
"Blue Lock/Zantetsu": "rapid power",
"Blue Lock/Nanase": "press adaptable",
"Raimon/Silvia": "leader composed",
"Raimon/Caleb": "vision aggressive",
"Raimon/Archer": "physical blocker",
"Galactik Football/Clamp": "vision composed",
"Galactik Football/Bleylock": "aggressive vision",
"Naruto/Madara": "physical composed",
"Naruto/Obito": "adaptable vision",
"Naruto/Tenten": "crosser consistent",
"Dragon Ball/Beerus": "power composed",
"Dragon Ball/Whis": "vision composed",
"Sonic/Chaos": "physical adaptable",
"Sonic/Wave": "vision flair",
"Kung Fu Panda/Master Bear": "physical blocker",
"Kung Fu Panda/Master Chicken": "rapid press",
"Looney Tunes/Pepe Le Pew": "flair inconsistent",
"Looney Tunes/Henery Hawk": "aggressive press",
"Springfield/Jimbo": "aggressive physical",
"Springfield/Martin Prince": "vision composed",
"Dragon Ball/Gohan": "composed physical",
"Dragon Ball/Goku": "tireless rapid",
"Dragon Ball/Vegeta": "power aggressive",
"Dragon Ball/Trunks": "rapid composed",
"Dragon Ball/Frieza": "flair composed",
"Dragon Ball/Krillin": "press composed",
"Dragon Ball/Android 18": "consistent rapid",
"Dragon Ball/Piccolo": "leader blocker",
"Dragon Ball/Android 16": "physical blocker",
"Dragon Ball/Yamcha": "inconsistent rapid",
"Dragon Ball/Tien": "reflexes composed",
"Dragon Ball/Cell": "adaptable flair",
"Dragon Ball/Broly": "physical aggressive",
"Dragon Ball/Android 17": "tireless consistent",
"Dragon Ball/Majin Buu": "flair inconsistent",
"Dragon Ball/Goten": "rapid flair",
"Dragon Ball/Videl": "press tireless",
"Dragon Ball/Chiaotzu": "composed reflexes",
"Sonic/Sonic": "rapid dribbler",
"Sonic/Silver": "vision composed",
"Sonic/Shadow": "rapid power",
"Sonic/Amy": "press aggressive",
"Sonic/Tails": "vision composed",
"Sonic/Rouge": "flair vision",
"Sonic/Blaze": "rapid composed",
"Sonic/Knuckles": "physical blocker",
"Sonic/Vector": "physical leader",
"Sonic/Espio": "rapid blocker",
"Sonic/Big": "slow distracted",
"Sonic/Metal Sonic": "rapid consistent",
"Sonic/Jet": "rapid flair",
"Sonic/Omega": "physical aggressive",
"Sonic/Cream": "composed press",
"Sonic/Charmy": "rapid distracted",
"Sonic/Tangle": "press adaptable",
"Sonic/Storm": "physical reflexes",
"Kung Fu Panda/Monkey": "flair dribbler",
"Kung Fu Panda/Po": "physical adaptable",
"Kung Fu Panda/Tai Lung": "rapid aggressive",
"Kung Fu Panda/Mantis": "rapid press",
"Kung Fu Panda/Shifu": "vision composed",
"Kung Fu Panda/Tigress": "physical leader",
"Kung Fu Panda/Crane": "aerial crosser",
"Kung Fu Panda/Ox": "physical blocker",
"Kung Fu Panda/Master Rhino": "physical leader",
"Kung Fu Panda/Croc": "blocker composed",
"Kung Fu Panda/Li Shan": "physical distracted",
"Kung Fu Panda/Kai": "physical aggressive",
"Kung Fu Panda/Lord Shen": "vision flair",
"Kung Fu Panda/Zhen": "rapid dribbler",
"Kung Fu Panda/Viper": "flair composed",
"Kung Fu Panda/Chameleon": "adaptable flair",
"Kung Fu Panda/Mei Mei": "flair inconsistent",
"Kung Fu Panda/Mr Ping": "composed reflexes",
"Looney Tunes/Bugs Bunny": "flair composed",
"Looney Tunes/Taz": "physical aggressive",
"Looney Tunes/Road Runner": "rapid tireless",
"Looney Tunes/Coyote": "vision inconsistent",
"Looney Tunes/Daffy": "flair inconsistent",
"Looney Tunes/Speedy": "rapid dribbler",
"Looney Tunes/Lola": "rapid press",
"Looney Tunes/Foghorn": "aerial leader",
"Looney Tunes/Sam": "aggressive argues",
"Looney Tunes/Sylvester": "rapid inconsistent",
"Looney Tunes/Barnyard Dawg": "reflexes press",
"Looney Tunes/Marvin": "vision composed",
"Looney Tunes/Elmer Fudd": "physical distracted",
"Looney Tunes/Tweety": "rapid flair",
"Looney Tunes/Gossamer": "physical blocker",
"Looney Tunes/Michigan J Frog": "flair inconsistent",
"Looney Tunes/Witch Hazel": "vision flair",
"Looney Tunes/Porky": "nervous composed",
"Springfield/Bart": "flair inconsistent",
"Springfield/Nelson": "physical aggressive",
"Springfield/Otto": "flair lazy",
"Springfield/Lisa": "vision composed",
"Springfield/Marge": "leader composed",
"Springfield/Apu": "tireless press",
"Springfield/Flanders": "consistent press",
"Springfield/Willie": "physical aggressive",
"Springfield/Wolfcastle": "physical blocker",
"Springfield/Moe": "aggressive argues",
"Springfield/Carl": "composed reflexes",
"Springfield/Homer": "lazy physical",
"Springfield/Sideshow Bob": "vision aggressive",
"Springfield/Krusty": "flair inconsistent",
"Springfield/Milhouse": "nervous press",
"Springfield/Barney": "lazy distracted",
"Springfield/Lenny": "consistent composed",
"Springfield/Wiggum": "lazy distracted",
"Naruto/Naruto": "tireless press",
"Naruto/Rock Lee": "rapid tireless",
"Naruto/Minato": "rapid composed",
"Naruto/Sasuke": "flair aggressive",
"Naruto/Shikamaru": "vision lazy",
"Naruto/Kakashi": "vision adaptable",
"Naruto/Neji": "vision blocker",
"Naruto/Choji": "physical aerial",
"Naruto/Might Guy": "tireless physical",
"Naruto/Kiba": "rapid aggressive",
"Naruto/Gaara": "reflexes composed",
"Naruto/Itachi": "vision composed",
"Naruto/Sakura": "physical press",
"Naruto/Hinata": "vision composed",
"Naruto/Sai": "flair consistent",
"Naruto/Killer Bee": "power flair",
"Naruto/Yamato": "blocker composed",
"Naruto/Shino": "consistent composed",
"Survey Corps/Bertholdt": "aerial reflexes",
"Survey Corps/Pieck": "vision composed",
"Survey Corps/Porco": "rapid aggressive",
"Survey Corps/Ymir": "rapid flair",
"Survey Corps/Historia": "consistent composed",
"Survey Corps/Marco": "leader composed",
"Survey Corps/Kenny": "rapid composed",
"Galactik Football/Yuki": "reflexes rapid",
"Galactik Football/Kernor": "reflexes aerial",
"Galactik Football/Nikki 4": "power rapid",
"Galactik Football/Warren": "power vision",
"Galactik Football/Stevens": "press consistent",
"Galactik Football/Artegor": "power aggressive",
"Galactik Football/Corso": "physical blocker",
"Raimon/Darren": "reflexes composed",
"Raimon/Kevin": "power aggressive",
"Raimon/Xavier": "power vision",
"Raimon/Austin": "rapid flair",
"Raimon/Hurley": "physical press",
"Raimon/Jordan": "rapid dribbler",
"Raimon/Thor": "physical aerial",
"Blue Lock/Shidou": "power aggressive",
"Blue Lock/Barou": "power dribbler",
"Blue Lock/Kunigami": "power physical",
"Blue Lock/Otoya": "rapid dribbler",
"Blue Lock/Aryu": "aerial blocker",
"Blue Lock/Hiori": "vision composed",
"Blue Lock/Fukaku": "reflexes composed",
"Survey Corps/Levi": "rapid composed",
"Survey Corps/Eren": "power aggressive",
"Survey Corps/Mikasa": "rapid consistent",
"Survey Corps/Armin": "vision composed",
"Survey Corps/Hange": "vision flair",
"Survey Corps/Jean": "leader composed",
"Survey Corps/Sasha": "rapid press",
"Survey Corps/Reiner": "physical aerial",
"Survey Corps/Annie": "blocker composed",
"Survey Corps/Connie": "rapid distracted",
"Survey Corps/Zeke": "vision reflexes",
"Blue Lock/Rin": "power composed",
"Blue Lock/Bachira": "flair dribbler",
"Blue Lock/Isagi": "vision adaptable",
"Blue Lock/Nagi": "flair lazy",
"Blue Lock/Reo": "adaptable vision",
"Blue Lock/Karasu": "vision blocker",
"Blue Lock/Chigiri": "rapid dribbler",
"Blue Lock/Aiku": "leader blocker",
"Blue Lock/Niko": "vision blocker",
"Blue Lock/Yukimiya": "dribbler rapid",
"Blue Lock/Gagamaru": "reflexes aerial",
"Raimon/Axel": "power composed",
"Raimon/Shawn": "rapid adaptable",
"Raimon/Nathan": "rapid crosser",
"Raimon/Jude": "vision leader",
"Raimon/Erik": "flair dribbler",
"Raimon/Bobby": "press consistent",
"Raimon/Tod": "rapid press",
"Raimon/Jack": "physical blocker",
"Raimon/Scotty": "press blocker",
"Raimon/Jim": "composed blocker",
"Raimon/Mark": "leader reflexes",
"Galactik Football/D'Jok": "power flair",
"Galactik Football/Micro-Ice": "rapid dribbler",
"Galactik Football/Sinedd": "power aggressive",
"Galactik Football/Rocket": "vision leader",
"Galactik Football/Tia": "vision composed",
"Galactik Football/Mark": "press consistent",
"Galactik Football/Mei": "rapid blocker",
"Galactik Football/Thran": "physical blocker",
"Galactik Football/Luur": "physical blocker",
"Galactik Football/Lun-Zia": "rapid blocker",
"Galactik Football/Ahito": "reflexes composed"})
FIRST=[('Omnitrix','Titans',['Ben 10','Four Arms'],['Starfire','Raven']),('Horrid Henry','Peppa Pig',['Henry'],['Miss Rabbit','Miss Rabbit','Peppa']),('Bikini Bottom','Cul-de-sac',['SpongeBob','SpongeBob','Sandy'],['Kevin']),('Elmore','Danville',['Gumball','Darwin'],['Perry','Ferb','Perry']),('The Park','Land of Ooo',['Pops','Pops'],['Finn','Marceline'])]
PROFILE_ROWS=[[94, 88, 65, 89, 82, 76, 88, 77, 15, 12, 11, 10, 17, 8, 19, 18, 8], [91, 78, 52, 84, 77, 70, 83, 75, 15, 14, 13, 12, 15, 8, 13, 15, 8], [80, 96, 72, 78, 55, 48, 87, 97, 15, 17, 18, 17, 17, 7, 17, 17, 3], [78, 77, 60, 99, 48, 45, 89, 81, 15, 15, 15, 15, 15, 8, 14, 16, 4], [72, 94, 83, 76, 75, 65, 86, 94, 15, 17, 17, 16, 15, 5, 19, 15, 4], [48, 96, 65, 49, 20, 18, 73, 99, 15, 17, 17, 18, 16, 7, 18, 16, 2], [67, 79, 59, 91, 52, 55, 82, 72, 15, 13, 13, 14, 12, 9, 15, 13, 5], [72, 68, 94, 78, 99, 96, 88, 74, 15, 16, 16, 14, 17, 5, 13, 16, 8], [59, 76, 96, 70, 96, 93, 90, 89, 15, 18, 18, 17, 17, 3, 14, 16, 4], [72, 76, 89, 82, 94, 86, 85, 76, 15, 13, 12, 9, 16, 7, 16, 17, 12], [25, 70, 45, 76, 88, 80, 85, 82, 90, 17, 16, 17, 16, 5, 13, 14, 3], [94, 84, 64, 95, 97, 88, 92, 83, 15, 16, 17, 16, 18, 5, 15, 17, 4], [86, 80, 66, 88, 83, 82, 85, 76, 15, 12, 12, 13, 15, 7, 19, 15, 5], [79, 83, 65, 99, 58, 54, 91, 84, 15, 15, 15, 15, 16, 8, 15, 16, 4], [79, 91, 88, 87, 72, 70, 93, 96, 15, 17, 19, 15, 18, 8, 17, 19, 5], [87, 97, 83, 81, 68, 72, 87, 98, 15, 17, 18, 17, 19, 6, 17, 16, 3], [84, 86, 66, 82, 58, 55, 81, 82, 15, 14, 14, 13, 15, 8, 15, 15, 7], [74, 87, 72, 85, 66, 65, 84, 85, 15, 15, 16, 15, 15, 8, 14, 16, 5], [65, 77, 89, 75, 82, 83, 81, 76, 15, 11, 12, 10, 15, 9, 14, 15, 8], [65, 86, 94, 77, 97, 91, 92, 90, 15, 18, 18, 16, 18, 4, 17, 17, 5], [60, 78, 86, 91, 61, 65, 89, 86, 15, 16, 17, 16, 15, 7, 15, 16, 4], [25, 72, 45, 80, 75, 75, 84, 85, 85, 16, 17, 17, 16, 7, 14, 15, 3], [81, 68, 43, 79, 55, 48, 77, 54, 15, 10, 5, 5, 13, 9, 13, 16, 15], [68, 68, 48, 76, 57, 53, 73, 58, 15, 10, 8, 10, 12, 9, 13, 12, 9], [59, 83, 65, 65, 42, 40, 76, 91, 15, 17, 18, 18, 14, 8, 15, 17, 2], [67, 76, 70, 71, 62, 59, 80, 65, 15, 12, 10, 4, 14, 8, 12, 17, 15], [55, 75, 64, 63, 39, 38, 78, 82, 15, 17, 19, 18, 13, 8, 12, 15, 2], [54, 61, 65, 68, 55, 50, 73, 58, 15, 12, 10, 7, 11, 9, 11, 12, 12], [48, 64, 58, 66, 43, 44, 68, 62, 15, 12, 12, 13, 11, 9, 12, 12, 5], [40, 54, 70, 59, 68, 65, 68, 57, 15, 11, 9, 7, 11, 9, 10, 11, 13], [53, 62, 76, 81, 80, 75, 94, 70, 15, 16, 18, 16, 14, 7, 14, 16, 5], [30, 49, 51, 54, 42, 43, 60, 40, 15, 8, 13, 7, 6, 10, 8, 10, 3], [20, 69, 35, 42, 35, 40, 62, 80, 57, 13, 17, 9, 8, 9, 12, 14, 2], [64, 72, 55, 73, 45, 45, 75, 68, 15, 13, 13, 10, 12, 8, 12, 13, 8], [78, 75, 52, 75, 49, 46, 79, 70, 15, 13, 13, 12, 14, 8, 14, 15, 5], [68, 78, 54, 76, 47, 47, 78, 77, 15, 16, 16, 16, 13, 8, 14, 14, 3], [43, 59, 46, 45, 40, 42, 56, 48, 15, 8, 10, 13, 8, 10, 9, 10, 3], [87, 95, 82, 90, 73, 74, 99, 96, 15, 19, 20, 19, 18, 5, 20, 19, 2], [67, 88, 80, 73, 69, 68, 87, 92, 15, 18, 19, 19, 16, 7, 17, 16, 2], [54, 70, 75, 83, 56, 57, 85, 73, 15, 14, 15, 14, 13, 8, 15, 14, 5], [48, 66, 74, 48, 84, 78, 62, 61, 15, 11, 12, 14, 11, 11, 11, 12, 4], [54, 78, 84, 58, 76, 82, 75, 86, 15, 16, 17, 17, 15, 10, 14, 14, 3], [53, 70, 77, 65, 88, 86, 76, 74, 15, 15, 15, 15, 14, 8, 13, 14, 4], [25, 75, 45, 67, 78, 79, 84, 85, 86, 16, 17, 17, 16, 8, 15, 15, 3], [87, 78, 63, 90, 98, 87, 92, 78, 15, 15, 17, 15, 16, 6, 14, 17, 5], [94, 88, 72, 88, 60, 60, 99, 85, 15, 18, 20, 19, 18, 5, 18, 19, 2], [89, 90, 82, 92, 94, 83, 95, 94, 15, 18, 19, 18, 18, 5, 18, 19, 4], [65, 91, 59, 57, 20, 20, 84, 94, 15, 12, 15, 7, 13, 7, 17, 20, 14], [73, 72, 58, 65, 87, 98, 76, 70, 15, 12, 12, 12, 13, 8, 12, 13, 5], [58, 76, 52, 58, 46, 45, 53, 72, 15, 12, 6, 8, 10, 9, 10, 10, 6], [35, 74, 80, 20, 43, 38, 80, 88, 15, 17, 16, 19, 14, 7, 12, 12, 2], [22, 25, 35, 38, 82, 43, 49, 15, 15, 4, 2, 12, 5, 8, 5, 4, 4], [43, 72, 83, 60, 72, 71, 74, 77, 15, 14, 16, 8, 10, 9, 12, 13, 4], [58, 95, 89, 76, 60, 58, 93, 98, 15, 19, 19, 17, 16, 4, 18, 16, 3], [30, 76, 52, 88, 60, 68, 91, 81, 93, 13, 12, 10, 17, 4, 17, 15, 12], [78, 73, 42, 72, 52, 48, 72, 61, 15, 10, 7, 6, 13, 9, 15, 19, 13], [84, 74, 55, 87, 78, 76, 85, 75, 15, 15, 15, 12, 15, 8, 13, 16, 7], [65, 79, 58, 75, 50, 52, 78, 82, 15, 16, 16, 17, 14, 8, 14, 14, 3], [68, 96, 77, 58, 38, 35, 83, 98, 15, 19, 20, 19, 15, 8, 16, 18, 2], [58, 66, 69, 72, 65, 60, 78, 57, 15, 11, 10, 5, 12, 8, 11, 13, 14], [65, 74, 60, 77, 55, 53, 79, 70, 15, 13, 12, 11, 13, 8, 14, 14, 8], [48, 63, 76, 69, 83, 75, 78, 62, 15, 12, 10, 6, 12, 8, 12, 13, 13], [50, 39, 84, 62, 99, 90, 85, 20, 15, 8, 8, 13, 11, 6, 7, 8, 5], [61, 76, 89, 74, 94, 88, 97, 83, 15, 18, 20, 17, 16, 6, 15, 16, 5], [45, 65, 66, 63, 49, 46, 68, 60, 15, 11, 12, 9, 9, 10, 11, 11, 5], [15, 32, 25, 35, 25, 28, 48, 44, 40, 8, 12, 7, 6, 12, 8, 10, 2], [83, 85, 68, 86, 53, 50, 87, 86, 15, 16, 17, 18, 16, 8, 16, 16, 2], [88, 85, 50, 85, 55, 52, 78, 68, 15, 10, 10, 10, 15, 9, 16, 17, 7], [85, 88, 63, 90, 65, 66, 87, 86, 15, 16, 16, 17, 16, 7, 19, 16, 3], [72, 94, 86, 77, 87, 79, 97, 98, 15, 20, 19, 19, 16, 3, 17, 15, 2], [77, 98, 76, 62, 19, 20, 82, 99, 15, 19, 19, 17, 17, 8, 18, 19, 2], [61, 79, 59, 65, 48, 45, 73, 70, 15, 10, 12, 13, 10, 9, 15, 12, 4], [52, 66, 67, 76, 56, 54, 74, 55, 15, 10, 10, 10, 12, 9, 12, 14, 6], [61, 69, 91, 78, 98, 94, 87, 73, 15, 14, 13, 8, 15, 6, 12, 15, 11], [60, 73, 94, 60, 99, 99, 88, 83, 15, 16, 16, 15, 16, 5, 12, 14, 4], [51, 80, 87, 84, 55, 54, 85, 88, 15, 17, 16, 18, 15, 7, 16, 14, 3], [35, 49, 38, 42, 83, 69, 44, 40, 78, 8, 5, 14, 9, 11, 8, 8, 3], [96, 90, 75, 95, 78, 73, 95, 98, 15, 20, 20, 20, 20, 5, 19, 19, 2], [83, 88, 65, 84, 54, 50, 91, 88, 15, 17, 19, 17, 16, 8, 16, 18, 3], [89, 98, 75, 80, 47, 45, 94, 98, 15, 19, 19, 19, 17, 7, 20, 19, 2], [70, 72, 52, 78, 55, 50, 80, 62, 15, 10, 13, 6, 11, 9, 12, 18, 7], [80, 98, 92, 78, 65, 66, 94, 99, 15, 20, 20, 20, 19, 6, 19, 18, 2], [68, 92, 77, 65, 40, 40, 83, 94, 15, 17, 19, 9, 12, 8, 15, 18, 2], [52, 78, 75, 76, 52, 51, 80, 80, 15, 16, 16, 17, 13, 8, 14, 14, 3], [62, 69, 85, 72, 93, 87, 87, 76, 15, 14, 14, 9, 15, 7, 13, 15, 11], [70, 89, 87, 65, 57, 60, 78, 78, 15, 9, 11, 9, 13, 9, 17, 19, 8], [59, 83, 84, 83, 60, 58, 84, 88, 15, 17, 17, 18, 15, 8, 16, 16, 3], [25, 76, 50, 70, 94, 86, 96, 85, 91, 19, 19, 18, 17, 3, 15, 15, 2], [72, 70, 48, 81, 39, 39, 60, 57, 15, 8, 6, 8, 12, 10, 13, 12, 9], [96, 90, 68, 86, 90, 89, 94, 91, 15, 18, 19, 20, 20, 5, 17, 17, 2], [92, 86, 69, 94, 83, 78, 93, 92, 15, 18, 18, 18, 19, 4, 17, 17, 5], [76, 85, 68, 82, 66, 64, 80, 75, 15, 12, 13, 10, 13, 9, 14, 15, 5], [78, 94, 76, 82, 65, 63, 89, 94, 15, 18, 18, 17, 16, 6, 17, 16, 3], [65, 88, 73, 72, 45, 45, 86, 92, 15, 18, 19, 18, 15, 8, 16, 17, 2], [55, 80, 76, 79, 55, 55, 83, 81, 15, 16, 16, 17, 14, 8, 15, 15, 3], [62, 86, 97, 78, 97, 94, 96, 97, 15, 20, 20, 19, 19, 4, 18, 18, 3], [65, 72, 88, 76, 94, 88, 85, 70, 15, 13, 12, 8, 15, 7, 13, 15, 11], [54, 79, 82, 88, 52, 55, 87, 84, 15, 16, 16, 17, 15, 6, 16, 14, 3], [25, 85, 48, 78, 72, 76, 89, 94, 92, 18, 18, 19, 18, 5, 17, 16, 2], [92, 91, 67, 94, 76, 73, 89, 88, 15, 15, 15, 14, 18, 5, 18, 17, 5], [95, 86, 74, 92, 84, 79, 96, 89, 15, 17, 19, 16, 19, 7, 18, 19, 4], [92, 80, 62, 87, 86, 78, 87, 76, 15, 13, 14, 8, 17, 6, 15, 17, 10], [77, 86, 67, 76, 60, 60, 80, 62, 15, 8, 9, 8, 12, 7, 15, 14, 7], [91, 96, 85, 90, 95, 92, 92, 92, 15, 16, 14, 18, 19, 5, 20, 16, 3], [61, 86, 68, 65, 35, 35, 92, 90, 15, 18, 18, 19, 14, 4, 16, 14, 2], [63, 85, 84, 94, 68, 72, 91, 86, 15, 17, 17, 17, 16, 6, 17, 15, 3], [65, 80, 94, 75, 98, 94, 90, 91, 15, 18, 19, 18, 19, 7, 15, 17, 4], [78, 86, 97, 80, 97, 94, 94, 96, 15, 18, 12, 6, 20, 3, 17, 20, 19], [64, 86, 90, 90, 72, 71, 91, 93, 15, 18, 18, 19, 17, 6, 17, 16, 3], [30, 82, 47, 85, 65, 65, 85, 75, 89, 9, 6, 7, 14, 5, 19, 14, 12]]
PROFILE_KEYS="finish passing defend pace strength aerial stamina decision keeping consistency professionalism temperament important_matches injury_proneness adaptability ambition dirtiness".split()
PROFILES=dict(zip(TRAITS, [dict(zip(PROFILE_KEYS,row)) for row in PROFILE_ROWS]))
PROFILES.update({
"Omnitrix/Wildmutt": dict(zip(PROFILE_KEYS, [62,48,88,91,88,79,91,70,15,15,15,7,15,6,14,15,13])),
"Omnitrix/Buzzshock": dict(zip(PROFILE_KEYS, [70,79,59,94,42,38,86,72,15,15,15,14,15,6,14,15,4])),
"Omnitrix/Blitzwolfer": dict(zip(PROFILE_KEYS, [85,72,72,88,87,82,86,75,15,15,15,14,15,6,14,15,4])),
"Omnitrix/Ghostfreak": dict(zip(PROFILE_KEYS, [79,89,68,83,60,55,80,91,15,15,15,14,15,6,14,15,4])),
"Omnitrix/Ripjaws": dict(zip(PROFILE_KEYS, [83,65,68,78,91,76,69,72,15,15,15,14,15,6,14,15,4])),
"Omnitrix/Wildvine": dict(zip(PROFILE_KEYS, [65,76,88,76,82,88,86,83,15,15,15,14,15,6,19,15,4])),
"Omnitrix/Ditto": dict(zip(PROFILE_KEYS, [35,62,54,76,42,40,82,70,70,15,15,14,15,6,14,15,4])),
"Titans/Wonder Girl": dict(zip(PROFILE_KEYS, [78,75,90,86,95,94,91,85,15,15,15,14,15,6,14,15,4])),
"Titans/Jericho": dict(zip(PROFILE_KEYS, [65,84,72,68,53,52,76,88,15,15,15,19,15,6,14,15,4])),
"Titans/Mas y Menos": dict(zip(PROFILE_KEYS, [72,77,65,99,47,45,91,77,15,15,15,14,15,6,14,15,4])),
"Titans/Argent": dict(zip(PROFILE_KEYS, [67,76,85,79,69,70,83,82,15,15,15,19,15,6,14,15,4])),
"Titans/Red Star": dict(zip(PROFILE_KEYS, [89,73,75,82,95,87,85,79,15,15,15,14,15,6,14,15,4])),
"Titans/Hot Spot": dict(zip(PROFILE_KEYS, [83,84,62,85,72,65,83,76,15,15,15,14,15,6,14,15,4])),
"Titans/Herald": dict(zip(PROFILE_KEYS, [45,78,63,73,60,59,79,85,76,15,15,14,15,6,14,15,4])),
"Horrid Henry/Weepy William": dict(zip(PROFILE_KEYS, [24,43,38,48,36,33,49,45,52,7,15,14,15,6,14,15,4])),
"Horrid Henry/Spotless Sam": dict(zip(PROFILE_KEYS, [48,61,69,63,59,55,70,75,15,18,15,14,15,6,14,15,4])),
"Horrid Henry/Goody Goody Gordon": dict(zip(PROFILE_KEYS, [58,72,63,66,52,48,73,76,15,18,15,14,15,6,14,15,4])),
"Horrid Henry/Stuck-up Steve": dict(zip(PROFILE_KEYS, [77,66,49,75,65,60,70,62,15,15,15,7,15,6,14,15,13])),
"Horrid Henry/Tidy Ted": dict(zip(PROFILE_KEYS, [45,62,67,61,55,50,68,74,15,18,15,14,15,6,14,15,4])),
"Horrid Henry/Lazy Linda": dict(zip(PROFILE_KEYS, [52,65,49,48,48,45,40,65,15,15,6,19,15,6,14,15,4])),
"Horrid Henry/Greedy Graham": dict(zip(PROFILE_KEYS, [57,48,68,53,77,65,58,51,15,15,15,7,15,6,14,15,13])),
"Peppa Pig/Mr Bull": dict(zip(PROFILE_KEYS, [61,60,85,55,96,88,79,68,15,15,15,14,15,6,14,15,4])),
"Peppa Pig/Dr Hamster": dict(zip(PROFILE_KEYS, [35,73,65,59,47,46,76,90,80,15,15,19,15,6,14,15,4])),
"Peppa Pig/Mr Potato": dict(zip(PROFILE_KEYS, [76,82,55,66,59,55,74,81,15,15,15,14,15,6,14,15,4])),
"Peppa Pig/Freddy Fox": dict(zip(PROFILE_KEYS, [75,70,56,84,55,51,80,73,15,15,15,14,15,6,14,15,4])),
"Peppa Pig/Candy Cat": dict(zip(PROFILE_KEYS, [66,71,53,78,45,42,73,69,15,15,15,14,15,6,14,15,4])),
"Peppa Pig/George": dict(zip(PROFILE_KEYS, [43,47,31,54,25,22,55,39,15,7,15,14,15,6,14,15,4])),
"Peppa Pig/Mr Dinosaur": dict(zip(PROFILE_KEYS, [10,10,12,10,10,10,10,10,15,15,6,14,15,6,14,15,4])),
"Bikini Bottom/Mermaid Man": dict(zip(PROFILE_KEYS, [69,72,84,49,85,75,51,76,15,15,15,14,15,6,14,15,4])),
"Bikini Bottom/Barnacle Boy": dict(zip(PROFILE_KEYS, [61,74,82,69,75,68,71,82,15,15,15,19,15,6,14,15,4])),
"Bikini Bottom/Man Ray": dict(zip(PROFILE_KEYS, [88,73,73,80,93,84,84,74,15,15,15,7,15,6,14,15,13])),
"Bikini Bottom/Dirty Bubble": dict(zip(PROFILE_KEYS, [40,55,76,75,84,94,83,72,82,15,15,14,15,6,14,15,4])),
"Bikini Bottom/Patchy": dict(zip(PROFILE_KEYS, [65,73,51,62,59,55,69,65,15,7,15,14,15,6,14,15,4])),
"Bikini Bottom/King Neptune": dict(zip(PROFILE_KEYS, [91,91,76,75,97,92,86,88,15,15,15,14,15,6,14,15,4])),
"Bikini Bottom/Old Man Jenkins": dict(zip(PROFILE_KEYS, [53,65,55,36,43,40,42,70,15,7,15,19,15,6,14,15,4])),
"Cul-de-sac/Jonny": dict(zip(PROFILE_KEYS, [65,76,60,72,55,51,76,65,15,15,15,14,15,6,19,15,4])),
"Cul-de-sac/Plank": dict(zip(PROFILE_KEYS, [10,10,45,10,40,20,10,10,45,15,6,14,15,6,14,15,4])),
"Cul-de-sac/Victor": dict(zip(PROFILE_KEYS, [54,58,79,58,91,85,78,58,15,15,15,14,15,6,14,15,4])),
"Cul-de-sac/Wilfred": dict(zip(PROFILE_KEYS, [45,49,65,49,73,58,63,51,15,15,15,14,15,6,14,15,4])),
"Cul-de-sac/Gertrude": dict(zip(PROFILE_KEYS, [55,58,55,62,62,51,70,57,15,15,15,14,15,6,14,15,4])),
"Cul-de-sac/Nana": dict(zip(PROFILE_KEYS, [56,72,58,40,48,42,49,83,15,15,15,19,15,6,14,15,4])),
"Cul-de-sac/Jib": dict(zip(PROFILE_KEYS, [57,48,42,66,40,36,63,48,15,7,15,14,15,6,14,15,4])),
"Elmore/Rob": dict(zip(PROFILE_KEYS, [79,91,65,78,64,59,81,92,15,15,15,14,15,6,19,15,4])),
"Elmore/Larry": dict(zip(PROFILE_KEYS, [49,76,68,80,65,61,99,86,87,15,20,14,15,6,14,15,4])),
"Elmore/Banana Joe": dict(zip(PROFILE_KEYS, [63,68,45,75,40,38,72,55,15,7,15,14,15,6,14,15,4])),
"Elmore/Principal Brown": dict(zip(PROFILE_KEYS, [48,65,68,50,71,65,58,68,15,7,15,14,15,6,14,15,4])),
"Elmore/Miss Simian": dict(zip(PROFILE_KEYS, [63,82,72,57,65,60,69,88,15,15,15,7,15,6,14,15,13])),
"Elmore/Rocky": dict(zip(PROFILE_KEYS, [57,71,76,72,69,65,78,74,15,15,15,19,15,6,14,15,4])),
"Elmore/Sussie": dict(zip(PROFILE_KEYS, [35,39,28,49,33,30,58,29,15,7,15,14,15,6,14,15,4])),
"Danville/Jeremy": dict(zip(PROFILE_KEYS, [81,77,61,79,74,70,83,82,15,15,15,19,15,6,14,15,4])),
"Danville/Ginger": dict(zip(PROFILE_KEYS, [65,73,63,81,49,46,81,74,15,15,15,14,15,6,14,15,4])),
"Danville/Major Monogram": dict(zip(PROFILE_KEYS, [40,73,66,55,64,61,65,88,80,15,15,14,15,6,14,15,4])),
"Danville/Carl": dict(zip(PROFILE_KEYS, [64,82,69,67,54,49,83,86,15,18,15,14,15,6,14,15,4])),
"Danville/Monty": dict(zip(PROFILE_KEYS, [64,71,81,79,79,74,85,79,15,15,15,14,15,6,14,15,4])),
"Danville/Irving": dict(zip(PROFILE_KEYS, [60,80,55,62,44,41,74,78,15,7,15,14,15,6,14,15,4])),
"Danville/Coltrane": dict(zip(PROFILE_KEYS, [65,77,76,77,66,61,79,76,15,15,15,19,15,6,14,15,4])),
"The Park/Anti-Pops": dict(zip(PROFILE_KEYS, [95,82,77,90,99,95,95,85,15,15,15,7,15,6,14,15,13])),
"The Park/Guardians of Eternal Youth": dict(zip(PROFILE_KEYS, [54,82,87,83,92,95,94,92,92,15,15,14,15,6,14,15,4])),
"The Park/Thomas": dict(zip(PROFILE_KEYS, [78,84,89,88,79,75,92,93,15,15,15,19,15,6,14,15,4])),
"The Park/Party Horse": dict(zip(PROFILE_KEYS, [78,73,52,89,73,67,84,65,15,15,15,14,15,6,14,15,4])),
"The Park/CJ": dict(zip(PROFILE_KEYS, [71,79,73,82,83,72,84,75,15,15,15,14,15,6,14,15,4])),
"The Park/The Hammer": dict(zip(PROFILE_KEYS, [64,53,82,61,98,90,81,54,15,15,15,14,15,6,14,15,4])),
"The Park/Muscle Dad": dict(zip(PROFILE_KEYS, [57,67,77,61,89,80,73,79,15,15,15,14,15,6,14,15,4])),
"Land of Ooo/Prismo": dict(zip(PROFILE_KEYS, [77,94,65,62,48,45,75,99,15,15,15,19,15,6,14,15,4])),
"Land of Ooo/Death": dict(zip(PROFILE_KEYS, [76,83,94,83,94,92,93,94,15,15,15,19,15,6,14,15,4])),
"Land of Ooo/Peppermint Butler": dict(zip(PROFILE_KEYS, [44,82,71,68,49,44,84,94,85,15,15,14,15,6,14,15,4])),
"Land of Ooo/Susan Strong": dict(zip(PROFILE_KEYS, [68,65,86,82,97,88,92,72,15,15,15,14,15,6,14,15,4])),
"Land of Ooo/Lemongrab": dict(zip(PROFILE_KEYS, [51,59,52,58,57,51,64,43,15,7,15,7,15,6,14,15,13])),
"Land of Ooo/LSP": dict(zip(PROFILE_KEYS, [44,51,30,43,38,34,40,43,15,15,6,14,15,6,14,15,4])),
"Land of Ooo/Tree Trunks": dict(zip(PROFILE_KEYS, [45,49,32,28,35,30,45,74,15,18,15,19,15,6,14,15,4])),
"Omnitrix/Way Big": dict(zip(PROFILE_KEYS, [62,70,94,65,99,99,84,79,15,16,16,17,17,5,16,17,4])),
"Omnitrix/Swampfire": dict(zip(PROFILE_KEYS, [84,84,79,79,88,83,96,83,15,16,19,17,17,5,16,17,4])),
"Titans/Blackfire": dict(zip(PROFILE_KEYS, [89,79,60,94,81,75,88,82,15,16,16,9,17,5,16,17,12])),
"Titans/Ravager": dict(zip(PROFILE_KEYS, [75,76,88,89,75,70,89,85,15,16,16,17,17,5,16,17,4])),
"Horrid Henry/Prissy Polly": dict(zip(PROFILE_KEYS, [55,68,57,59,48,45,68,65,15,18,16,17,17,5,16,17,4])),
"Peppa Pig/Gerald Giraffe": dict(zip(PROFILE_KEYS, [55,65,77,65,72,94,77,70,15,16,16,17,17,5,16,17,4])),
"Peppa Pig/Zoe Zebra": dict(zip(PROFILE_KEYS, [62,72,62,73,53,52,78,70,15,18,16,17,17,5,16,17,4])),
"Bikini Bottom/Mr Krabs": dict(zip(PROFILE_KEYS, [65,77,85,65,89,75,78,86,15,16,16,17,17,5,16,17,4])),
"Bikini Bottom/Bubble Bass": dict(zip(PROFILE_KEYS, [49,59,71,45,92,81,54,60,15,16,16,17,17,5,16,17,4])),
"Cul-de-sac/Eddy's Brother": dict(zip(PROFILE_KEYS, [73,62,83,76,95,88,77,66,15,16,16,9,17,5,16,17,12])),
"Elmore/Nicole": dict(zip(PROFILE_KEYS, [94,83,79,96,94,83,92,90,15,16,16,17,17,5,16,17,4])),
"Elmore/Banana Barbara": dict(zip(PROFILE_KEYS, [62,81,65,59,50,48,71,89,15,16,16,17,17,5,16,17,4])),
"Danville/Linda": dict(zip(PROFILE_KEYS, [67,80,68,69,62,59,78,82,15,18,16,17,17,5,16,17,4])),
"Danville/Lawrence": dict(zip(PROFILE_KEYS, [55,70,76,63,75,72,74,76,15,16,16,17,17,5,16,17,4])),
"The Park/Benson": dict(zip(PROFILE_KEYS, [72,81,86,74,74,70,90,88,15,16,16,9,17,5,16,17,12])),
"The Park/Audrey": dict(zip(PROFILE_KEYS, [60,75,62,67,55,53,75,76,15,18,16,17,17,5,16,17,4])),
"Land of Ooo/Princess Bubblegum": dict(zip(PROFILE_KEYS, [78,85,78,72,62,60,86,98,15,16,16,17,17,5,16,17,4])),
"Land of Ooo/Fionna": dict(zip(PROFILE_KEYS, [88,78,65,90,79,74,91,82,15,16,16,17,17,5,16,17,4])),
"Land of Ooo/Cake": dict(zip(PROFILE_KEYS, [76,79,83,88,73,70,87,83,15,16,16,17,17,5,19,17,4])),
"Survey Corps/Erwin": dict(zip(PROFILE_KEYS, [75,82,89,76,86,83,92,98,15,16,16,17,17,5,16,17,4])),
"Survey Corps/Moblit": dict(zip(PROFILE_KEYS, [60,74,79,79,69,66,88,81,15,18,16,17,17,5,16,17,4])),
"Survey Corps/Floch": dict(zip(PROFILE_KEYS, [65,70,83,76,79,77,86,72,15,16,16,9,17,5,16,17,12])),
"Blue Lock/Kurona": dict(zip(PROFILE_KEYS, [76,86,78,94,62,59,91,88,15,16,16,17,17,5,16,17,4])),
"Blue Lock/Tokimitsu": dict(zip(PROFILE_KEYS, [72,77,85,80,98,86,98,72,15,16,19,17,17,5,16,17,4])),
"Blue Lock/Zantetsu": dict(zip(PROFILE_KEYS, [86,72,56,96,75,68,87,67,15,16,16,17,17,5,16,17,4])),
"Blue Lock/Nanase": dict(zip(PROFILE_KEYS, [70,81,69,80,67,64,88,79,15,16,16,17,17,5,19,17,4])),
"Raimon/Silvia": dict(zip(PROFILE_KEYS, [52,72,58,65,49,46,76,82,15,16,16,17,17,5,16,17,4])),
"Raimon/Caleb": dict(zip(PROFILE_KEYS, [80,92,92,83,78,74,91,94,15,16,16,9,17,5,16,17,12])),
"Raimon/Archer": dict(zip(PROFILE_KEYS, [65,75,90,80,93,89,87,82,15,16,16,17,17,5,16,17,4])),
"Galactik Football/Clamp": dict(zip(PROFILE_KEYS, [52,79,68,55,54,50,67,91,15,16,16,17,17,5,16,17,4])),
"Galactik Football/Bleylock": dict(zip(PROFILE_KEYS, [65,76,80,65,80,77,74,83,15,16,16,9,17,5,16,17,12])),
"Naruto/Madara": dict(zip(PROFILE_KEYS, [90,90,93,92,96,94,97,97,15,16,16,17,17,5,16,17,4])),
"Naruto/Obito": dict(zip(PROFILE_KEYS, [83,89,88,87,81,78,89,90,15,16,16,17,17,5,19,17,4])),
"Naruto/Tenten": dict(zip(PROFILE_KEYS, [73,82,76,80,63,60,86,79,15,18,16,17,17,5,16,17,4])),
"Dragon Ball/Beerus": dict(zip(PROFILE_KEYS, [98,90,75,97,94,89,94,96,15,16,16,17,17,5,16,17,4])),
"Dragon Ball/Whis": dict(zip(PROFILE_KEYS, [91,91,90,99,83,80,96,99,15,16,16,17,17,5,16,17,4])),
"Sonic/Chaos": dict(zip(PROFILE_KEYS, [76,73,89,81,95,90,90,78,15,16,16,17,17,5,19,17,4])),
"Sonic/Wave": dict(zip(PROFILE_KEYS, [67,82,64,85,53,49,80,87,15,16,16,17,17,5,16,17,4])),
"Kung Fu Panda/Master Bear": dict(zip(PROFILE_KEYS, [55,65,80,62,91,86,79,73,15,16,16,17,17,5,16,17,4])),
"Kung Fu Panda/Master Chicken": dict(zip(PROFILE_KEYS, [57,68,70,81,49,53,83,72,15,16,16,17,17,5,16,17,4])),
"Looney Tunes/Pepe Le Pew": dict(zip(PROFILE_KEYS, [65,68,45,73,53,50,73,57,15,18,16,17,17,5,16,17,4])),
"Looney Tunes/Henery Hawk": dict(zip(PROFILE_KEYS, [60,64,70,77,58,53,83,61,15,16,16,9,17,5,16,17,12])),
"Springfield/Jimbo": dict(zip(PROFILE_KEYS, [61,64,74,72,81,73,78,62,15,16,16,9,17,5,16,17,12])),
"Springfield/Martin Prince": dict(zip(PROFILE_KEYS, [50,75,55,56,42,39,71,86,15,16,16,17,17,5,16,17,4])),
"Dragon Ball/Gohan": dict(zip(PROFILE_KEYS, [85,79,60,85,91,82,82,82,15,15,16,18,16,5,15,17,4])),
"Dragon Ball/Goku": dict(zip(PROFILE_KEYS, [94,82,65,94,89,85,99,86,15,15,19,14,16,5,15,17,4])),
"Dragon Ball/Vegeta": dict(zip(PROFILE_KEYS, [94,78,62,92,91,80,94,85,15,15,16,8,16,5,15,17,12])),
"Dragon Ball/Trunks": dict(zip(PROFILE_KEYS, [81,83,74,85,81,76,88,83,15,15,16,18,16,5,15,17,4])),
"Dragon Ball/Frieza": dict(zip(PROFILE_KEYS, [88,90,64,92,77,69,85,92,15,15,16,18,16,5,15,17,4])),
"Dragon Ball/Krillin": dict(zip(PROFILE_KEYS, [68,80,75,82,58,54,88,84,15,15,16,18,16,5,15,17,4])),
"Dragon Ball/Android 18": dict(zip(PROFILE_KEYS, [72,79,86,88,83,74,95,85,15,18,16,14,16,5,15,17,4])),
"Dragon Ball/Piccolo": dict(zip(PROFILE_KEYS, [67,82,94,77,90,91,90,95,15,15,16,14,16,5,15,17,4])),
"Dragon Ball/Android 16": dict(zip(PROFILE_KEYS, [55,66,85,65,97,94,91,78,15,15,16,14,16,5,15,17,4])),
"Dragon Ball/Yamcha": dict(zip(PROFILE_KEYS, [65,69,69,78,65,61,79,68,15,9,16,14,16,5,15,17,4])),
"Dragon Ball/Tien": dict(zip(PROFILE_KEYS, [42,68,70,72,79,83,85,81,80,15,16,18,16,5,15,17,4])),
"Dragon Ball/Cell": dict(zip(PROFILE_KEYS, [94,86,72,91,91,87,94,92,15,15,16,14,16,5,19,17,4])),
"Dragon Ball/Broly": dict(zip(PROFILE_KEYS, [77,62,87,79,99,97,86,65,15,15,16,8,16,5,15,17,12])),
"Dragon Ball/Android 17": dict(zip(PROFILE_KEYS, [74,83,86,88,82,75,99,86,15,18,19,14,16,5,15,17,4])),
"Dragon Ball/Majin Buu": dict(zip(PROFILE_KEYS, [86,79,55,78,94,86,90,72,15,9,16,14,16,5,15,17,4])),
"Dragon Ball/Goten": dict(zip(PROFILE_KEYS, [78,72,49,89,58,55,85,70,15,15,16,14,16,5,15,17,4])),
"Dragon Ball/Videl": dict(zip(PROFILE_KEYS, [61,70,73,78,61,57,88,73,15,15,19,14,16,5,15,17,4])),
"Dragon Ball/Chiaotzu": dict(zip(PROFILE_KEYS, [35,64,53,64,49,51,75,76,67,15,16,18,16,5,15,17,4])),
"Sonic/Sonic": dict(zip(PROFILE_KEYS, [84,78,49,99,60,56,94,78,15,15,16,14,16,5,15,17,4])),
"Sonic/Silver": dict(zip(PROFILE_KEYS, [85,82,53,83,73,77,83,88,15,15,16,18,16,5,15,17,4])),
"Sonic/Shadow": dict(zip(PROFILE_KEYS, [90,78,64,98,79,72,90,86,15,15,16,14,16,5,15,17,4])),
"Sonic/Amy": dict(zip(PROFILE_KEYS, [70,72,65,76,73,63,82,72,15,15,16,8,16,5,15,17,12])),
"Sonic/Tails": dict(zip(PROFILE_KEYS, [68,91,63,76,49,45,83,95,15,15,16,18,16,5,15,17,4])),
"Sonic/Rouge": dict(zip(PROFILE_KEYS, [74,81,72,86,63,62,81,85,15,15,16,14,16,5,15,17,4])),
"Sonic/Blaze": dict(zip(PROFILE_KEYS, [74,77,83,90,69,64,88,85,15,15,16,18,16,5,15,17,4])),
"Sonic/Knuckles": dict(zip(PROFILE_KEYS, [70,66,89,78,98,90,87,75,15,15,16,14,16,5,15,17,4])),
"Sonic/Vector": dict(zip(PROFILE_KEYS, [55,65,77,64,89,86,75,73,15,15,16,14,16,5,15,17,4])),
"Sonic/Espio": dict(zip(PROFILE_KEYS, [63,73,82,87,63,60,84,86,15,15,16,14,16,5,15,17,4])),
"Sonic/Big": dict(zip(PROFILE_KEYS, [30,51,61,40,94,86,60,59,68,15,16,14,16,5,15,17,4])),
"Sonic/Metal Sonic": dict(zip(PROFILE_KEYS, [87,70,55,99,78,70,93,79,15,18,16,14,16,5,15,17,4])),
"Sonic/Jet": dict(zip(PROFILE_KEYS, [78,72,48,94,62,58,83,70,15,15,16,14,16,5,15,17,4])),
"Sonic/Omega": dict(zip(PROFILE_KEYS, [55,62,83,63,97,92,88,72,15,15,16,8,16,5,15,17,12])),
"Sonic/Cream": dict(zip(PROFILE_KEYS, [49,68,56,69,38,40,77,70,15,15,16,18,16,5,15,17,4])),
"Sonic/Charmy": dict(zip(PROFILE_KEYS, [55,60,43,91,39,39,80,55,15,15,16,14,16,5,15,17,4])),
"Sonic/Tangle": dict(zip(PROFILE_KEYS, [60,68,74,85,66,59,88,72,15,15,16,14,16,5,19,17,4])),
"Sonic/Storm": dict(zip(PROFILE_KEYS, [35,53,62,58,93,89,72,64,70,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Monkey": dict(zip(PROFILE_KEYS, [75,77,58,87,62,55,85,75,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Po": dict(zip(PROFILE_KEYS, [89,76,60,74,94,85,90,80,15,15,16,14,16,5,19,17,4])),
"Kung Fu Panda/Tai Lung": dict(zip(PROFILE_KEYS, [92,79,66,94,87,79,92,88,15,15,16,8,16,5,15,17,12])),
"Kung Fu Panda/Mantis": dict(zip(PROFILE_KEYS, [65,78,70,91,48,43,85,78,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Shifu": dict(zip(PROFILE_KEYS, [79,91,78,80,61,56,85,95,15,15,16,18,16,5,15,17,4])),
"Kung Fu Panda/Tigress": dict(zip(PROFILE_KEYS, [83,81,88,88,94,85,94,89,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Crane": dict(zip(PROFILE_KEYS, [61,74,78,83,58,78,84,77,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Ox": dict(zip(PROFILE_KEYS, [50,64,79,59,92,89,78,72,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Master Rhino": dict(zip(PROFILE_KEYS, [61,73,86,69,96,92,84,85,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Croc": dict(zip(PROFILE_KEYS, [56,64,73,70,78,72,77,67,15,15,16,18,16,5,15,17,4])),
"Kung Fu Panda/Li Shan": dict(zip(PROFILE_KEYS, [35,56,59,49,84,76,68,65,67,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Kai": dict(zip(PROFILE_KEYS, [78,72,91,78,99,96,90,83,15,15,16,8,16,5,15,17,12])),
"Kung Fu Panda/Lord Shen": dict(zip(PROFILE_KEYS, [84,92,61,85,62,59,82,94,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Zhen": dict(zip(PROFILE_KEYS, [77,77,54,91,56,51,84,76,15,15,16,14,16,5,15,17,4])),
"Kung Fu Panda/Viper": dict(zip(PROFILE_KEYS, [67,79,70,85,51,46,85,81,15,15,16,18,16,5,15,17,4])),
"Kung Fu Panda/Chameleon": dict(zip(PROFILE_KEYS, [77,85,70,81,65,61,81,90,15,15,16,14,16,5,19,17,4])),
"Kung Fu Panda/Mei Mei": dict(zip(PROFILE_KEYS, [63,67,48,70,65,60,72,65,15,9,16,14,16,5,15,17,4])),
"Kung Fu Panda/Mr Ping": dict(zip(PROFILE_KEYS, [25,52,43,44,40,42,60,68,52,15,16,18,16,5,15,17,4])),
"Looney Tunes/Bugs Bunny": dict(zip(PROFILE_KEYS, [88,86,61,82,64,60,85,95,15,15,16,18,16,5,15,17,4])),
"Looney Tunes/Taz": dict(zip(PROFILE_KEYS, [83,54,58,85,93,82,90,48,15,15,16,8,16,5,15,17,12])),
"Looney Tunes/Road Runner": dict(zip(PROFILE_KEYS, [73,69,49,99,48,43,94,72,15,15,19,14,16,5,15,17,4])),
"Looney Tunes/Coyote": dict(zip(PROFILE_KEYS, [65,84,67,76,61,56,84,40,15,9,16,14,16,5,15,17,4])),
"Looney Tunes/Daffy": dict(zip(PROFILE_KEYS, [74,73,51,76,58,55,73,65,15,9,16,14,16,5,15,17,4])),
"Looney Tunes/Speedy": dict(zip(PROFILE_KEYS, [74,76,51,98,43,40,87,79,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Lola": dict(zip(PROFILE_KEYS, [75,79,81,89,67,63,88,84,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Foghorn": dict(zip(PROFILE_KEYS, [55,66,80,58,90,90,76,74,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Sam": dict(zip(PROFILE_KEYS, [57,53,70,68,76,64,78,51,15,15,16,8,16,5,15,17,12])),
"Looney Tunes/Sylvester": dict(zip(PROFILE_KEYS, [56,63,69,80,61,58,79,59,15,9,16,14,16,5,15,17,4])),
"Looney Tunes/Barnyard Dawg": dict(zip(PROFILE_KEYS, [35,58,63,67,76,73,77,70,68,15,16,14,16,5,15,17,4])),
"Looney Tunes/Marvin": dict(zip(PROFILE_KEYS, [75,89,60,69,49,45,76,91,15,15,16,18,16,5,15,17,4])),
"Looney Tunes/Elmer Fudd": dict(zip(PROFILE_KEYS, [49,57,68,55,76,72,69,55,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Tweety": dict(zip(PROFILE_KEYS, [64,67,45,87,35,35,76,70,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Gossamer": dict(zip(PROFILE_KEYS, [52,55,80,55,97,93,75,65,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Michigan J Frog": dict(zip(PROFILE_KEYS, [58,69,49,65,49,45,68,65,15,9,16,14,16,5,15,17,4])),
"Looney Tunes/Witch Hazel": dict(zip(PROFILE_KEYS, [59,77,73,65,60,57,74,79,15,15,16,14,16,5,15,17,4])),
"Looney Tunes/Porky": dict(zip(PROFILE_KEYS, [25,50,45,43,56,51,60,57,51,15,16,18,16,5,15,17,4])),
"Springfield/Bart": dict(zip(PROFILE_KEYS, [79,73,49,83,53,48,82,70,15,9,16,14,16,5,15,17,4])),
"Springfield/Nelson": dict(zip(PROFILE_KEYS, [78,61,59,75,83,75,79,64,15,15,16,8,16,5,15,17,12])),
"Springfield/Otto": dict(zip(PROFILE_KEYS, [65,70,52,73,62,57,68,61,15,15,8,14,16,5,15,17,4])),
"Springfield/Lisa": dict(zip(PROFILE_KEYS, [66,88,67,65,45,43,80,95,15,15,16,18,16,5,15,17,4])),
"Springfield/Marge": dict(zip(PROFILE_KEYS, [61,76,70,64,62,58,83,83,15,15,16,18,16,5,15,17,4])),
"Springfield/Apu": dict(zip(PROFILE_KEYS, [65,74,65,77,61,55,91,76,15,15,19,14,16,5,15,17,4])),
"Springfield/Flanders": dict(zip(PROFILE_KEYS, [66,77,81,79,78,73,90,82,15,18,16,14,16,5,15,17,4])),
"Springfield/Willie": dict(zip(PROFILE_KEYS, [66,67,88,75,94,89,91,76,15,15,16,8,16,5,15,17,12])),
"Springfield/Wolfcastle": dict(zip(PROFILE_KEYS, [75,65,84,70,96,91,82,75,15,15,16,14,16,5,15,17,4])),
"Springfield/Moe": dict(zip(PROFILE_KEYS, [54,59,69,66,67,62,73,59,15,15,16,8,16,5,15,17,12])),
"Springfield/Carl": dict(zip(PROFILE_KEYS, [35,61,61,63,71,68,76,75,67,15,16,18,16,5,15,17,4])),
"Springfield/Homer": dict(zip(PROFILE_KEYS, [52,49,60,43,83,74,45,48,15,15,8,14,16,5,15,17,4])),
"Springfield/Sideshow Bob": dict(zip(PROFILE_KEYS, [76,85,56,72,62,60,75,88,15,15,16,8,16,5,15,17,12])),
"Springfield/Krusty": dict(zip(PROFILE_KEYS, [63,69,43,65,55,50,61,60,15,9,16,14,16,5,15,17,4])),
"Springfield/Milhouse": dict(zip(PROFILE_KEYS, [45,62,49,59,43,40,66,60,15,15,16,14,16,5,15,17,4])),
"Springfield/Barney": dict(zip(PROFILE_KEYS, [42,43,52,35,80,71,30,40,15,15,8,14,16,5,15,17,4])),
"Springfield/Lenny": dict(zip(PROFILE_KEYS, [51,62,65,65,66,62,74,67,15,18,16,18,16,5,15,17,4])),
"Springfield/Wiggum": dict(zip(PROFILE_KEYS, [30,48,53,44,75,67,53,55,58,15,8,14,16,5,15,17,4])),
"Naruto/Naruto": dict(zip(PROFILE_KEYS, [89,77,64,88,84,78,99,81,15,17,18,12,20,5,18,20,4])),
"Naruto/Rock Lee": dict(zip(PROFILE_KEYS, [81,72,65,96,76,69,96,76,15,18,20,18,19,7,17,20,3])),
"Naruto/Minato": dict(zip(PROFILE_KEYS, [86,91,75,99,72,68,88,96,15,19,19,20,20,5,19,19,2])),
"Naruto/Sasuke": dict(zip(PROFILE_KEYS, [94,85,72,93,78,76,87,92,15,17,18,12,19,5,17,20,9])),
"Naruto/Shikamaru": dict(zip(PROFILE_KEYS, [62,92,87,65,61,60,74,99,15,18,13,19,19,5,20,13,2])),
"Naruto/Kakashi": dict(zip(PROFILE_KEYS, [76,91,91,84,77,76,88,96,15,19,19,19,19,5,20,17,3])),
"Naruto/Neji": dict(zip(PROFILE_KEYS, [68,81,89,85,70,68,87,92,15,18,19,18,18,5,18,18,3])),
"Naruto/Choji": dict(zip(PROFILE_KEYS, [63,68,81,58,96,89,73,74,15,15,15,16,18,5,15,16,3])),
"Naruto/Might Guy": dict(zip(PROFILE_KEYS, [76,73,88,89,91,87,98,83,15,18,20,17,20,8,17,20,3])),
"Naruto/Kiba": dict(zip(PROFILE_KEYS, [68,70,78,90,74,68,88,70,15,14,16,12,16,5,15,17,7])),
"Naruto/Gaara": dict(zip(PROFILE_KEYS, [45,77,83,65,79,88,85,94,91,19,18,19,19,5,18,18,3])),
"Naruto/Itachi": dict(zip(PROFILE_KEYS, [86,95,83,87,69,67,72,98,15,19,19,20,20,12,19,17,3])),
"Naruto/Sakura": dict(zip(PROFILE_KEYS, [73,79,77,76,94,76,88,83,15,17,19,13,18,5,17,18,4])),
"Naruto/Hinata": dict(zip(PROFILE_KEYS, [59,77,82,76,59,57,84,86,15,17,18,15,17,5,17,17,2])),
"Naruto/Sai": dict(zip(PROFILE_KEYS, [76,82,65,83,66,63,83,82,15,17,18,18,17,5,18,16,3])),
"Naruto/Killer Bee": dict(zip(PROFILE_KEYS, [89,76,61,85,92,86,93,82,15,17,16,19,19,5,17,18,4])),
"Naruto/Yamato": dict(zip(PROFILE_KEYS, [55,77,86,71,82,83,87,87,15,18,19,19,17,5,18,16,3])),
"Naruto/Shino": dict(zip(PROFILE_KEYS, [42,72,70,63,70,76,82,87,77,19,18,19,17,5,17,16,2])),
"Survey Corps/Kenny": dict(zip(PROFILE_KEYS, [84,82,90,91,79,77,86,95,15,18,15,19,19,5,19,18,13])),
"Survey Corps/Marco": dict(zip(PROFILE_KEYS, [59,78,80,75,70,74,85,87,15,18,19,19,17,5,18,16,2])),
"Survey Corps/Historia": dict(zip(PROFILE_KEYS, [62,80,62,76,45,43,82,81,15,17,18,17,18,5,18,17,2])),
"Survey Corps/Ymir": dict(zip(PROFILE_KEYS, [82,79,72,91,69,65,88,86,15,16,15,15,18,5,18,16,7])),
"Survey Corps/Porco": dict(zip(PROFILE_KEYS, [91,75,65,94,82,76,88,78,15,15,17,8,18,5,14,19,12])),
"Survey Corps/Pieck": dict(zip(PROFILE_KEYS, [72,91,86,76,63,61,97,96,15,19,19,19,19,5,20,18,3])),
"Survey Corps/Bertholdt": dict(zip(PROFILE_KEYS, [56,71,72,69,87,98,83,79,84,15,17,12,17,5,15,16,3])),
"Galactik Football/Corso": dict(zip(PROFILE_KEYS, [60,77,89,78,91,90,88,86,15,18,18,18,18,5,17,17,4])),
"Galactik Football/Artegor": dict(zip(PROFILE_KEYS, [93,88,64,89,85,82,86,92,15,17,18,10,19,5,17,19,11])),
"Galactik Football/Stevens": dict(zip(PROFILE_KEYS, [77,85,75,82,76,75,88,85,15,17,18,17,17,5,17,17,4])),
"Galactik Football/Warren": dict(zip(PROFILE_KEYS, [98,95,69,93,87,90,94,97,15,20,20,19,20,5,19,19,3])),
"Galactik Football/Nikki 4": dict(zip(PROFILE_KEYS, [92,85,55,92,77,79,89,88,15,17,18,17,18,5,18,18,4])),
"Galactik Football/Kernor": dict(zip(PROFILE_KEYS, [48,71,68,68,87,94,85,89,92,18,18,19,19,5,17,18,3])),
"Galactik Football/Yuki": dict(zip(PROFILE_KEYS, [56,78,64,83,66,76,90,86,89,17,19,18,18,5,19,19,2])),
"Raimon/Thor": dict(zip(PROFILE_KEYS, [58,73,91,67,98,96,84,83,15,17,18,18,18,5,16,17,3])),
"Raimon/Jordan": dict(zip(PROFILE_KEYS, [81,87,66,96,62,60,91,85,15,16,17,16,17,5,19,18,4])),
"Raimon/Hurley": dict(zip(PROFILE_KEYS, [68,84,87,87,88,83,96,83,15,17,17,19,18,5,18,17,3])),
"Raimon/Austin": dict(zip(PROFILE_KEYS, [94,82,47,94,58,57,88,89,15,16,19,17,19,5,18,20,2])),
"Raimon/Xavier": dict(zip(PROFILE_KEYS, [97,94,62,94,82,85,92,95,15,19,19,19,20,5,19,19,3])),
"Raimon/Kevin": dict(zip(PROFILE_KEYS, [91,70,46,85,88,85,90,77,15,15,17,11,18,5,14,19,8])),
"Raimon/Darren": dict(zip(PROFILE_KEYS, [45,67,58,69,75,85,87,86,90,17,19,17,19,5,19,20,2])),
"Blue Lock/Fukaku": dict(zip(PROFILE_KEYS, [35,65,48,58,77,79,76,77,78,15,16,17,15,5,15,16,3])),
"Blue Lock/Hiori": dict(zip(PROFILE_KEYS, [77,96,70,80,64,62,83,95,15,17,16,19,18,5,19,16,3])),
"Blue Lock/Aryu": dict(zip(PROFILE_KEYS, [75,73,88,77,86,99,84,83,15,17,16,17,17,5,17,17,4])),
"Blue Lock/Otoya": dict(zip(PROFILE_KEYS, [82,79,63,94,65,65,87,87,15,15,15,17,16,5,17,16,4])),
"Blue Lock/Kunigami": dict(zip(PROFILE_KEYS, [92,74,66,85,97,92,93,79,15,17,19,12,17,5,14,19,6])),
"Blue Lock/Barou": dict(zip(PROFILE_KEYS, [97,70,57,88,94,85,94,85,15,18,20,10,19,5,13,20,10])),
"Blue Lock/Shidou": dict(zip(PROFILE_KEYS, [98,72,48,93,91,96,88,84,15,15,10,5,20,5,13,20,18])),
"Survey Corps/Levi": dict(zip(PROFILE_KEYS, [88,87,85,96,76,72,95,97,15,20,20,20,20,5,19,19,4])),
"Survey Corps/Eren": dict(zip(PROFILE_KEYS, [90,74,63,88,91,85,96,77,15,14,17,6,19,5,14,20,15])),
"Survey Corps/Mikasa": dict(zip(PROFILE_KEYS, [91,83,86,96,89,82,96,94,15,19,19,18,20,5,18,19,4])),
"Survey Corps/Armin": dict(zip(PROFILE_KEYS, [66,94,71,68,49,45,76,99,15,17,19,17,19,5,20,18,2])),
"Survey Corps/Hange": dict(zip(PROFILE_KEYS, [70,91,73,79,64,61,87,96,15,16,19,14,18,5,20,19,3])),
"Survey Corps/Jean": dict(zip(PROFILE_KEYS, [76,85,81,82,78,83,90,91,15,18,18,16,18,5,18,18,5])),
"Survey Corps/Sasha": dict(zip(PROFILE_KEYS, [76,76,81,91,65,65,88,79,15,15,16,14,17,5,17,16,3])),
"Survey Corps/Reiner": dict(zip(PROFILE_KEYS, [72,76,94,76,99,96,92,86,15,17,19,13,19,5,16,19,8])),
"Survey Corps/Annie": dict(zip(PROFILE_KEYS, [79,80,93,89,85,77,85,93,15,19,17,19,19,5,18,17,7])),
"Survey Corps/Connie": dict(zip(PROFILE_KEYS, [65,70,78,91,61,59,86,68,15,14,16,14,16,5,15,16,4])),
"Survey Corps/Zeke": dict(zip(PROFILE_KEYS, [65,90,75,72,97,93,85,96,94,18,18,19,19,5,19,19,7])),
"Blue Lock/Rin": dict(zip(PROFILE_KEYS, [97,94,78,88,82,80,92,96,15,19,19,15,19,5,18,20,7])),
"Blue Lock/Bachira": dict(zip(PROFILE_KEYS, [85,90,54,92,62,55,88,89,15,15,16,17,17,5,18,18,4])),
"Blue Lock/Isagi": dict(zip(PROFILE_KEYS, [93,90,73,79,67,65,91,99,15,18,19,18,20,5,20,20,4])),
"Blue Lock/Nagi": dict(zip(PROFILE_KEYS, [94,85,49,78,80,88,70,83,15,13,9,17,17,5,16,12,3])),
"Blue Lock/Reo": dict(zip(PROFILE_KEYS, [83,94,87,86,80,79,92,92,15,17,18,15,17,5,20,19,5])),
"Blue Lock/Karasu": dict(zip(PROFILE_KEYS, [79,89,90,82,85,76,90,94,15,18,18,18,17,5,18,17,8])),
"Blue Lock/Chigiri": dict(zip(PROFILE_KEYS, [87,81,69,99,64,62,85,85,15,17,18,17,18,13,17,19,3])),
"Blue Lock/Aiku": dict(zip(PROFILE_KEYS, [68,83,96,85,94,95,91,95,15,19,18,19,19,5,18,18,6])),
"Blue Lock/Niko": dict(zip(PROFILE_KEYS, [63,86,90,75,60,62,85,96,15,17,18,17,18,5,19,19,4])),
"Blue Lock/Yukimiya": dict(zip(PROFILE_KEYS, [86,77,70,90,76,70,86,81,15,15,18,14,17,8,15,19,5])),
"Blue Lock/Gagamaru": dict(zip(PROFILE_KEYS, [72,65,65,83,85,96,87,85,91,17,16,19,18,5,19,16,3])),
"Raimon/Axel": dict(zip(PROFILE_KEYS, [98,83,48,88,87,83,89,92,15,19,19,19,20,5,17,19,3])),
"Raimon/Shawn": dict(zip(PROFILE_KEYS, [95,85,94,96,76,83,91,92,15,16,18,14,19,7,20,18,3])),
"Raimon/Nathan": dict(zip(PROFILE_KEYS, [72,88,79,98,63,59,96,86,15,17,18,17,18,5,18,18,3])),
"Raimon/Jude": dict(zip(PROFILE_KEYS, [86,99,81,79,71,68,91,99,15,19,20,19,20,5,20,19,4])),
"Raimon/Erik": dict(zip(PROFILE_KEYS, [86,94,66,88,70,69,87,93,15,17,18,18,18,12,19,18,3])),
"Raimon/Bobby": dict(zip(PROFILE_KEYS, [60,79,88,78,83,81,91,87,15,18,19,17,18,5,18,17,4])),
"Raimon/Tod": dict(zip(PROFILE_KEYS, [52,70,78,84,48,43,82,74,15,14,16,15,16,5,17,17,3])),
"Raimon/Jack": dict(zip(PROFILE_KEYS, [55,64,94,52,99,96,75,82,15,18,19,17,18,5,15,17,3])),
"Raimon/Scotty": dict(zip(PROFILE_KEYS, [57,72,86,85,53,49,85,85,15,16,17,14,17,5,18,18,5])),
"Raimon/Jim": dict(zip(PROFILE_KEYS, [45,65,74,66,67,65,72,75,15,15,16,18,16,5,16,15,3])),
"Raimon/Mark": dict(zip(PROFILE_KEYS, [68,79,72,78,87,92,98,94,98,19,20,19,20,5,19,20,2])),
"Galactik Football/D'Jok": dict(zip(PROFILE_KEYS, [98,86,52,94,83,84,92,91,15,17,17,13,19,5,17,20,6])),
"Galactik Football/Micro-Ice": dict(zip(PROFILE_KEYS, [84,89,48,96,55,49,86,85,15,15,14,16,17,5,18,17,3])),
"Galactik Football/Sinedd": dict(zip(PROFILE_KEYS, [97,78,50,93,89,86,90,86,15,16,17,9,19,5,14,20,12])),
"Galactik Football/Rocket": dict(zip(PROFILE_KEYS, [89,98,78,89,79,76,94,98,15,19,19,19,20,5,19,19,3])),
"Galactik Football/Tia": dict(zip(PROFILE_KEYS, [88,96,70,94,62,64,92,96,15,18,19,18,19,5,19,19,3])),
"Galactik Football/Mark": dict(zip(PROFILE_KEYS, [75,85,80,85,77,76,93,86,15,18,18,18,17,5,18,17,3])),
"Galactik Football/Mei": dict(zip(PROFILE_KEYS, [81,87,94,91,75,79,93,91,15,18,19,17,19,5,19,18,4])),
"Galactik Football/Thran": dict(zip(PROFILE_KEYS, [62,78,92,80,94,93,91,89,15,19,19,19,18,5,18,17,3])),
"Galactik Football/Luur": dict(zip(PROFILE_KEYS, [93,90,91,94,93,94,95,93,15,18,19,17,19,5,19,19,6])),
"Galactik Football/Lun-Zia": dict(zip(PROFILE_KEYS, [83,90,85,94,70,68,92,90,15,17,18,17,18,5,19,18,3])),
"Galactik Football/Ahito": dict(zip(PROFILE_KEYS, [45,75,66,72,80,88,68,89,96,15,14,19,19,5,17,17,2]))})
# Character-specific skills override derived estimates.
PROFILES["Blue Lock/Rin"].update(technique=96, long_shots=96, composure=95)
PROFILES["Blue Lock/Bachira"].update(dribbling=99, flair=98, agility=96, first_touch=95)
PROFILES["Blue Lock/Isagi"].update(anticipation=99, off_the_ball=99, vision=98, positioning=96, pace=79)
PROFILES["Blue Lock/Nagi"].update(first_touch=99, technique=98, balance=91, work_rate=58)
PROFILES["Blue Lock/Reo"].update(technique=94, teamwork=93)
PROFILES["Blue Lock/Karasu"].update(marking=92, positioning=94)
PROFILES["Blue Lock/Chigiri"].update(acceleration=99, agility=94)
PROFILES["Blue Lock/Aiku"].update(marking=97, anticipation=96, positioning=97)
PROFILES["Blue Lock/Niko"].update(anticipation=97, positioning=95)
PROFILES["Blue Lock/Yukimiya"].update(dribbling=96, agility=92)
PROFILES["Blue Lock/Gagamaru"].update(gk_reflexes=96, gk_diving=95)
PROFILES["Blue Lock/Shidou"].update(off_the_ball=98, heading=96, agility=96)
PROFILES["Blue Lock/Barou"].update(shot_power=98, dribbling=92)
PROFILES["Blue Lock/Kunigami"].update(shot_power=99)
PROFILES["Blue Lock/Otoya"].update(off_the_ball=96, acceleration=95)
PROFILES["Blue Lock/Aryu"].update(jumping_reach=99)
PROFILES["Blue Lock/Hiori"].update(vision=98, long_passing=97)
PROFILES["Blue Lock/Fukaku"].update(gk_reflexes=79)
PROFILES["Naruto/Sasuke"].update(technique=96)
PROFILES["Naruto/Rock Lee"].update(acceleration=98)
PROFILES["Naruto/Neji"].update(anticipation=95)
PROFILES["Naruto/Gaara"].update(gk_positioning=96)

PROFILES["Dragon Ball/Goku"].update(stamina=99)
PROFILES["Dragon Ball/Vegeta"].update(shot_power=98)
PROFILES["Dragon Ball/Piccolo"].update(positioning=95)
PROFILES["Dragon Ball/Frieza"].update(composure=96, dirtiness=16)
PROFILES["Dragon Ball/Krillin"].update(teamwork=94)
PROFILES["Dragon Ball/Cell"].update(adaptability=20)
PROFILES["Dragon Ball/Yamcha"].update(consistency=10)
PROFILES["Sonic/Sonic"].update(acceleration=99)
PROFILES["Sonic/Shadow"].update(acceleration=99)
PROFILES["Sonic/Tails"].update(decision=95)
PROFILES["Sonic/Silver"].update(vision=93)
PROFILES["Sonic/Espio"].update(anticipation=91)
PROFILES["Sonic/Big"].update(acceleration=35)
PROFILES["Kung Fu Panda/Po"].update(balance=96)
PROFILES["Kung Fu Panda/Tai Lung"].update(agility=97)
PROFILES["Kung Fu Panda/Shifu"].update(technique=96)
PROFILES["Kung Fu Panda/Mantis"].update(acceleration=96)
PROFILES["Kung Fu Panda/Monkey"].update(dribbling=91)
PROFILES["Kung Fu Panda/Lord Shen"].update(vision=96)
PROFILES["Kung Fu Panda/Viper"].update(agility=95)
PROFILES["Looney Tunes/Bugs Bunny"].update(composure=98)
PROFILES["Looney Tunes/Speedy"].update(acceleration=99)
PROFILES["Looney Tunes/Taz"].update(aggression=99)
PROFILES["Looney Tunes/Lola"].update(agility=94)
PROFILES["Looney Tunes/Foghorn"].update(heading=88)
PROFILES["Looney Tunes/Daffy"].update(consistency=6)
PROFILES["Looney Tunes/Sam"].update(temperament=2)
PROFILES["Looney Tunes/Marvin"].update(vision=94)
PROFILES["Springfield/Bart"].update(flair=89)
PROFILES["Springfield/Flanders"].update(professionalism=20)
PROFILES["Springfield/Homer"].update(work_rate=25)
PROFILES["Springfield/Sideshow Bob"].update(temperament=4)
PROFILES["Springfield/Marge"].update(teamwork=93)

BENCHES = {
'Omnitrix':'Wildmutt:CB:84,Buzzshock:CM:78,Blitzwolfer:RW:82,Ghostfreak:AM:87,Ripjaws:ST:80,Wildvine:LB:82,Ditto:GK:70,Way Big:CB:89,Swampfire:CM:87',
'Titans':'Wonder Girl:CB:88,Jericho:CM:79,Mas y Menos:RM:82,Argent:LB:80,Red Star:ST:86,Hot Spot:AM:82,Herald:GK:76,Blackfire:RW:89,Ravager:RB:84',
'Horrid Henry':'Weepy William:GK:52,Spotless Sam:CB:65,Goody Goody Gordon:CM:68,Stuck-up Steve:ST:73,Tidy Ted:RB:62,Lazy Linda:LM:60,Greedy Graham:CB:64,Prissy Polly:CM:62',
'Peppa Pig':'Mr Bull:CB:83,Dr Hamster:GK:80,Mr Potato:AM:77,Freddy Fox:ST:73,Candy Cat:LM:69,George:CM:48,Mr Dinosaur:CB:12,Gerald Giraffe:CB:76,Zoe Zebra:CM:69',
'Bikini Bottom':'Mermaid Man:CB:80,Barnacle Boy:RB:78,Man Ray:ST:85,Dirty Bubble:GK:82,Patchy:CM:70,King Neptune:AM:89,Old Man Jenkins:LM:60,Mr Krabs:DM:81,Bubble Bass:CB:65',
'Cul-de-sac':'Jonny:CM:72,Plank:GK:45,Victor:CB:76,Wilfred:LB:60,Gertrude:RM:60,Nana:AM:65,Jib:ST:55,Eddy\'s Brother:CB:80',
'Elmore':'Rob:AM:88,Larry:GK:87,Banana Joe:LW:67,Principal Brown:CB:64,Miss Simian:CM:78,Rocky:RB:72,Sussie:ST:39,Nicole:ST:91,Banana Barbara:CM:75',
'Danville':'Jeremy:ST:80,Ginger:LM:72,Major Monogram:GK:80,Carl:CM:78,Monty:CB:77,Irving:AM:72,Coltrane:RB:75,Linda:CM:76,Lawrence:CB:72',
'The Park':'Anti-Pops:ST:94,Guardians of Eternal Youth:GK:92,Thomas:CB:86,Party Horse:RW:77,CJ:CM:76,The Hammer:CB:75,Muscle Dad:LB:73,Benson:DM:83,Audrey:CM:70',
'Land of Ooo':'Prismo:AM:92,Death:CB:91,Peppermint Butler:GK:85,Susan Strong:CB:83,Lemongrab:CM:59,LSP:LW:48,Tree Trunks:ST:42,Princess Bubblegum:CM:87,Fionna:ST:87,Cake:RB:83',
"Survey Corps": "Bertholdt:GK:82,Pieck:DM:87,Porco:ST:88,Ymir:LW:84,Historia:CM:74,Marco:CB:76,Kenny:RB:89,Erwin:DM:88,Moblit:RB:77,Floch:CB:79",
"Blue Lock": "Shidou:ST:94,Barou:ST:93,Kunigami:ST:89,Otoya:RW:86,Aryu:CB:87,Hiori:CM:88,Fukaku:GK:76,Kurona:RB:85,Tokimitsu:DM:86,Zantetsu:RW:84,Nanase:CM:77",
"Raimon": "Darren:GK:87,Kevin:ST:87,Xavier:ST:95,Austin:ST:91,Hurley:LB:87,Jordan:RM:86,Thor:CB:85,Silvia:CM:65,Caleb:DM:91,Archer:CB:86",
"Galactik Football": "Yuki:GK:86,Kernor:GK:88,Nikki 4:ST:91,Warren:ST:96,Stevens:CM:85,Artegor:RW:91,Corso:CB:85,Clamp:DM:70,Bleylock:CB:76",
"Naruto": "Itachi:AM:89,Sakura:CM:79,Hinata:DM:75,Sai:RW:77,Killer Bee:ST:84,Yamato:CB:78,Shino:GK:74,Madara:CB:95,Obito:DM:88,Tenten:RB:77",
"Dragon Ball": "Cell:ST:89,Broly:CB:85,Android 17:DM:83,Majin Buu:AM:81,Goten:LW:75,Videl:RB:68,Chiaotzu:GK:64,Beerus:ST:95,Whis:CM:96",
"Sonic": "Metal Sonic:ST:85,Jet:RW:77,Omega:CB:78,Cream:CM:61,Charmy:LW:63,Tangle:LB:70,Storm:GK:67,Chaos:CB:86,Wave:CM:75",
"Kung Fu Panda": "Kai:CB:86,Lord Shen:AM:83,Zhen:LW:77,Viper:CM:73,Chameleon:CM:78,Mei Mei:RW:65,Mr Ping:GK:49,Master Bear:CB:75,Master Chicken:RB:69",
"Looney Tunes": "Marvin:AM:79,Elmer Fudd:CB:62,Tweety:RW:67,Gossamer:CB:73,Michigan J Frog:CM:61,Witch Hazel:DM:68,Porky:GK:48,Pepe Le Pew:LW:66,Henery Hawk:DM:65",
"Springfield": "Homer:CB:59,Sideshow Bob:AM:76,Krusty:RW:65,Milhouse:CM:54,Barney:CB:48,Lenny:RB:61,Wiggum:GK:55,Jimbo:DM:68,Martin Prince:CM:65"
}
# Professional footballers' mean stature by position, metres. CIES Football
# Observatory Monthly Report 79 (2022): GK 189.95, CB 187.44, DM 180.36,
# FB 179.25, AM 177.75 cm; forwards 181.7 cm (Report 22, 2017); central and
# wide midfielders take the midfield mean of 179.1 cm (Report 22).
STATURE = dict(GK=1.900, CB=1.874, DM=1.804, LB=1.793, RB=1.793, CM=1.791,
               LM=1.791, RM=1.791, AM=1.778, LW=1.778, RW=1.778, ST=1.817)
# Within-position spread of professional players (Eastern Mediterranean
# professionals, n=308: SD 4.3-6.0 cm). Height explains about 22% of aerial
# performance (StatsBomb HOPS), a correlation of about .47.
STATURE_SD, AERIAL_CORRELATION = .055, .47

# Character-specific human-equivalent stature; other players retain the existing estimate.
PROFILES["Kung Fu Panda/Po"].update(height=1.83, mass=115)
PROFILES["Omnitrix/Grey Matter"].update(height=1.58)
PROFILES["Omnitrix/Way Big"].update(height=2.15)
PROFILES["Dragon Ball/Broly"].update(height=1.98, mass=120)
PROFILES["Sonic/Sonic"].update(height=1.70, mass=65)
PROFILES["Survey Corps/Levi"].update(height=1.60, mass=65)
PROFILES["Blue Lock/Aryu"].update(height=1.95, mass=80)
PROFILES["Elmore/Hector"].update(height=2.12)
PROFILES["Elmore/Tina Rex"].update(height=1.98)
PROFILES["Omnitrix/Four Arms"].update(height=1.98)
PROFILES["Blue Lock/Chigiri"].update(height=1.77, mass=65)
PROFILES["Blue Lock/Nagi"].update(height=1.90, mass=80)
PROFILES["Blue Lock/Isagi"].update(height=1.75, mass=68)
PROFILES["Blue Lock/Bachira"].update(height=1.76, mass=67)
PROFILES["Blue Lock/Barou"].update(height=1.87, mass=87)
PROFILES["Blue Lock/Rin"].update(height=1.86, mass=79)
PROFILES["Blue Lock/Gagamaru"].update(height=1.91, mass=85)
PROFILES["Blue Lock/Aiku"].update(height=1.90, mass=88)
PROFILES["Blue Lock/Tokimitsu"].update(height=1.83, mass=91)
PROFILES["Blue Lock/Shidou"].update(height=1.85, mass=80)
PROFILES["Survey Corps/Bertholdt"].update(height=1.92, mass=85)
PROFILES["Survey Corps/Reiner"].update(height=1.88, mass=95)
PROFILES["Survey Corps/Armin"].update(height=1.68, mass=60)
PROFILES["Survey Corps/Mikasa"].update(height=1.76, mass=70)
PROFILES["Bikini Bottom/Pearl"].update(height=1.98)
PROFILES["Peppa Pig/Gerald Giraffe"].update(height=2.03)
PROFILES["Kung Fu Panda/Mantis"].update(height=1.58, mass=52)
PROFILES["Kung Fu Panda/Tigress"].update(height=1.80, mass=78)
PROFILES["Kung Fu Panda/Tai Lung"].update(height=1.88, mass=92)

PROFILES["Omnitrix/Ben 10"].update(height=1.78, mass=74)
PROFILES["Omnitrix/Heatblast"].update(height=1.84, mass=80)
PROFILES["Omnitrix/Gwen"].update(height=1.72, mass=63)
PROFILES["Omnitrix/XLR8"].update(height=1.80, mass=67)
PROFILES["Omnitrix/Upgrade"].update(height=1.85, mass=85)
PROFILES["Omnitrix/Grey Matter"].update(height=1.58, mass=48)
PROFILES["Omnitrix/Stinkfly"].update(height=1.76, mass=65)
PROFILES["Omnitrix/Four Arms"].update(height=1.98, mass=120)
PROFILES["Omnitrix/Diamondhead"].update(height=1.92, mass=105)
PROFILES["Omnitrix/Kevin"].update(height=1.88, mass=94)
PROFILES["Omnitrix/Cannonbolt"].update(height=1.78, mass=115)
PROFILES["Omnitrix/Wildmutt"].update(height=1.80, mass=88)
PROFILES["Omnitrix/Buzzshock"].update(height=1.62, mass=55)
PROFILES["Omnitrix/Blitzwolfer"].update(height=1.88, mass=93)
PROFILES["Omnitrix/Ghostfreak"].update(height=1.85, mass=70)
PROFILES["Omnitrix/Ripjaws"].update(height=1.86, mass=89)
PROFILES["Omnitrix/Wildvine"].update(height=1.90, mass=77)
PROFILES["Omnitrix/Ditto"].update(height=1.66, mass=62)
PROFILES["Omnitrix/Way Big"].update(height=2.15, mass=125)
PROFILES["Omnitrix/Swampfire"].update(height=1.90, mass=94)
PROFILES["Titans/Starfire"].update(height=1.80, mass=73)
PROFILES["Titans/Beast Boy"].update(height=1.71, mass=65)
PROFILES["Titans/Kid Flash"].update(height=1.78, mass=70)
PROFILES["Titans/Robin"].update(height=1.75, mass=72)
PROFILES["Titans/Raven"].update(height=1.70, mass=62)
PROFILES["Titans/Jinx"].update(height=1.69, mass=60)
PROFILES["Titans/Speedy"].update(height=1.79, mass=75)
PROFILES["Titans/Terra"].update(height=1.73, mass=65)
PROFILES["Titans/Cyborg"].update(height=1.95, mass=115)
PROFILES["Titans/Bumblebee"].update(height=1.65, mass=58)
PROFILES["Titans/Aqualad"].update(height=1.87, mass=85)
PROFILES["Titans/Wonder Girl"].update(height=1.81, mass=78)
PROFILES["Titans/Jericho"].update(height=1.77, mass=68)
PROFILES["Titans/Mas y Menos"].update(height=1.65, mass=57)
PROFILES["Titans/Argent"].update(height=1.70, mass=62)
PROFILES["Titans/Red Star"].update(height=1.91, mass=100)
PROFILES["Titans/Hot Spot"].update(height=1.80, mass=77)
PROFILES["Titans/Herald"].update(height=1.83, mass=76)
PROFILES["Titans/Blackfire"].update(height=1.82, mass=75)
PROFILES["Titans/Ravager"].update(height=1.74, mass=69)
PROFILES["Horrid Henry/Henry"].update(height=1.74, mass=70)
PROFILES["Horrid Henry/Rude Ralph"].update(height=1.78, mass=76)
PROFILES["Horrid Henry/Clever Clare"].update(height=1.68, mass=60)
PROFILES["Horrid Henry/Margaret"].update(height=1.72, mass=65)
PROFILES["Horrid Henry/Perfect Peter"].update(height=1.66, mass=59)
PROFILES["Horrid Henry/Sour Susan"].update(height=1.70, mass=64)
PROFILES["Horrid Henry/Gorgeous Gurinder"].update(height=1.69, mass=61)
PROFILES["Horrid Henry/Moody Mike"].update(height=1.81, mass=83)
PROFILES["Horrid Henry/Aerobic Al"].update(height=1.80, mass=72)
PROFILES["Horrid Henry/Anxious Andrew"].update(height=1.73, mass=65)
PROFILES["Horrid Henry/Brainy Brian"].update(height=1.78, mass=69)
PROFILES["Horrid Henry/Weepy William"].update(height=1.70, mass=62)
PROFILES["Horrid Henry/Spotless Sam"].update(height=1.79, mass=73)
PROFILES["Horrid Henry/Goody Goody Gordon"].update(height=1.76, mass=70)
PROFILES["Horrid Henry/Stuck-up Steve"].update(height=1.82, mass=79)
PROFILES["Horrid Henry/Tidy Ted"].update(height=1.77, mass=71)
PROFILES["Horrid Henry/Lazy Linda"].update(height=1.68, mass=73)
PROFILES["Horrid Henry/Greedy Graham"].update(height=1.80, mass=98)
PROFILES["Horrid Henry/Prissy Polly"].update(height=1.69, mass=62)
PROFILES["Peppa Pig/Suzy Sheep"].update(height=1.68, mass=64)
PROFILES["Peppa Pig/Peppa"].update(height=1.70, mass=68)
PROFILES["Peppa Pig/Rebecca Rabbit"].update(height=1.73, mass=63)
PROFILES["Peppa Pig/Pedro Pony"].update(height=1.75, mass=72)
PROFILES["Peppa Pig/Miss Rabbit"].update(height=1.74, mass=68)
PROFILES["Peppa Pig/Mummy Pig"].update(height=1.75, mass=82)
PROFILES["Peppa Pig/Danny Dog"].update(height=1.78, mass=75)
PROFILES["Peppa Pig/Daddy Pig"].update(height=1.85, mass=120)
PROFILES["Peppa Pig/Grandpa Pig"].update(height=1.82, mass=94)
PROFILES["Peppa Pig/Emily Elephant"].update(height=1.84, mass=90)
PROFILES["Peppa Pig/Grampy Rabbit"].update(height=1.86, mass=87)
PROFILES["Peppa Pig/Mr Bull"].update(height=1.93, mass=115)
PROFILES["Peppa Pig/Dr Hamster"].update(height=1.65, mass=65)
PROFILES["Peppa Pig/Mr Potato"].update(height=1.77, mass=88)
PROFILES["Peppa Pig/Freddy Fox"].update(height=1.76, mass=69)
PROFILES["Peppa Pig/Candy Cat"].update(height=1.69, mass=62)
PROFILES["Peppa Pig/George"].update(height=1.58, mass=51)
PROFILES["Peppa Pig/Mr Dinosaur"].update(height=1.55, mass=48)
PROFILES["Peppa Pig/Gerald Giraffe"].update(height=2.03, mass=91)
PROFILES["Peppa Pig/Zoe Zebra"].update(height=1.72, mass=65)
PROFILES["Bikini Bottom/Larry"].update(height=1.90, mass=105)
PROFILES["Bikini Bottom/SpongeBob"].update(height=1.70, mass=65)
PROFILES["Bikini Bottom/Sandy"].update(height=1.75, mass=72)
PROFILES["Bikini Bottom/Plankton"].update(height=1.55, mass=48)
PROFILES["Bikini Bottom/Pearl"].update(height=1.98, mass=102)
PROFILES["Bikini Bottom/Squidward"].update(height=1.88, mass=74)
PROFILES["Bikini Bottom/Gary"].update(height=1.64, mass=64)
PROFILES["Bikini Bottom/Patrick"].update(height=1.80, mass=110)
PROFILES["Bikini Bottom/Mrs Puff"].update(height=1.71, mass=95)
PROFILES["Bikini Bottom/Karen"].update(height=1.74, mass=67)
PROFILES["Bikini Bottom/Flying Dutchman"].update(height=1.88, mass=79)
PROFILES["Bikini Bottom/Mermaid Man"].update(height=1.79, mass=92)
PROFILES["Bikini Bottom/Barnacle Boy"].update(height=1.84, mass=75)
PROFILES["Bikini Bottom/Man Ray"].update(height=1.90, mass=98)
PROFILES["Bikini Bottom/Dirty Bubble"].update(height=1.87, mass=100)
PROFILES["Bikini Bottom/Patchy"].update(height=1.78, mass=80)
PROFILES["Bikini Bottom/King Neptune"].update(height=1.95, mass=110)
PROFILES["Bikini Bottom/Old Man Jenkins"].update(height=1.69, mass=65)
PROFILES["Bikini Bottom/Mr Krabs"].update(height=1.80, mass=91)
PROFILES["Bikini Bottom/Bubble Bass"].update(height=1.85, mass=125)
PROFILES["Cul-de-sac/Eddy"].update(height=1.65, mass=69)
PROFILES["Cul-de-sac/Kevin"].update(height=1.83, mass=80)
PROFILES["Cul-de-sac/Nazz"].update(height=1.74, mass=65)
PROFILES["Cul-de-sac/Double D"].update(height=1.75, mass=60)
PROFILES["Cul-de-sac/Sarah"].update(height=1.70, mass=70)
PROFILES["Cul-de-sac/Marie Kanker"].update(height=1.74, mass=69)
PROFILES["Cul-de-sac/Lee Kanker"].update(height=1.78, mass=77)
PROFILES["Cul-de-sac/Ed"].update(height=1.93, mass=105)
PROFILES["Cul-de-sac/Rolf"].update(height=1.85, mass=92)
PROFILES["Cul-de-sac/May Kanker"].update(height=1.71, mass=66)
PROFILES["Cul-de-sac/Jimmy"].update(height=1.66, mass=58)
PROFILES["Cul-de-sac/Jonny"].update(height=1.73, mass=65)
PROFILES["Cul-de-sac/Plank"].update(height=1.55, mass=48)
PROFILES["Cul-de-sac/Victor"].update(height=1.85, mass=98)
PROFILES["Cul-de-sac/Wilfred"].update(height=1.73, mass=83)
PROFILES["Cul-de-sac/Gertrude"].update(height=1.72, mass=76)
PROFILES["Cul-de-sac/Nana"].update(height=1.64, mass=68)
PROFILES["Cul-de-sac/Jib"].update(height=1.65, mass=57)
PROFILES["Cul-de-sac/Eddy's Brother"].update(height=1.90, mass=98)
PROFILES["Elmore/Darwin"].update(height=1.68, mass=62)
PROFILES["Elmore/Gumball"].update(height=1.72, mass=65)
PROFILES["Elmore/Penny"].update(height=1.74, mass=64)
PROFILES["Elmore/Bobert"].update(height=1.84, mass=85)
PROFILES["Elmore/Anais"].update(height=1.58, mass=49)
PROFILES["Elmore/Mr Small"].update(height=1.86, mass=69)
PROFILES["Elmore/Tobias"].update(height=1.79, mass=78)
PROFILES["Elmore/Tina Rex"].update(height=1.98, mass=110)
PROFILES["Elmore/Hector"].update(height=2.12, mass=125)
PROFILES["Elmore/Carrie"].update(height=1.69, mass=56)
PROFILES["Elmore/Richard"].update(height=1.90, mass=135)
PROFILES["Elmore/Rob"].update(height=1.79, mass=72)
PROFILES["Elmore/Larry"].update(height=1.78, mass=70)
PROFILES["Elmore/Banana Joe"].update(height=1.71, mass=63)
PROFILES["Elmore/Principal Brown"].update(height=1.81, mass=88)
PROFILES["Elmore/Miss Simian"].update(height=1.73, mass=76)
PROFILES["Elmore/Rocky"].update(height=1.82, mass=81)
PROFILES["Elmore/Sussie"].update(height=1.66, mass=66)
PROFILES["Elmore/Nicole"].update(height=1.76, mass=72)
PROFILES["Elmore/Banana Barbara"].update(height=1.71, mass=67)
PROFILES["Danville/Perry"].update(height=1.74, mass=76)
PROFILES["Danville/Isabella"].update(height=1.69, mass=61)
PROFILES["Danville/Phineas"].update(height=1.70, mass=60)
PROFILES["Danville/Candace"].update(height=1.80, mass=66)
PROFILES["Danville/Ferb"].update(height=1.83, mass=67)
PROFILES["Danville/Baljeet"].update(height=1.68, mass=59)
PROFILES["Danville/Stacy"].update(height=1.71, mass=63)
PROFILES["Danville/Buford"].update(height=1.85, mass=100)
PROFILES["Danville/Doofenshmirtz"].update(height=1.90, mass=78)
PROFILES["Danville/Vanessa"].update(height=1.76, mass=65)
PROFILES["Danville/Norm"].update(height=1.95, mass=110)
PROFILES["Danville/Jeremy"].update(height=1.82, mass=78)
PROFILES["Danville/Ginger"].update(height=1.68, mass=60)
PROFILES["Danville/Major Monogram"].update(height=1.85, mass=90)
PROFILES["Danville/Carl"].update(height=1.77, mass=68)
PROFILES["Danville/Monty"].update(height=1.84, mass=83)
PROFILES["Danville/Irving"].update(height=1.72, mass=63)
PROFILES["Danville/Coltrane"].update(height=1.80, mass=76)
PROFILES["Danville/Linda"].update(height=1.72, mass=67)
PROFILES["Danville/Lawrence"].update(height=1.80, mass=79)
PROFILES["The Park/Rigby"].update(height=1.65, mass=59)
PROFILES["The Park/Pops"].update(height=1.88, mass=82)
PROFILES["The Park/Death"].update(height=1.90, mass=86)
PROFILES["The Park/Mordecai"].update(height=1.90, mass=79)
PROFILES["The Park/Techmo"].update(height=1.85, mass=84)
PROFILES["The Park/Eileen"].update(height=1.65, mass=62)
PROFILES["The Park/Margaret"].update(height=1.74, mass=65)
PROFILES["The Park/Skips"].update(height=1.92, mass=110)
PROFILES["The Park/Muscle Man"].update(height=1.75, mass=105)
PROFILES["The Park/Hi Five Ghost"].update(height=1.72, mass=63)
PROFILES["The Park/Gary"].update(height=1.85, mass=80)
PROFILES["The Park/Anti-Pops"].update(height=1.90, mass=96)
PROFILES["The Park/Guardians of Eternal Youth"].update(height=1.93, mass=103)
PROFILES["The Park/Thomas"].update(height=1.81, mass=78)
PROFILES["The Park/Party Horse"].update(height=1.88, mass=92)
PROFILES["The Park/CJ"].update(height=1.77, mass=75)
PROFILES["The Park/The Hammer"].update(height=1.90, mass=112)
PROFILES["The Park/Muscle Dad"].update(height=1.83, mass=104)
PROFILES["The Park/Benson"].update(height=1.78, mass=76)
PROFILES["The Park/Audrey"].update(height=1.71, mass=64)
PROFILES["Land of Ooo/Marceline"].update(height=1.77, mass=65)
PROFILES["Land of Ooo/Finn"].update(height=1.78, mass=74)
PROFILES["Land of Ooo/Flame Princess"].update(height=1.72, mass=64)
PROFILES["Land of Ooo/Ice King"].update(height=1.87, mass=85)
PROFILES["Land of Ooo/Jake"].update(height=1.78, mass=92)
PROFILES["Land of Ooo/BMO"].update(height=1.58, mass=52)
PROFILES["Land of Ooo/Lady Rainicorn"].update(height=1.85, mass=75)
PROFILES["Land of Ooo/Billy"].update(height=2.00, mass=115)
PROFILES["Land of Ooo/Lich"].update(height=1.98, mass=104)
PROFILES["Land of Ooo/Huntress Wizard"].update(height=1.75, mass=68)
PROFILES["Land of Ooo/Magic Man"].update(height=1.81, mass=74)
PROFILES["Land of Ooo/Prismo"].update(height=1.80, mass=67)
PROFILES["Land of Ooo/Death"].update(height=1.91, mass=90)
PROFILES["Land of Ooo/Peppermint Butler"].update(height=1.64, mass=62)
PROFILES["Land of Ooo/Susan Strong"].update(height=1.90, mass=108)
PROFILES["Land of Ooo/Lemongrab"].update(height=1.85, mass=70)
PROFILES["Land of Ooo/LSP"].update(height=1.69, mass=83)
PROFILES["Land of Ooo/Tree Trunks"].update(height=1.58, mass=69)
PROFILES["Land of Ooo/Princess Bubblegum"].update(height=1.75, mass=65)
PROFILES["Land of Ooo/Fionna"].update(height=1.78, mass=74)
PROFILES["Land of Ooo/Cake"].update(height=1.74, mass=83)

PROFILES["Survey Corps/Eren"].update(height=1.83, mass=82)

PROFILES["Survey Corps/Hange"].update(height=1.70, mass=65)

PROFILES["Survey Corps/Jean"].update(height=1.90, mass=85)

PROFILES["Survey Corps/Sasha"].update(height=1.73, mass=65)

PROFILES["Survey Corps/Annie"].update(height=1.63, mass=58)

PROFILES["Survey Corps/Connie"].update(height=1.80, mass=74)

PROFILES["Survey Corps/Zeke"].update(height=1.83, mass=92)

PROFILES["Survey Corps/Pieck"].update(height=1.55, mass=52)

PROFILES["Survey Corps/Porco"].update(height=1.75, mass=78)

PROFILES["Survey Corps/Ymir"].update(height=1.72, mass=65)

PROFILES["Survey Corps/Historia"].update(height=1.55, mass=50)

PROFILES["Survey Corps/Marco"].update(height=1.78, mass=74)

PROFILES["Survey Corps/Kenny"].update(height=1.90, mass=88)

PROFILES["Survey Corps/Erwin"].update(height=1.88, mass=92)

PROFILES["Survey Corps/Moblit"].update(height=1.76, mass=70)

PROFILES["Survey Corps/Floch"].update(height=1.75, mass=73)

PROFILES["Blue Lock/Reo"].update(height=1.85, mass=78)

PROFILES["Blue Lock/Karasu"].update(height=1.83, mass=77)

PROFILES["Blue Lock/Niko"].update(height=1.73, mass=63)

PROFILES["Blue Lock/Yukimiya"].update(height=1.84, mass=75)

PROFILES["Blue Lock/Kunigami"].update(height=1.88, mass=88)

PROFILES["Blue Lock/Otoya"].update(height=1.77, mass=69)

PROFILES["Blue Lock/Hiori"].update(height=1.83, mass=72)

PROFILES["Blue Lock/Fukaku"].update(height=1.91, mass=84)

PROFILES["Blue Lock/Kurona"].update(height=1.68, mass=63)

PROFILES["Blue Lock/Zantetsu"].update(height=1.87, mass=78)

PROFILES["Blue Lock/Nanase"].update(height=1.78, mass=71)

PROFILES["Raimon/Axel"].update(height=1.80, mass=76)

PROFILES["Raimon/Shawn"].update(height=1.78, mass=71)

PROFILES["Raimon/Nathan"].update(height=1.77, mass=67)

PROFILES["Raimon/Jude"].update(height=1.79, mass=73)

PROFILES["Raimon/Erik"].update(height=1.75, mass=69)

PROFILES["Raimon/Bobby"].update(height=1.83, mass=81)

PROFILES["Raimon/Tod"].update(height=1.63, mass=58)

PROFILES["Raimon/Jack"].update(height=1.93, mass=115)

PROFILES["Raimon/Scotty"].update(height=1.60, mass=57)

PROFILES["Raimon/Jim"].update(height=1.74, mass=65)

PROFILES["Raimon/Mark"].update(height=1.78, mass=77)

PROFILES["Raimon/Darren"].update(height=1.73, mass=70)

PROFILES["Raimon/Kevin"].update(height=1.84, mass=83)

PROFILES["Raimon/Xavier"].update(height=1.80, mass=75)

PROFILES["Raimon/Austin"].update(height=1.65, mass=60)

PROFILES["Raimon/Hurley"].update(height=1.85, mass=82)

PROFILES["Raimon/Jordan"].update(height=1.69, mass=63)

PROFILES["Raimon/Thor"].update(height=1.95, mass=105)

PROFILES["Raimon/Silvia"].update(height=1.68, mass=60)

PROFILES["Raimon/Caleb"].update(height=1.75, mass=72)

PROFILES["Raimon/Archer"].update(height=1.90, mass=91)

PROFILES["Galactik Football/D'Jok"].update(height=1.83, mass=78)

PROFILES["Galactik Football/Micro-Ice"].update(height=1.70, mass=64)

PROFILES["Galactik Football/Sinedd"].update(height=1.85, mass=81)

PROFILES["Galactik Football/Rocket"].update(height=1.82, mass=77)

PROFILES["Galactik Football/Tia"].update(height=1.75, mass=66)

PROFILES["Galactik Football/Mark"].update(height=1.80, mass=76)

PROFILES["Galactik Football/Mei"].update(height=1.74, mass=65)

PROFILES["Galactik Football/Thran"].update(height=1.88, mass=87)

PROFILES["Galactik Football/Luur"].update(height=1.92, mass=90)

PROFILES["Galactik Football/Lun-Zia"].update(height=1.76, mass=69)

PROFILES["Galactik Football/Ahito"].update(height=1.85, mass=81)

PROFILES["Galactik Football/Yuki"].update(height=1.73, mass=68)

PROFILES["Galactik Football/Kernor"].update(height=1.90, mass=92)

PROFILES["Galactik Football/Nikki 4"].update(height=1.79, mass=70)

PROFILES["Galactik Football/Warren"].update(height=1.88, mass=85)

PROFILES["Galactik Football/Stevens"].update(height=1.84, mass=80)

PROFILES["Galactik Football/Artegor"].update(height=1.86, mass=83)

PROFILES["Galactik Football/Corso"].update(height=1.89, mass=90)

PROFILES["Galactik Football/Clamp"].update(height=1.77, mass=75)

PROFILES["Galactik Football/Bleylock"].update(height=1.85, mass=84)

PROFILES["Naruto/Naruto"].update(height=1.80, mass=76)

PROFILES["Naruto/Rock Lee"].update(height=1.77, mass=72)

PROFILES["Naruto/Minato"].update(height=1.79, mass=73)

PROFILES["Naruto/Sasuke"].update(height=1.82, mass=75)

PROFILES["Naruto/Shikamaru"].update(height=1.76, mass=69)

PROFILES["Naruto/Kakashi"].update(height=1.81, mass=77)

PROFILES["Naruto/Neji"].update(height=1.75, mass=70)

PROFILES["Naruto/Choji"].update(height=1.83, mass=112)

PROFILES["Naruto/Might Guy"].update(height=1.84, mass=84)

PROFILES["Naruto/Kiba"].update(height=1.78, mass=76)

PROFILES["Naruto/Gaara"].update(height=1.74, mass=68)

PROFILES["Naruto/Itachi"].update(height=1.78, mass=67)

PROFILES["Naruto/Sakura"].update(height=1.65, mass=61)

PROFILES["Naruto/Hinata"].update(height=1.63, mass=58)

PROFILES["Naruto/Sai"].update(height=1.75, mass=68)

PROFILES["Naruto/Killer Bee"].update(height=1.92, mass=99)

PROFILES["Naruto/Yamato"].update(height=1.78, mass=78)

PROFILES["Naruto/Shino"].update(height=1.85, mass=79)

PROFILES["Naruto/Madara"].update(height=1.80, mass=83)

PROFILES["Naruto/Obito"].update(height=1.82, mass=80)

PROFILES["Naruto/Tenten"].update(height=1.66, mass=62)

PROFILES["Dragon Ball/Gohan"].update(height=1.76, mass=78)

PROFILES["Dragon Ball/Goku"].update(height=1.75, mass=85)

PROFILES["Dragon Ball/Vegeta"].update(height=1.64, mass=72)

PROFILES["Dragon Ball/Trunks"].update(height=1.70, mass=73)

PROFILES["Dragon Ball/Frieza"].update(height=1.58, mass=58)

PROFILES["Dragon Ball/Krillin"].update(height=1.58, mass=64)

PROFILES["Dragon Ball/Android 18"].update(height=1.69, mass=65)

PROFILES["Dragon Ball/Piccolo"].update(height=2.05, mass=110)

PROFILES["Dragon Ball/Android 16"].update(height=2.02, mass=120)

PROFILES["Dragon Ball/Yamcha"].update(height=1.83, mass=82)

PROFILES["Dragon Ball/Tien"].update(height=1.87, mass=90)

PROFILES["Dragon Ball/Cell"].update(height=1.98, mass=105)

PROFILES["Dragon Ball/Android 17"].update(height=1.73, mass=72)

PROFILES["Dragon Ball/Majin Buu"].update(height=1.88, mass=120)

PROFILES["Dragon Ball/Goten"].update(height=1.68, mass=65)

PROFILES["Dragon Ball/Videl"].update(height=1.64, mass=60)

PROFILES["Dragon Ball/Chiaotzu"].update(height=1.55, mass=48)

PROFILES["Dragon Ball/Beerus"].update(height=1.81, mass=70)

PROFILES["Dragon Ball/Whis"].update(height=1.95, mass=79)

PROFILES["Sonic/Silver"].update(height=1.74, mass=67)

PROFILES["Sonic/Shadow"].update(height=1.73, mass=72)

PROFILES["Sonic/Amy"].update(height=1.65, mass=60)

PROFILES["Sonic/Tails"].update(height=1.60, mass=53)

PROFILES["Sonic/Rouge"].update(height=1.74, mass=68)

PROFILES["Sonic/Blaze"].update(height=1.73, mass=63)

PROFILES["Sonic/Knuckles"].update(height=1.80, mass=95)

PROFILES["Sonic/Vector"].update(height=1.93, mass=112)

PROFILES["Sonic/Espio"].update(height=1.78, mass=73)

PROFILES["Sonic/Big"].update(height=1.98, mass=140)

PROFILES["Sonic/Metal Sonic"].update(height=1.71, mass=75)

PROFILES["Sonic/Jet"].update(height=1.75, mass=68)

PROFILES["Sonic/Omega"].update(height=1.95, mass=120)

PROFILES["Sonic/Cream"].update(height=1.55, mass=48)

PROFILES["Sonic/Charmy"].update(height=1.58, mass=50)

PROFILES["Sonic/Tangle"].update(height=1.73, mass=65)

PROFILES["Sonic/Storm"].update(height=1.90, mass=105)

PROFILES["Sonic/Chaos"].update(height=1.92, mass=90)

PROFILES["Sonic/Wave"].update(height=1.74, mass=64)

PROFILES["Kung Fu Panda/Monkey"].update(height=1.73, mass=72)

PROFILES["Kung Fu Panda/Shifu"].update(height=1.58, mass=55)

PROFILES["Kung Fu Panda/Crane"].update(height=1.90, mass=72)

PROFILES["Kung Fu Panda/Ox"].update(height=1.90, mass=108)

PROFILES["Kung Fu Panda/Master Rhino"].update(height=1.98, mass=120)

PROFILES["Kung Fu Panda/Croc"].update(height=1.88, mass=96)

PROFILES["Kung Fu Panda/Li Shan"].update(height=1.85, mass=118)

PROFILES["Kung Fu Panda/Kai"].update(height=2.00, mass=125)

PROFILES["Kung Fu Panda/Lord Shen"].update(height=1.85, mass=70)

PROFILES["Kung Fu Panda/Zhen"].update(height=1.68, mass=62)

PROFILES["Kung Fu Panda/Viper"].update(height=1.70, mass=52)

PROFILES["Kung Fu Panda/Chameleon"].update(height=1.58, mass=50)

PROFILES["Kung Fu Panda/Mei Mei"].update(height=1.74, mass=95)

PROFILES["Kung Fu Panda/Mr Ping"].update(height=1.68, mass=62)

PROFILES["Kung Fu Panda/Master Bear"].update(height=1.95, mass=115)

PROFILES["Kung Fu Panda/Master Chicken"].update(height=1.74, mass=70)

PROFILES["Looney Tunes/Bugs Bunny"].update(height=1.85, mass=74)

PROFILES["Looney Tunes/Taz"].update(height=1.72, mass=95)

PROFILES["Looney Tunes/Road Runner"].update(height=1.85, mass=65)

PROFILES["Looney Tunes/Coyote"].update(height=1.88, mass=72)

PROFILES["Looney Tunes/Daffy"].update(height=1.75, mass=68)

PROFILES["Looney Tunes/Speedy"].update(height=1.58, mass=51)

PROFILES["Looney Tunes/Lola"].update(height=1.77, mass=65)

PROFILES["Looney Tunes/Foghorn"].update(height=1.95, mass=108)

PROFILES["Looney Tunes/Sam"].update(height=1.60, mass=78)

PROFILES["Looney Tunes/Sylvester"].update(height=1.82, mass=77)

PROFILES["Looney Tunes/Barnyard Dawg"].update(height=1.83, mass=85)

PROFILES["Looney Tunes/Marvin"].update(height=1.60, mass=56)

PROFILES["Looney Tunes/Elmer Fudd"].update(height=1.69, mass=85)

PROFILES["Looney Tunes/Tweety"].update(height=1.55, mass=48)

PROFILES["Looney Tunes/Gossamer"].update(height=2.05, mass=125)

PROFILES["Looney Tunes/Michigan J Frog"].update(height=1.71, mass=65)

PROFILES["Looney Tunes/Witch Hazel"].update(height=1.68, mass=76)

PROFILES["Looney Tunes/Porky"].update(height=1.70, mass=92)

PROFILES["Looney Tunes/Pepe Le Pew"].update(height=1.76, mass=72)

PROFILES["Looney Tunes/Henery Hawk"].update(height=1.58, mass=58)

PROFILES["Springfield/Bart"].update(height=1.65, mass=59)

PROFILES["Springfield/Nelson"].update(height=1.78, mass=86)

PROFILES["Springfield/Otto"].update(height=1.83, mass=78)

PROFILES["Springfield/Lisa"].update(height=1.60, mass=53)

PROFILES["Springfield/Marge"].update(height=1.78, mass=70)

PROFILES["Springfield/Apu"].update(height=1.77, mass=73)

PROFILES["Springfield/Flanders"].update(height=1.83, mass=82)

PROFILES["Springfield/Willie"].update(height=1.88, mass=98)

PROFILES["Springfield/Wolfcastle"].update(height=1.95, mass=115)

PROFILES["Springfield/Moe"].update(height=1.75, mass=72)

PROFILES["Springfield/Carl"].update(height=1.80, mass=80)

PROFILES["Springfield/Homer"].update(height=1.83, mass=105)

PROFILES["Springfield/Sideshow Bob"].update(height=1.93, mass=78)

PROFILES["Springfield/Krusty"].update(height=1.80, mass=88)

PROFILES["Springfield/Milhouse"].update(height=1.64, mass=58)

PROFILES["Springfield/Barney"].update(height=1.83, mass=120)

PROFILES["Springfield/Lenny"].update(height=1.81, mass=77)

PROFILES["Springfield/Wiggum"].update(height=1.80, mass=110)

PROFILES["Springfield/Jimbo"].update(height=1.82, mass=83)

PROFILES["Springfield/Martin Prince"].update(height=1.67, mass=68)

def estimate_height(p, key):
    """Human-equivalent stature of a professional at this position, metres."""
    aerial = clamp((p.get('aerial', 60)-60)/18, -2.5, 2.5)
    own = clamp(random.Random(key+':height').gauss(0., 1.), -2.5, 2.5)
    z = AERIAL_CORRELATION*aerial + (1-AERIAL_CORRELATION**2)**.5*own
    return round(STATURE.get(p.get('pos'), 1.81) + STATURE_SD*clamp(z, -2.5, 2.5), 2)

# How often each running style turns up before a player's body, standout
# attributes and traits tilt the odds; the plain style is the most common.
# Base weights are game-design choices; the tilts follow sprint research:
# athletes rely on either step length or step frequency, a personal signature
# (Salo et al. 2011, 52 elite sprinters), taller ones more on length; early
# acceleration comes from longer steps driven by propulsive force, later from
# step frequency (Nagahara et al. 2018, soccer players); faster sprinters
# reach top speed on frequency; the arms counter the legs' push. Position is
# not used: it sets what a player runs to do, not how they run.
GAIT_BASE = dict(textbook=3., long_strider=1., quick_stepper=1., pumping_arms=1., compact_arms=1.,
                 loose_elbows=.8, wide_carriage=.8, tucked=.8, rolling_hips=.8, stiff_hips=.8,
                 left_dominant=1., right_dominant=.5, off_beat=.5, uneven_elbows=.5, powerful=.8)
# A standout attribute (above 80, most at 99) makes the styles it fits up to
# three times as likely.
GAIT_ATTRIBUTE = dict(
    strength=('powerful', 'long_strider', 'wide_carriage'),   # propulsive force: longer steps
    acceleration=('quick_stepper', 'pumping_arms'),         # frequency, strong arm drive
    pace=('pumping_arms', 'powerful'),                      # top speed: strong drive and force
    agility=('quick_stepper', 'compact_arms'),
    balance=('textbook', 'tucked'), flair=('loose_elbows', 'off_beat', 'rolling_hips'),
    technique=('textbook', 'compact_arms'))
# Stature: about two thirds of the way from 1.70 to 1.95 m doubles a
# length-reliant style, and the reverse for a frequency-reliant one.
GAIT_HEIGHT = dict(long_strider=1., stiff_hips=.5, quick_stepper=-1.)
GAIT_TRAIT = dict(flair=('loose_elbows', 'rolling_hips'), rapid=('pumping_arms', 'quick_stepper'),
                  physical=('powerful', 'wide_carriage'), power=('powerful', 'long_strider'),
                  dribbler=('quick_stepper', 'loose_elbows'), composed=('textbook',),
                  lazy=('compact_arms', 'stiff_hips'), slow=('stiff_hips', 'long_strider'),
                  tireless=('textbook', 'compact_arms'))

def gait_weights(p):
    weights = dict(GAIT_BASE)
    for attr, names in GAIT_ATTRIBUTE.items():
        standout = clamp((p.get(attr, 60)-80)/19, 0., 1.)
        for name in names:
            weights[name] *= 1+2*standout
    tall = clamp((p.get('height', 1.82)-1.82)/.125, -1., 1.)
    for name, sign in GAIT_HEIGHT.items():
        weights[name] *= 2**(sign*tall)
    for trait in p.get('traits', ()):
        for name in GAIT_TRAIT.get(trait, ()):
            weights[name] *= 2.
    return weights

def choose_gait_style(p, key):
    """A player's running style, fixed per player, tilted by role and ability."""
    weights = gait_weights(p)
    return random.Random(key+':gait').choices(list(weights), list(weights.values()))[0]

# How far a rating not given strays from what the player's given ones suggest
# (standard deviation; a skill or habit strays 10). Design choices: the body's
# ratings stay near what is measured (acceleration with agility .39-.65, top speed
# with agility .60-.74, Hornikova et al. 2021; strength with jump .57-.65,
# Suarez-Arrones et al. 2020).
STRAY = dict(acceleration=5, agility=5, balance=5, shot_power=4, jumping_reach=14)

# Position-specific overall: display summary, not an additional ability.
OVERALL_WEIGHTS = {
    'GK': dict(gk_reflexes=25, gk_positioning=25, gk_handling=20, gk_diving=20, gk_kicking=10),
    'CB': dict(defend=20, marking=15, positioning=15, anticipation=15, strength=10, jumping_reach=10, pace=5, passing=5, composure=5),
    'LB': dict(defend=15, marking=10, positioning=10, pace=15, acceleration=10, stamina=15, delivery=10, passing=10, decision=5),
    'DM': dict(positioning=20, anticipation=15, defend=15, passing=15, decision=10, stamina=10, strength=5, first_touch=5, composure=5),
    'CM': dict(passing=20, vision=15, decision=15, first_touch=10, technique=10, stamina=10, positioning=10, composure=10),
    'AM': dict(vision=20, passing=15, decision=15, technique=10, dribbling=10, first_touch=10, finish=10, off_the_ball=10),
    'LM': dict(delivery=20, dribbling=15, pace=15, acceleration=10, stamina=10, passing=10, off_the_ball=10, decision=10),
    'LW': dict(dribbling=20, acceleration=15, pace=10, finish=15, off_the_ball=15, first_touch=10, delivery=10, composure=5),
    'ST': dict(finish=25, off_the_ball=20, composure=15, first_touch=10, anticipation=10, acceleration=10, heading=5, shot_power=5),
}

def overall(p):
    weights = OVERALL_WEIGHTS[{'RB':'LB', 'RM':'LM', 'RW':'LW'}.get(p['pos'], p['pos'])]
    return round(sum(p[attr]*weight for attr,weight in weights.items())/100)


def add_universal_attributes(p, key):
    """Fill in the ratings a player was not given. Each strays on its own, so
    adding a rating leaves everyone's others as they were."""
    p.setdefault('height', estimate_height(p, key))
    tr=p['traits']
    d,pa,de,pace=p['decision'],p['passing'],p['defend'],p['pace']
    composure,delivery=.5*d+2.5*p['temperament'],.65*pa+.35*d
    bases=dict(composure=composure, delivery=delivery, penalty=.65*p['finish']+.35*composure, jumping_reach=p['aerial'], vision=.6*d+.4*pa, anticipation=.7*d+.3*de, concentration=.5*d+2.5*p['consistency'], positioning=.6*de+.4*d, off_the_ball=.7*d+.3*pace, teamwork=.5*d+2.5*p['professionalism'], technique=.6*pa+.4*p['finish'], first_touch=.7*pa+.3*d, dribbling=.5*pa+.3*pace+.2*p['finish'], agility=.7*pace+.3*d, acceleration=pace, balance=.5*p['strength']+.5*pace, work_rate=.6*p['stamina']+2*p['professionalism'], flair=.5*pa+.5*p['finish'], aggression=40+2*p['dirtiness'], long_passing=.8*pa+.2*d, heading=.6*p['aerial']+.4*p['finish'], marking=.7*de+.3*d, long_shots=.8*p['finish']+.2*pa, shot_power=.5*p['strength']+.3*pace+.2*p['aerial'], free_kicks=.6*delivery+.4*p['finish'], gk_reflexes=.8*p['keeping']+.2*pace, gk_handling=.9*p['keeping']+.1*d, gk_positioning=.8*p['keeping']+.2*d, gk_diving=.8*p['keeping']+.2*pace, gk_kicking=.6*p['keeping']+.4*pa, determination=2.5*p['professionalism']+2.5*p['ambition'], bravery=2.5*p['ambition']+2.5*p['important_matches'], leadership=.5*d+2.5*p['professionalism'], pressure=2.5*p['temperament']+2.5*p['important_matches'])
    # Physical striking power: peak foot speed from lower-limb strength and explosive
    # power (sprint, jump). Contact quality belongs to technique, applied as execution error.
    bonuses={'vision':('vision',), 'concentration':('consistent','composed'), 'dribbling':('dribbler','flair'), 'acceleration':('rapid',), 'work_rate':('press','tireless'), 'flair':('flair',), 'aggression':('aggressive',), 'bravery':('aggressive','blocker','leader'), 'shot_power':('power',)}
    for attr,base in bases.items():
        adjustment=10*any(t in tr for t in bonuses.get(attr,()))
        if attr=='concentration' and 'distracted' in tr: adjustment-=20
        if attr=='work_rate' and 'lazy' in tr: adjustment-=20
        own=base+adjustment+STRAY.get(attr,10)*clamp(random.Random(key+':'+attr).gauss(0,1),-2.5,2.5)
        # Past the top of the scale it strays down instead, or the best would all be 99.
        p.setdefault(attr,round(clamp(99-abs(99-own),1,99)))
    p.setdefault('gait_style', choose_gait_style(p, key))
    p['ovr'] = overall(p)

def add_benches(s):
    for t,raw in BENCHES.items():
        for entry in raw.split(','):
            n,pos,o=entry.split(':'); k=t+'/'+n; o=int(o)
            if k in s['players']: continue
            rng=random.Random(k); attack=pos in ('ST','LW','RW','AM'); defense=pos in ('CB','LB','RB','DM'); mid=pos in ('CM','AM','DM','LM','RM')
            q=dict(name=n,pos=pos,ovr=o,traits=[],fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
            for attr,offset in zip(PROFILE_KEYS[:8],[4 if attack else -24,3 if mid else -7,5 if defense else -23,-5,-8,-10,-5,0]):
                q[attr]=clamp(o+offset+rng.randint(-5,5),10,99)
            q['keeping']=o if pos=='GK' else 15
            q.update({attr:rng.randint(8,16) for attr in PROFILE_KEYS[9:]})
            q.update(PROFILES.get(k, {}))
            q['traits']=TRAITS.get(k, '').split()
            s['players'][k]=q
    for key,p in s['players'].items():
        add_universal_attributes(p,key)
    return s

def new():
    teams={}; players={}
    for t,raw in ROSTERS.items():
        teams[t]=[]
        for n,pos,o in [x.split(':') for x in raw.split(',')]:
            key=t+'/'+n; o=int(o); tr=TRAITS[key].split()
            p=dict(name=n,pos=pos,ovr=o,traits=tr,**{attr:PROFILES[key][attr] for attr in PROFILE_KEYS[:9]},fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
            p.update(PROFILES[key]); players[key]=p; teams[t].append(key)
    s=dict(day=1,teams=teams,players=players,history=[],seed=20261219)
    for h,a,g1,g2 in FIRST:
        s['history'].append(dict(day=1,home=h,away=a,score=[len(g1),len(g2)],goals=[dict(team=t,player=n) for t,gs in [(h,g1),(a,g2)] for n in gs]))
        for t,gs in [(h,g1),(a,g2)]:
            for k in teams[t]: players[k]['apps']+=1; players[k]['goals']+=gs.count(players[k]['name'])
    players['Horrid Henry/Margaret']['ban']=1; players['Land of Ooo/Lich']['yellows']=1; players['Danville/Doofenshmirtz']['yellows']=1
    return add_benches(s)
