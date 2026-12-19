import random, json, argparse, math
from pathlib import Path
from collections import Counter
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
'Land of Ooo': 'Marceline:LW:92,Finn:ST:93,Flame Princess:RW:89,Ice King:CM:84,Jake:AM:94,BMO:CM:79,Lady Rainicorn:LB:85,Billy:CB:91,Lich:CB:94,Huntress Wizard:RB:86,Magic Man:GK:86'}
TRAITS={'Omnitrix/Ben 10': 'flair inconsistent', 'Omnitrix/Heatblast': 'power longshot', 'Omnitrix/Gwen': 'vision composed', 'Omnitrix/XLR8': 'rapid dribbler', 'Omnitrix/Upgrade': 'vision adaptable', 'Omnitrix/Grey Matter': 'vision composed', 'Omnitrix/Stinkfly': 'rapid crosser', 'Omnitrix/Four Arms': 'aerial physical', 'Omnitrix/Diamondhead': 'physical blocker', 'Omnitrix/Kevin': 'physical aggressive', 'Omnitrix/Cannonbolt': 'consistent reflexes', 'Titans/Starfire': 'power rapid', 'Titans/Beast Boy': 'flair adaptable', 'Titans/Kid Flash': 'rapid dribbler', 'Titans/Robin': 'leader press', 'Titans/Raven': 'composed vision', 'Titans/Jinx': 'flair longshot', 'Titans/Speedy': 'crosser vision', 'Titans/Terra': 'blocker inconsistent', 'Titans/Cyborg': 'physical leader', 'Titans/Bumblebee': 'rapid press', 'Titans/Aqualad': 'reflexes composed', 'Horrid Henry/Henry': 'argues flair', 'Horrid Henry/Rude Ralph': 'flair inconsistent', 'Horrid Henry/Clever Clare': 'vision composed', 'Horrid Henry/Margaret': 'argues aggressive', 'Horrid Henry/Perfect Peter': 'composed consistent', 'Horrid Henry/Sour Susan': 'aggressive press', 'Horrid Henry/Gorgeous Gurinder': 'crosser flair', 'Horrid Henry/Moody Mike': 'aggressive blocker', 'Horrid Henry/Aerobic Al': 'tireless physical', 'Horrid Henry/Anxious Andrew': 'nervous distracted', 'Horrid Henry/Brainy Brian': 'vision nervous', 'Peppa Pig/Suzy Sheep': 'press argues', 'Peppa Pig/Peppa': 'flair press', 'Peppa Pig/Rebecca Rabbit': 'crosser consistent', 'Peppa Pig/Pedro Pony': 'distracted slow', 'Peppa Pig/Miss Rabbit': 'tireless adaptable', 'Peppa Pig/Mummy Pig': 'leader composed', 'Peppa Pig/Danny Dog': 'press rapid', 'Peppa Pig/Daddy Pig': 'physical distracted', 'Peppa Pig/Grandpa Pig': 'leader aerial', 'Peppa Pig/Emily Elephant': 'physical aerial', 'Peppa Pig/Grampy Rabbit': 'reflexes leader', 'Bikini Bottom/Larry': 'physical rapid', 'Bikini Bottom/SpongeBob': 'press tireless', 'Bikini Bottom/Sandy': 'physical tireless', 'Bikini Bottom/Plankton': 'vision flair', 'Bikini Bottom/Pearl': 'aerial physical', 'Bikini Bottom/Squidward': 'lazy longshot', 'Bikini Bottom/Gary': 'slow composed', 'Bikini Bottom/Patrick': 'distracted physical', 'Bikini Bottom/Mrs Puff': 'blocker nervous', 'Bikini Bottom/Karen': 'vision consistent', 'Bikini Bottom/Flying Dutchman': 'reflexes inconsistent', 'Cul-de-sac/Eddy': 'flair argues', 'Cul-de-sac/Kevin': 'rapid power', 'Cul-de-sac/Nazz': 'composed crosser', 'Cul-de-sac/Double D': 'vision composed', 'Cul-de-sac/Sarah': 'aggressive argues', 'Cul-de-sac/Marie Kanker': 'flair press', 'Cul-de-sac/Lee Kanker': 'physical aggressive', 'Cul-de-sac/Ed': 'physical distracted', 'Cul-de-sac/Rolf': 'tireless physical', 'Cul-de-sac/May Kanker': 'nervous crosser', 'Cul-de-sac/Jimmy': 'nervous reflexes', 'Elmore/Darwin': 'press composed', 'Elmore/Gumball': 'flair inconsistent', 'Elmore/Penny': 'adaptable dribbler', 'Elmore/Bobert': 'consistent vision', 'Elmore/Anais': 'vision composed', 'Elmore/Mr Small': 'flair inconsistent', 'Elmore/Tobias': 'flair distracted', 'Elmore/Tina Rex': 'physical aggressive', 'Elmore/Hector': 'aerial physical', 'Elmore/Carrie': 'composed blocker', 'Elmore/Richard': 'lazy distracted', 'Danville/Perry': 'consistent composed', 'Danville/Isabella': 'press crosser', 'Danville/Phineas': 'vision flair', 'Danville/Candace': 'argues nervous', 'Danville/Ferb': 'vision composed', 'Danville/Baljeet': 'vision nervous', 'Danville/Stacy': 'composed crosser', 'Danville/Buford': 'physical aggressive', 'Danville/Doofenshmirtz': 'inconsistent flair', 'Danville/Vanessa': 'composed blocker', 'Danville/Norm': 'consistent reflexes', 'The Park/Rigby': 'lazy inconsistent', 'The Park/Pops': 'composed power', 'The Park/Death': 'composed rapid', 'The Park/Mordecai': 'flair nervous', 'The Park/Techmo': 'vision consistent', 'The Park/Eileen': 'vision composed', 'The Park/Margaret': 'crosser composed', 'The Park/Skips': 'blocker composed', 'The Park/Muscle Man': 'physical aggressive', 'The Park/Hi Five Ghost': 'rapid blocker', 'The Park/Gary': 'reflexes composed', 'Land of Ooo/Marceline': 'flair dribbler', 'Land of Ooo/Finn': 'press leader', 'Land of Ooo/Flame Princess': 'power aggressive', 'Land of Ooo/Ice King': 'inconsistent longshot', 'Land of Ooo/Jake': 'flair adaptable', 'Land of Ooo/BMO': 'vision consistent', 'Land of Ooo/Lady Rainicorn': 'crosser rapid', 'Land of Ooo/Billy': 'physical leader', 'Land of Ooo/Lich': 'physical aggressive', 'Land of Ooo/Huntress Wizard': 'composed blocker', 'Land of Ooo/Magic Man': 'inconsistent flair'}
TACTICS=dict(zip(ROSTERS,[(.58,.65),(.65,.7),(.35,.4),(.38,.3),(.55,.65),(.4,.45),(.62,.55),(.7,.55),(.48,.55),(.6,.6)])) # possession preference, pressing
FIRST=[('Omnitrix','Titans',['Ben 10','Four Arms'],['Starfire','Raven']),('Horrid Henry','Peppa Pig',['Henry'],['Miss Rabbit','Miss Rabbit','Peppa']),('Bikini Bottom','Cul-de-sac',['SpongeBob','SpongeBob','Sandy'],['Kevin']),('Elmore','Danville',['Gumball','Darwin'],['Perry','Ferb','Perry']),('The Park','Land of Ooo',['Pops','Pops'],['Finn','Marceline'])]
def clamp(x,a,b): return max(a,min(b,x))
def mean(xs): return sum(xs)/max(1,len(xs))
def fixtures():
    # Circle rotation, with the established first round fixed.
    a=[x[0] for x in FIRST]+[x[1] for x in FIRST][::-1]; rounds=[]
    for i in range(9):
        rounds.append([(a[j],a[-1-j]) if (i+j)%2==0 or i==0 else (a[-1-j],a[j]) for j in range(5)])
        a=[a[0],a[-1],*a[1:-1]]
    return rounds+[[(b,a) for a,b in r] for r in rounds]
PROFILE_ROWS=[[94, 88, 65, 89, 82, 76, 88, 77, 15, 12, 11, 10, 17, 8, 19, 18, 8], [91, 78, 52, 84, 77, 70, 83, 75, 15, 14, 13, 12, 15, 8, 13, 15, 8], [80, 96, 72, 78, 55, 48, 87, 97, 15, 17, 18, 17, 17, 7, 17, 17, 3], [78, 77, 60, 99, 48, 45, 89, 81, 15, 15, 15, 15, 15, 8, 14, 16, 4], [72, 94, 83, 76, 75, 65, 86, 94, 15, 17, 17, 16, 15, 5, 19, 15, 4], [48, 96, 65, 49, 20, 18, 73, 99, 15, 17, 17, 18, 16, 7, 18, 16, 2], [67, 79, 59, 91, 52, 55, 82, 72, 15, 13, 13, 14, 12, 9, 15, 13, 5], [72, 68, 94, 78, 99, 96, 88, 74, 15, 16, 16, 14, 17, 5, 13, 16, 8], [59, 76, 96, 70, 96, 93, 90, 89, 15, 18, 18, 17, 17, 3, 14, 16, 4], [72, 76, 89, 82, 94, 86, 85, 76, 15, 13, 12, 9, 16, 7, 16, 17, 12], [25, 70, 45, 76, 88, 80, 85, 82, 90, 17, 16, 17, 16, 5, 13, 14, 3], [94, 84, 64, 95, 97, 88, 92, 83, 15, 16, 17, 16, 18, 5, 15, 17, 4], [86, 80, 66, 88, 83, 82, 85, 76, 15, 12, 12, 13, 15, 7, 19, 15, 5], [79, 83, 65, 99, 58, 54, 91, 84, 15, 15, 15, 15, 16, 8, 15, 16, 4], [79, 91, 88, 87, 72, 70, 93, 96, 15, 17, 19, 15, 18, 8, 17, 19, 5], [87, 97, 83, 81, 68, 72, 87, 98, 15, 17, 18, 17, 19, 6, 17, 16, 3], [84, 86, 66, 82, 58, 55, 81, 82, 15, 14, 14, 13, 15, 8, 15, 15, 7], [74, 87, 72, 85, 66, 65, 84, 85, 15, 15, 16, 15, 15, 8, 14, 16, 5], [65, 77, 89, 75, 82, 83, 81, 76, 15, 11, 12, 10, 15, 9, 14, 15, 8], [65, 86, 94, 77, 97, 91, 92, 90, 15, 18, 18, 16, 18, 4, 17, 17, 5], [60, 78, 86, 91, 61, 65, 89, 86, 15, 16, 17, 16, 15, 7, 15, 16, 4], [25, 72, 45, 80, 75, 75, 84, 85, 85, 16, 17, 17, 16, 7, 14, 15, 3], [81, 68, 43, 79, 55, 48, 77, 54, 15, 10, 5, 5, 13, 9, 13, 16, 15], [68, 68, 48, 76, 57, 53, 73, 58, 15, 10, 8, 10, 12, 9, 13, 12, 9], [59, 83, 65, 65, 42, 40, 76, 91, 15, 17, 18, 18, 14, 8, 15, 17, 2], [67, 76, 70, 71, 62, 59, 80, 65, 15, 12, 10, 4, 14, 8, 12, 17, 15], [55, 75, 64, 63, 39, 38, 78, 82, 15, 17, 19, 18, 13, 8, 12, 15, 2], [54, 61, 65, 68, 55, 50, 73, 58, 15, 12, 10, 7, 11, 9, 11, 12, 12], [48, 64, 58, 66, 43, 44, 68, 62, 15, 12, 12, 13, 11, 9, 12, 12, 5], [40, 54, 70, 59, 68, 65, 68, 57, 15, 11, 9, 7, 11, 9, 10, 11, 13], [53, 62, 76, 81, 80, 75, 94, 70, 15, 16, 18, 16, 14, 7, 14, 16, 5], [30, 49, 51, 54, 42, 43, 60, 40, 15, 8, 13, 7, 6, 10, 8, 10, 3], [20, 69, 35, 42, 35, 40, 62, 80, 57, 13, 17, 9, 8, 9, 12, 14, 2], [64, 72, 55, 73, 45, 45, 75, 68, 15, 13, 13, 10, 12, 8, 12, 13, 8], [78, 75, 52, 75, 49, 46, 79, 70, 15, 13, 13, 12, 14, 8, 14, 15, 5], [68, 78, 54, 76, 47, 47, 78, 77, 15, 16, 16, 16, 13, 8, 14, 14, 3], [43, 59, 46, 45, 40, 42, 56, 48, 15, 8, 10, 13, 8, 10, 9, 10, 3], [87, 95, 82, 90, 73, 74, 99, 96, 15, 19, 20, 19, 18, 5, 20, 19, 2], [67, 88, 80, 73, 69, 68, 87, 92, 15, 18, 19, 19, 16, 7, 17, 16, 2], [54, 70, 75, 83, 56, 57, 85, 73, 15, 14, 15, 14, 13, 8, 15, 14, 5], [48, 66, 74, 48, 84, 78, 62, 61, 15, 11, 12, 14, 11, 11, 11, 12, 4], [54, 78, 84, 58, 76, 82, 75, 86, 15, 16, 17, 17, 15, 10, 14, 14, 3], [53, 70, 77, 65, 88, 86, 76, 74, 15, 15, 15, 15, 14, 8, 13, 14, 4], [25, 75, 45, 67, 78, 79, 84, 85, 86, 16, 17, 17, 16, 8, 15, 15, 3], [87, 78, 63, 90, 98, 87, 92, 78, 15, 15, 17, 15, 16, 6, 14, 17, 5], [94, 88, 72, 88, 60, 60, 99, 85, 15, 18, 20, 19, 18, 5, 18, 19, 2], [89, 90, 82, 92, 94, 83, 95, 94, 15, 18, 19, 18, 18, 5, 18, 19, 4], [65, 91, 59, 57, 20, 20, 84, 94, 15, 12, 15, 7, 13, 7, 17, 20, 14], [73, 72, 58, 65, 87, 98, 76, 70, 15, 12, 12, 12, 13, 8, 12, 13, 5], [58, 76, 52, 58, 46, 45, 53, 72, 15, 12, 6, 8, 10, 9, 10, 10, 6], [35, 74, 80, 20, 43, 38, 80, 88, 15, 17, 16, 19, 14, 7, 12, 12, 2], [22, 25, 35, 38, 82, 43, 49, 15, 15, 4, 2, 12, 5, 8, 5, 4, 4], [43, 72, 83, 60, 72, 71, 74, 77, 15, 14, 16, 8, 10, 9, 12, 13, 4], [58, 95, 89, 76, 60, 58, 93, 98, 15, 19, 19, 17, 16, 4, 18, 16, 3], [30, 76, 52, 88, 60, 68, 91, 81, 93, 13, 12, 10, 17, 4, 17, 15, 12], [78, 73, 42, 72, 52, 48, 72, 61, 15, 10, 7, 6, 13, 9, 15, 19, 13], [84, 74, 55, 87, 78, 76, 85, 75, 15, 15, 15, 12, 15, 8, 13, 16, 7], [65, 79, 58, 75, 50, 52, 78, 82, 15, 16, 16, 17, 14, 8, 14, 14, 3], [68, 96, 77, 58, 38, 35, 83, 98, 15, 19, 20, 19, 15, 8, 16, 18, 2], [58, 66, 69, 72, 65, 60, 78, 57, 15, 11, 10, 5, 12, 8, 11, 13, 14], [65, 74, 60, 77, 55, 53, 79, 70, 15, 13, 12, 11, 13, 8, 14, 14, 8], [48, 63, 76, 69, 83, 75, 78, 62, 15, 12, 10, 6, 12, 8, 12, 13, 13], [50, 39, 84, 62, 99, 90, 85, 20, 15, 8, 8, 13, 11, 6, 7, 8, 5], [61, 76, 89, 74, 94, 88, 97, 83, 15, 18, 20, 17, 16, 6, 15, 16, 5], [45, 65, 66, 63, 49, 46, 68, 60, 15, 11, 12, 9, 9, 10, 11, 11, 5], [15, 32, 25, 35, 25, 28, 48, 44, 40, 8, 12, 7, 6, 12, 8, 10, 2], [83, 85, 68, 86, 53, 50, 87, 86, 15, 16, 17, 18, 16, 8, 16, 16, 2], [88, 85, 50, 85, 55, 52, 78, 68, 15, 10, 10, 10, 15, 9, 16, 17, 7], [85, 88, 63, 90, 65, 66, 87, 86, 15, 16, 16, 17, 16, 7, 19, 16, 3], [72, 94, 86, 77, 87, 79, 97, 98, 15, 20, 19, 19, 16, 3, 17, 15, 2], [77, 98, 76, 62, 19, 20, 82, 99, 15, 19, 19, 17, 17, 8, 18, 19, 2], [61, 79, 59, 65, 48, 45, 73, 70, 15, 10, 12, 13, 10, 9, 15, 12, 4], [52, 66, 67, 76, 56, 54, 74, 55, 15, 10, 10, 10, 12, 9, 12, 14, 6], [61, 69, 91, 78, 98, 94, 87, 73, 15, 14, 13, 8, 15, 6, 12, 15, 11], [60, 73, 94, 60, 99, 99, 88, 83, 15, 16, 16, 15, 16, 5, 12, 14, 4], [51, 80, 87, 84, 55, 54, 85, 88, 15, 17, 16, 18, 15, 7, 16, 14, 3], [35, 49, 38, 42, 83, 69, 44, 40, 78, 8, 5, 14, 9, 11, 8, 8, 3], [96, 90, 75, 95, 78, 73, 95, 98, 15, 20, 20, 20, 20, 5, 19, 19, 2], [83, 88, 65, 84, 54, 50, 91, 88, 15, 17, 19, 17, 16, 8, 16, 18, 3], [89, 98, 75, 80, 47, 45, 94, 98, 15, 19, 19, 19, 17, 7, 20, 19, 2], [70, 72, 52, 78, 55, 50, 80, 62, 15, 10, 13, 6, 11, 9, 12, 18, 7], [80, 98, 92, 78, 65, 66, 94, 99, 15, 20, 20, 20, 19, 6, 19, 18, 2], [68, 92, 77, 65, 40, 40, 83, 94, 15, 17, 19, 9, 12, 8, 15, 18, 2], [52, 78, 75, 76, 52, 51, 80, 80, 15, 16, 16, 17, 13, 8, 14, 14, 3], [62, 69, 85, 72, 93, 87, 87, 76, 15, 14, 14, 9, 15, 7, 13, 15, 11], [70, 89, 87, 65, 57, 60, 78, 78, 15, 9, 11, 9, 13, 9, 17, 19, 8], [59, 83, 84, 83, 60, 58, 84, 88, 15, 17, 17, 18, 15, 8, 16, 16, 3], [25, 76, 50, 70, 94, 86, 96, 85, 91, 19, 19, 18, 17, 3, 15, 15, 2], [72, 70, 48, 81, 39, 39, 60, 57, 15, 8, 6, 8, 12, 10, 13, 12, 9], [96, 90, 68, 86, 90, 89, 94, 91, 15, 18, 19, 20, 20, 5, 17, 17, 2], [92, 86, 69, 94, 83, 78, 93, 92, 15, 18, 18, 18, 19, 4, 17, 17, 5], [76, 85, 68, 82, 66, 64, 80, 75, 15, 12, 13, 10, 13, 9, 14, 15, 5], [78, 94, 76, 82, 65, 63, 89, 94, 15, 18, 18, 17, 16, 6, 17, 16, 3], [65, 88, 73, 72, 45, 45, 86, 92, 15, 18, 19, 18, 15, 8, 16, 17, 2], [55, 80, 76, 79, 55, 55, 83, 81, 15, 16, 16, 17, 14, 8, 15, 15, 3], [62, 86, 97, 78, 97, 94, 96, 97, 15, 20, 20, 19, 19, 4, 18, 18, 3], [65, 72, 88, 76, 94, 88, 85, 70, 15, 13, 12, 8, 15, 7, 13, 15, 11], [54, 79, 82, 88, 52, 55, 87, 84, 15, 16, 16, 17, 15, 6, 16, 14, 3], [25, 85, 48, 78, 72, 76, 89, 94, 92, 18, 18, 19, 18, 5, 17, 16, 2], [92, 91, 67, 94, 76, 73, 89, 88, 15, 15, 15, 14, 18, 5, 18, 17, 5], [95, 86, 74, 92, 84, 79, 96, 89, 15, 17, 19, 16, 19, 7, 18, 19, 4], [92, 80, 62, 87, 86, 78, 87, 76, 15, 13, 14, 8, 17, 6, 15, 17, 10], [77, 86, 67, 76, 60, 60, 80, 62, 15, 8, 9, 8, 12, 7, 15, 14, 7], [91, 96, 85, 90, 95, 92, 92, 92, 15, 16, 14, 18, 19, 5, 20, 16, 3], [61, 86, 68, 65, 35, 35, 92, 90, 15, 18, 18, 19, 14, 4, 16, 14, 2], [63, 85, 84, 94, 68, 72, 91, 86, 15, 17, 17, 17, 16, 6, 17, 15, 3], [65, 80, 94, 75, 98, 94, 90, 91, 15, 18, 19, 18, 19, 7, 15, 17, 4], [78, 86, 97, 80, 97, 94, 94, 96, 15, 18, 12, 6, 20, 3, 17, 20, 19], [64, 86, 90, 90, 72, 71, 91, 93, 15, 18, 18, 19, 17, 6, 17, 16, 3], [30, 82, 47, 85, 65, 65, 85, 75, 89, 9, 6, 7, 14, 5, 19, 14, 12]]
PROFILE_KEYS="finish passing defend pace strength aerial stamina decision keeping consistency professionalism temperament important_matches injury_proneness adaptability ambition dirtiness".split()
PROFILES=dict(zip(TRAITS, [dict(zip(PROFILE_KEYS,row)) for row in PROFILE_ROWS]))
BENCHES = {
'Omnitrix':'Wildmutt:CB:84,Buzzshock:CM:78,Blitzwolfer:RW:82,Ghostfreak:AM:87,Ripjaws:ST:80,Wildvine:LB:82,Ditto:GK:70',
'Titans':'Wonder Girl:CB:88,Jericho:CM:79,Mas y Menos:RM:82,Argent:LB:80,Red Star:ST:86,Hot Spot:AM:82,Herald:GK:76',
'Horrid Henry':'Weepy William:GK:52,Spotless Sam:CB:65,Goody Goody Gordon:CM:68,Stuck-up Steve:ST:73,Tidy Ted:RB:62,Lazy Linda:LM:60,Greedy Graham:CB:64',
'Peppa Pig':'Mr Bull:CB:83,Dr Hamster:GK:80,Mr Potato:AM:77,Freddy Fox:ST:73,Candy Cat:LM:69,George:CM:48,Mr Dinosaur:CB:12',
'Bikini Bottom':'Mermaid Man:CB:80,Barnacle Boy:RB:78,Man Ray:ST:85,Dirty Bubble:GK:82,Patchy:CM:70,King Neptune:AM:89,Old Man Jenkins:LM:60',
'Cul-de-sac':'Jonny:CM:72,Plank:GK:45,Victor:CB:76,Wilfred:LB:60,Gertrude:RM:60,Nana:AM:65,Jib:ST:55',
'Elmore':'Rob:AM:88,Larry:GK:87,Banana Joe:LW:67,Principal Brown:CB:64,Miss Simian:CM:78,Rocky:RB:72,Sussie:ST:39',
'Danville':'Jeremy:ST:80,Ginger:LM:72,Major Monogram:GK:80,Carl:CM:78,Monty:CB:77,Irving:AM:72,Coltrane:RB:75',
'The Park':'Anti-Pops:ST:94,Guardians of Eternal Youth:GK:92,Thomas:CB:86,Party Horse:RW:77,CJ:CM:76,The Hammer:CB:75,Muscle Dad:LB:73',
'Land of Ooo':'Prismo:AM:92,Death:CB:91,Peppermint Butler:GK:85,Susan Strong:CB:83,Lemongrab:CM:59,LSP:LW:48,Tree Trunks:ST:42'}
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
            q['composure']=round((q['decision']+5*q['temperament'])/2); q['delivery']=round(.65*q['passing']+.35*q['decision']); q['penalty']=round(.65*q['finish']+.35*q['composure'])
            s['players'][k]=q
    return s

def new():
    teams={}; players={}
    for t,raw in ROSTERS.items():
        teams[t]=[]
        for n,pos,o in [x.split(':') for x in raw.split(',')]:
            key=t+'/'+n; o=int(o); tr=TRAITS[key].split(); att=pos in ('ST','LW','RW','AM'); de=pos in ('CB','LB','RB','DM'); mid=pos in ('CM','AM','DM','LM','RM');
            p=dict(name=n,pos=pos,ovr=o,traits=tr,finish=clamp(o+(4 if att else -24),15,99),passing=clamp(o+(3 if mid else -7)+('vision' in tr)*3,15,99),defend=clamp(o+(5 if de else -23)+('blocker' in tr)*3,15,99),pace=clamp(o-5+('rapid' in tr)*6-('slow' in tr)*10,15,99),strength=clamp(o-8+('physical' in tr)*5,15,99),aerial=clamp(o-10+('aerial' in tr)*6,15,99),stamina=clamp(o-5+('tireless' in tr)*5-('lazy' in tr)*5,20,99),decision=clamp(o+('vision' in tr)*3-('distracted' in tr)*6,10,99),keeping=o if pos=='GK' else 15,fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
            p.update(PROFILES[key]); p["composure"]=round((p["decision"]+5*p["temperament"])/2); p["delivery"]=round(.65*p["passing"]+.35*p["decision"]); p["penalty"]=round(.65*p["finish"]+.35*p["composure"]); players[key]=p; teams[t].append(key)
    s=dict(day=1,teams=teams,players=players,history=[],seed=20261219)
    for h,a,g1,g2 in FIRST:
        s['history'].append(dict(day=1,home=h,away=a,score=[len(g1),len(g2)],goals=[dict(team=t,player=n) for t,gs in [(h,g1),(a,g2)] for n in gs]))
        for t,gs in [(h,g1),(a,g2)]:
            for k in teams[t]: players[k]['apps']+=1; players[k]['goals']+=gs.count(players[k]['name'])
    players['Horrid Henry/Margaret']['ban']=1; players['Land of Ooo/Lich']['yellows']=1; players['Danville/Doofenshmirtz']['yellows']=1
    return add_benches(s)

def match_rating(st,pos,gf,ga):
    defense=pos in ('CB','LB','RB'); midfield=pos in ('CM','DM','AM','LM','RM')
    minutes=st['minutes']/90
    passing=(st['passes_completed']-.82*st['passes'])*(.055 if midfield else .035)
    defending=(.055*st['interceptions']+.12*st['tackles']+.09*st['aerials'])* (1.35 if defense else .8 if midfield else .5)
    defending-=.06*(st['tackle_attempts']-st['tackles']+st['aerial_attempts']-st['aerials'])
    creation=.11*st['key_passes']+.09*st['dribbles_completed']-.05*(st['dribbles']-st['dribbles_completed'])
    shooting=.78*st['goals']+.55*st['assists']+.035*st['on_target']-.22*max(0,st['big_chances_missed']-st['penalties_missed'])-.65*st['penalties_missed']
    keeping=(.10*st['saves']+.65*(st['xg_faced']-st['goals_conceded'])) if pos=='GK' else 0
    clean=(.35 if ga==0 and st['minutes']>=60 else -.10*ga*minutes) if defense or pos=='GK' else 0
    discipline=.22*st['yellow']+1.25*st['red']+.55*st['penalties_conceded']
    raw=6.17+passing+defending+creation+shooting+keeping+clean-discipline+.12*((gf>ga)-(gf<ga))*minutes-.35*st['errors_to_shot']-.50*st['errors_to_goal']
    return clamp(raw if raw<=8 else 8+3.5*(1-math.exp(-(raw-8)/3.5)),3,10)

# Tactical intelligence, judgement, adaptability, risk appetite, decisiveness.
MANAGERS=dict(zip(ROSTERS,[(18,18,18,13,16),(17,16,17,15,16),(13,13,12,10,13),(18,18,17,10,17),(15,14,14,12,14),(16,16,14,12,15),(19,18,18,14,18),(17,16,16,12,15),(16,16,15,11,15),(19,18,19,14,17)]))

# Formation rows run from defence to attack; each role occupies one slot.
FORMATIONS={
 '4-3-3':'LB CB CB RB/CM AM CM/LW ST RW',
 '4-2-3-1':'LB CB CB RB/DM DM/LW AM RW/ST',
 '4-4-2':'LB CB CB RB/LM CM CM RM/ST ST',
 '4-4-2 Diamond':'LB CB CB RB/DM/CM CM/AM/ST ST',
 '4-1-4-1':'LB CB CB RB/DM/LM CM CM RM/ST',
 '4-5-1':'LB CB CB RB/LM CM CM CM RM/ST',
 '4-2-4':'LB CB CB RB/CM CM/LW ST ST RW',
 '4-3-2-1':'LB CB CB RB/CM DM CM/AM AM/ST',
 '4-2-2-2':'LB CB CB RB/DM DM/AM AM/ST ST',
 '3-4-3':'CB CB CB/LM CM CM RM/LW ST RW',
 '3-5-2':'CB CB CB/LM CM AM CM RM/ST ST',
 '3-4-1-2':'CB CB CB/LM CM CM RM/AM/ST ST',
 '3-4-2-1':'CB CB CB/LM CM CM RM/AM AM/ST',
 '3-6-1':'CB CB CB/LM DM DM RM/AM AM/ST',
 '5-3-2':'LB CB CB CB RB/CM DM CM/ST ST',
 '5-4-1':'LB CB CB CB RB/LM CM CM RM/ST',
 '5-2-3':'LB CB CB CB RB/CM CM/LW ST RW'}
START_SHAPES=dict(zip(ROSTERS,['3-4-1-2','3-5-2','4-5-1','4-3-3','4-3-3','4-4-2','4-3-3','4-2-3-1','4-3-3','4-3-3']))
def familiarity(a,b):
    if a==b: return 1.
    if any(a in g and b in g for g in [('CB','LB','RB'),('CM','DM','AM'),('LW','LM','LB'),('RW','RM','RB'),('ST','LW','RW','AM')]): return .85
    return .55

def player_fit(q,role):
    if q['pos']==role: return 1.
    if 'GK' in (q['pos'],role): return 0.
    base=familiarity(q['pos'],role)
    return min(.98,base+.10*(q['adaptability']-10)/10+.20*(1-math.exp(-q.get('role_minutes',{}).get(role,0)/900)))

def formation_slots(name):
    rows=FORMATIONS[name].split('/'); slots=[]
    for i,row in enumerate(rows):
        roles=row.split(); depth=.25+.63*i/max(1,len(rows)-1)
        for j,role in enumerate(roles):
            x=0 if len(roles)==1 else (2*j/(len(roles)-1)-1)*.75
            if role in ('LB','LM','LW'): x=-.75
            if role in ('RB','RM','RW'): x=.75
            slots.append((role,x,depth))
    return slots

def diagnose(own,opponent,minute,margin,turnovers=()):
    """Recent shot evidence; opponent lanes are mirrored into our coordinates."""
    own=[(z,q) for m,z,q in own if minute-20<=m<minute]
    opponent=[(-z,q) for m,z,q in opponent if minute-20<=m<minute]
    if abs(margin)>=3: return None,0
    conceded=sum(q for z,q in opponent); created=sum(q for z,q in own)
    for zone in (-1,1):
        chances=[q for z,q in opponent if z==zone]
        if len(chances)>=3 and sum(chances)>=.40 and sum(chances)>=.55*conceded:
            return 'exposed_zone',zone
    central=[q for z,q in opponent if z==0]
    if len(central)>=3 and sum(central)>=.40 and conceded>created+.30:
        return 'central_control',0
    losses=Counter(z for m,z in turnovers if minute-20<=m<minute)
    if losses[0]>=5 and losses[0]>=.6*sum(losses.values()): return "central_control",0
    if margin<0 and minute>=61 and len(own)<=2 and created<.25:
        return 'limited_attack',0
    return None,0

ENABLE_INSTRUCTIONS=True

def protect_result(minute,margin,quality_gap,rank_gap,points_gap,day):
    if minute<65 or margin<0: return 0
    urgency=((minute-64)/26)**1.5
    # Early tables are noisy; later standings carry more weight.
    confidence=min(1,day/9)
    underdog=clamp(.55*quality_gap/15+confidence*(.30*rank_gap/9+.15*points_gap/12),-1,1)
    value=(.85+.35*underdog if margin==1 else .28 if margin==2 else .06 if margin>2 else max(0,underdog)*.95)
    return urgency*value

def match(s,h,a,r):
    add_benches(s); P=s['players']; detail=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:detail")
    
    shot_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:shots")
    shot_events=[]; pass_events=[]; dribble_events=[]; movement_events=[]; tackle_events=[]; defensive_events=[]; defense_rng=random.Random(r.getstate()[1][1])
    duel_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:duels")
    aerial_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:aerial")
    aerial_events=[]; goal_kick_team=None; next_restart=None; restart_events=[]; restart_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:restarts"); kickoff_team=restart_rng.randrange(2)
    def award(kind,team,reason):
        nonlocal next_restart
        if next_restart is None: next_restart=(kind,team,reason)
    ball=[52.5,34.0]; ball_events=[]
    def locate(team,depth,wide):
        ball[:]=[105*depth if team==0 else 105*(1-depth),34*(1+wide if team==0 else 1-wide)]
    def ball_path(team, dx, dy, reason):
        # Coordinates are relative to the last touching team's attacking direction.
        # Resolve the first boundary crossed, including diagonal deflections.
        start=ball.copy()
        sign=1 if team==0 else -1
        x=start[0]/105 if team==0 else 1-start[0]/105
        y=sign*(start[1]-34)/34
        edges=[]
        if dx>0: edges.append(((1-x)/dx,'far'))
        elif dx<0: edges.append((-x/dx,'near'))
        if dy>0: edges.append(((1-y)/dy,'side'))
        elif dy<0: edges.append(((-1-y)/dy,'side'))
        hits=[(t,edge) for t,edge in edges if 0<=t<=1]
        fraction,edge=min(hits) if hits else (1,None)
        sign=1 if team==0 else -1
        ball[:]=[clamp(start[0]+sign*105*dx*fraction,0,105),clamp(start[1]+sign*34*dy*fraction,0,68)]
        ball_events.append(dict(minute=minute,reason=reason,start=start,end=ball.copy(),last_touch=sides[team],boundary=edge))
        if edge is None: return False
        kind='throw_in' if edge=='side' else 'goal_kick' if edge=='far' else 'corner'
        award(kind,1-team,reason)
        return True
    def inaccurate_path(team,depth,wide,reason,skill,pressure,spread):
        sign=1 if team==0 else -1
        dx=105*depth-(ball[0] if team==0 else 105-ball[0])
        dy=34*wide-sign*(ball[1]-34)
        distance=math.hypot(dx,dy)
        error=spread*(1.5-skill/100)*(1+.35*clamp(pressure,0,1))
        angle=math.atan2(dy,dx)+clamp(restart_rng.gauss(0,error),-1.2,1.2)
        length=max(.5,distance*(1+clamp(restart_rng.gauss(0,error),-.65,.85)))
        return ball_path(team,length*math.cos(angle)/105,length*math.sin(angle)/34,reason)
    def deflect_path(team,reason,incoming,force,angle,skill,proximity=1):
        # Equivalent travel distances, not measured velocities. Combine incoming and contact vectors.
        contact=angle+restart_rng.uniform(-math.pi,math.pi)*(1-.45*skill/100)
        retained=incoming*restart_rng.uniform(.15,.85)*(.6+.4*proximity)
        impulse=force*restart_rng.uniform(.15,1.25)
        return ball_path(team,(retained*math.cos(angle)+impulse*math.cos(contact))/105,(retained*math.sin(angle)+impulse*math.sin(contact))/34,reason)
    def tackle_path(team,kind,defender,attacker,contested=False):
        force={'sliding':24,'recovery':18,'standing':8,'poke':10,'shoulder':9,'block':14}[kind]
        return deflect_path(team,'tackle deflection',3+eff(attacker,'pace')/10,force*(.5+eff(defender,'strength')/100)*(1.4 if contested else 1),math.pi,eff(defender,'defend'))
    def aerial_skill(k):
        return .65*eff(k,'aerial')+.20*eff(k,'strength')+.15*eff(k,'decision')
    def aerial_duel(x,y,context,chance):
        if contest_foul(x,y,'aerial',.06): return None,None
        winner=x if aerial_rng.random()<chance else y
        loser=y if winner==x else x
        stats[x]['aerial_attempts']+=1; stats[y]['aerial_attempts']+=1
        stats[winner]['aerials']+=1
        event=dict(minute=minute,winner=winner,loser=loser,context=context)
        aerial_events.append(event)
        return winner,event
    def challenge_foul(marker,victim,kind,i,j,base=.26):
        booked=bool(stats[marker]['yellow']); aggression=has(marker,'aggressive')
        risk=base*(1+.20*aggression+.14*(press[j]-.5))*((.25+.4*(20-p(marker)['professionalism'])/20) if booked else 1)
        if kind in ('aerial','second-ball','holding','push','tactical trip','obstruction','attacking holding') and in_box(j): risk*=.1
        if discipline_rng.random()>=risk: return False
        q=p(marker); st=stats[marker]
        st['fouls']+=1; stats[victim]['fouls_won']+=1
        if kind in ('standing','sliding','recovery','shoulder','poke','block'): ground_duel(marker,victim,kind,'foul')
        contact_x=ball[0] if i==0 else 105-ball[0]
        contact_y=ball[1]
        distance=math.hypot(105-contact_x,contact_y-34)
        restart='indirect_free_kick' if kind=='obstruction' else 'penalty' if contact_x>=88.5 and abs(contact_y-34)<=20.16 else 'direct_free_kick' if distance<=28 and abs(contact_y-34)<=15 and detail.random()<eff(victim,'decision')/100 else 'free_kick'
        severity=detail.random()+.025*aggression+.002*(q['dirtiness']-10)+.025*(1-eff(marker,'decision')/100)-(.10+.10*q['professionalism']/20)*booked
        straight=severity>1.022
        caution=kind in ('tactical trip','holding') and transition==i or severity>1-.21*referee or (st['fouls']>=3 and detail.random()<.12*referee*(.25 if booked else 1))
        incident=foul_type(marker,victim,severity,straight,caution) if kind in ('standing','sliding','recovery','shoulder','poke','block') else kind
        events.append([minute,'foul',sides[j],q['name'],incident,p(victim)['name']])
        st['foul_'+incident.replace(' ','_')]+=1
        stats[victim]['set_pieces_won']+=1
        coordinated['located_fouls']+=1
        award(restart,i,'physical foul')
        if straight: dismiss(marker,j,'serious foul play: '+incident,3)
        elif caution: caution_player(marker,j,incident)
        return True
    def contest_foul(x,y,kind,base):
        offender,victim,t=(y,x,j) if defense_rng.random()<.5 else (x,y,i)
        return challenge_foul(offender,victim,kind,1-t,t,base)
    def in_box(team):
        return (ball[0] if team==0 else 105-ball[0])<=16.5 and abs(ball[1]-34)<=20.16
    def tackle_type(k,attacker):
        if in_box(j) and duel_rng.random()<.65*eff(k,'decision')/100:
            return 'contain'
        return duel_rng.choices(['standing','sliding','recovery','shoulder','poke','block'],[35,8*(1+has(k,'aggressive'))*(.35 if in_box(j) else 1),8*eff(k,'pace')/100*(1+has(attacker,'rapid'))*(.35 if in_box(j) else 1),8*eff(k,'strength')/100*(1+has(k,'physical'))*(.5 if in_box(j) else 1),15*eff(k,'decision')/100,12*(1+has(k,'blocker'))])[0]
    def tackle_adjust(k,attacker,kind):
        attr={'standing':'decision','sliding':'defend','recovery':'pace','shoulder':'strength','poke':'decision','block':'strength'}[kind]
        return (eff(k,attr)-eff(k,'defend'))/350
    def ground_duel(k,attacker,kind,outcome):
        st=stats[k]; st['ground_duels']+=1; stats[attacker]['ground_duels']+=1
        if outcome in ('won','lost','missed','foul'): st['tackle_attempts']+=1
        if outcome in ('won','lost'): st['tackle_contacts']+=1
        if outcome=='won': st['tackles']+=1; st['ground_duels_won']+=1
        elif outcome=='lost': st['tackles_lost']+=1; stats[attacker]['ground_duels_won']+=1
        elif outcome in ('missed','foul'): st['missed_tackles']+=1; stats[attacker]['ground_duels_won']+=1
        elif outcome=='contained': st['containments']+=1; st['ground_duels_won']+=1
        else: stats[attacker]['ground_duels_won']+=1
        tackle_events.append(dict(minute=minute,defender=k,attacker=attacker,technique=kind,outcome=outcome))
    move_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:movement")
    pass_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:passes")
    def pass_type(k,receiver,final=False):
        x,y=lane(k),lane(receiver)
        distance,advance,_=pass_geometry(receiver)
        forward=advance/105
        awareness=eff(k,'decision')/100
        high=clamp((press[j]-.35)*2,0,1)
        crowded=mean([coverage(d,-y,False,j) for d in defenders])
        opposite=mean([coverage(d,-x,False,j) for d in defenders])
        space=clamp((opposite-crowded)*3,0,1)
        direct_option=1+awareness*(high+.6*(transition==i))
        return pass_rng.choices(['short','forward','backward','switch','through_ball','chipped','backheel','layoff','cutback'],[45 if distance<=25 else 0,25*direct_option if forward>.05 else 0,20 if forward<-.05 else 0,12*(1+awareness*(high+space)) if x*y==-1 or distance>25 and abs(forward)<=.05 else 0,(12 if final else 3)*(1+has(k,'vision'))*direct_option if forward>.1 else 0,5*direct_option if distance>25 and (high>.4 or forward>.15) else 0,.10*(1+has(k,'flair')) if abs(forward)<.25 and x*y!=-1 else 0,8 if forward<-.05 and role(k)=='ST' else 0,15*(1+awareness*crowded) if final and x and not y and forward<0 else 0])[0]
    def record_pass(k,receiver,kind,complete,stage):
        nonlocal holder
        if stage=='build_up' and active_restart and active_restart[0]=='throw_in' and chain==step==0:
            kind='throw_in'
        e=dict(minute=minute,team=sides[i],player=p(k)['name'],recipient=p(receiver)['name'] if receiver else None,technique=kind,completed=complete,stage=stage)
        e["start_xy"]=ball.copy()
        holder=receiver if complete else None
        if complete and receiver:
            locate(i,position(receiver,i,"attack")[2],attack_width(receiver,i))
            e["end_xy"]=ball.copy()
        e['player_id']=k
        pass_events.append(e); stats[k]['pass_'+kind]+=1
        if kind!='throw_in' and stage!='cross':
            stats[k]['passes']+=1
            if complete: stats[k]['passes_completed']+=1
        if complete: stats[k]['pass_'+kind+'_completed']+=1
        return e
    difficulty={'through_ball':-.12,'switch':-.07,'chipped':-.08,'backheel':-.12,'cutback':-.05,'backward':.04,'layoff':.02}

    discipline_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:discipline")
    sides=[h,a]; line=[]; benches=[]; used=[0,0]; windows=[set(),set()]; entered={}; reserve={}; stats={}; events=[]; score=[0,0]; xg=[0.,0.]; poss=[0,0]; goals=[]
    for t in sides:
        keys=[]
        bench=[t+'/'+entry.split(':')[0] for entry in BENCHES[t].split(',')]
        available=[]
        for key in bench:
            q=P[key]
            if not q['ban'] and not q['injury']: available.append(key)
            q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1); q['fitness']=min(100,q['fitness']+35)
        unavailable_reserves=set()
        for key,q in P.items():
            if key.startswith(t+'/') and '/reserve' in key:
                if q['ban'] or q['injury']: unavailable_reserves.add(key)
                q['ban']=max(0,q['ban']-1); q['injury']=max(0,q['injury']-1)
                q['fitness']=min(100,q['fitness']+35)
        for k in s['teams'][t]:
            p=P[k]; p['fitness']=min(100,p['fitness']+35)
            if p['ban'] or p['injury']:
                p['ban']=max(0,p['ban']-1); p['injury']=max(0,p['injury']-1)
                groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
                compatible=[b for b in available if P[b]['pos']==p['pos'] or any(p['pos'] in g and P[b]['pos'] in g for g in groups)]
                if compatible:
                    b=max(compatible,key=lambda b:(P[b]['pos']==p['pos'],P[b]['ovr']))
                    available.remove(b); keys.append(b); stats[b]=Counter(minutes=0); continue
                slot=k+'/reserve' 
                while slot in unavailable_reserves:
                    slot+='/cover'
                if slot not in P:
                    pos=p['pos']; rng=random.Random(slot)
                    q=dict(name=f"Academy {pos} ({p['name']})" + (f" #{slot.count('/cover')+1}" if slot.endswith('/cover') else ''),pos=pos,ovr=55,traits=[],fitness=100,form=0,ban=0,injury=0,yellows=0,goals=0,assists=0,apps=0,rating_sum=0,rated_apps=0)
                    q.update({attr:rng.randint(48,62) for attr in PROFILE_KEYS[:8]})
                    q['keeping']=55 if pos=='GK' else 15
                    q.update({attr:rng.randint(8,12) for attr in PROFILE_KEYS[9:]})
                    q['composure']=round((q['decision']+5*q['temperament'])/2)
                    q['delivery']=round(.65*q['passing']+.35*q['decision'])
                    q['penalty']=round(.65*q['finish']+.35*q['composure'])
                    P[slot]=q
                k=slot
            keys.append(k); stats[k]=Counter(minutes=0)
        line.append(keys); benches.append(available)
    shapes=[START_SHAPES[t] for t in sides]; assignments=[{},{}]; phase_assignments=[{},{}]; phase_shapes=[{},{}]; last_change=[0,0]; shape_keys=[None,None]; recent=[[],[]]; turnovers=[[],[]]; instructions=[None,None]; instruction_start=[0,0]; transition=None; coordinated=Counter()
    def assign(keys,name):
        remaining=[k for k in keys if P[k]['pos']!='GK']; result={}; slots=formation_slots(name)
        # Assign exact roles first, then best available compatible players.
        while remaining and slots:
            k,slot=max(((k,slot) for k in remaining for slot in slots),key=lambda pair:(player_fit(P[pair[0]],pair[1][0]),P[pair[0]]['ovr']))
            result[k]=slot; remaining.remove(k); slots.remove(slot)
        return result
    def refresh(t):
        base=shapes[t]
        phase_assignments[t]['base']=assignments[t]
        attack={'4-3-3':'3-4-3','4-2-3-1':'3-4-2-1','3-5-2':'3-4-1-2','5-3-2':'3-5-2','5-4-1':'3-4-2-1'}.get(base,base)
        defend={'4-3-3':'4-5-1','4-2-3-1':'4-4-2','3-5-2':'5-3-2','3-4-1-2':'5-3-2','3-4-3':'5-4-1'}.get(base,base)
        for phase,name in [('attack',attack),('defend',defend)]:
            a=assign(line[t],name)
            if mean([player_fit(P[k],v[0]) for k,v in a.items()] or [1])<.78: name=base; a=assign(line[t],base)
            phase_shapes[t][phase]=name; phase_assignments[t][phase]=a
    def role(k):
        return assignments[0].get(k,assignments[1].get(k,(P[k]['pos'],0,.1)))[0]
    def p(k): return reserve[k] if k in reserve else P[k]
    def eff(k,attr):
        q=p(k); tr=q['traits']; pressure=abs(score[0]-score[1])<=1
        modifier=variation[k]- (2 if k in entered and minute-entered[k]<3 and attr in ('decision','passing','defend') else 0)+(1 if pressure and 'composed' in tr else 0)-(2 if pressure and 'nervous' in tr else 0)
        if attr=='decision' and 'distracted' in tr: modifier-=1
        if attr in ('decision','passing','defend'): modifier-=8*(1-player_fit(q,role(k)))
        if attr=='keeping' and 'reflexes' in tr: modifier+=2
        return clamp(q[attr]*(.72+.28*q['fitness']/100)+q['form']+modifier+(.12*(q['important_matches']-10) if pressure else 0)+(.08*(q['adaptability']-10) if minute>60 else 0),5,100)
    def choose(keys,weights): return r.choices(keys,weights=[max(.01,w) for w in weights],k=1)[0]
    def has(k,t): return t in p(k)['traits']
    variation={k:r.gauss(0, 5.5-.15*p(k)["consistency"]) for keys in line for k in keys}
    referee=detail.uniform(.85,1.15)
    direct=[1-TACTICS[t][0] for t in sides]; press=[TACTICS[t][1] for t in sides]; aerial_losses=[0,0]
    def substitute(i,k,forced=False):
        if used[i]>=5 or (minute!=46 and minute not in windows[i] and len(windows[i])>=3): return False
        pos=p(k)['pos']; tactical,judgement,adaptability,risk,decisiveness=MANAGERS[sides[i]]
        groups=[('CB','LB','RB'),('CM','DM','AM'),('LW','RW','LM','RM','ST')]
        options=[b for b in benches[i] if p(b)['pos']==pos or any(pos in g and p(b)['pos'] in g for g in groups)]
        if not options: return False
        losing=score[i]<score[1-i]; winning=score[i]>score[1-i]
        def value(b):
            q=p(b); return q['ovr']*(.72+.28*q['fitness']/100)+q['form']+5*(q['pos']==pos)+(q['finish']-q['defend'])*.06*risk/10 if losing else q['ovr']*(.72+.28*q['fitness']/100)+q['form']+5*(q['pos']==pos)+(.06*q['defend'] if winning else 0)
        b=max(options,key=lambda b:value(b)+detail.uniform(-1,1)*(20-judgement)/2)
        fatigue=p(k)['fitness']; rating=match_rating(stats[k],pos,score[i],score[1-i]); booked=stats[k]['yellow']>0
        reasons={'fatigue':max(0,85-fatigue)*1.3, 'discipline':booked*(3+stats[k]['fouls']*1.5), 'performance':max(0,6.3-rating)*9, 'tactical':max(0,value(b)-value(k))*.65+3*losing}
        reason='injury' if forced else max(reasons,key=reasons.get)
        urgency=sum(reasons.values())
        threshold=(22 if minute==46 else max(6,22-(minute-46)*.38))-(decisiveness-10)*.25-(tactical-10)*.15-(adaptability-10)*.1*(losing or winning)
        if not forced and (urgency<threshold or value(b)<value(k)-12): return False
        if instructions[i] and instructions[i][0]==k:
            instructions[i]=None
        line[i][line[i].index(k)]=b; benches[i].remove(b); used[i]+=1
        if minute!=46: windows[i].add(minute)
        stats[b]=Counter(minutes=0); entered[b]=minute; variation[b]=r.gauss(0,5.5-.15*p(b)['consistency'])
        events.append([minute,'substitution',sides[i],p(k)['name'],p(b)['name'],reason]); return True
    zones=[Counter(),Counter()]
    def lane(k):
        pos=role(k)
        return -1 if pos in ('LW','LM','LB') else 1 if pos in ('RW','RM','RB') else 0
    def attack_width(k,team):
        pos,wide,depth=position(k,team,"attack")
        return wide if k in movement_positions[team] else math.copysign(.90,wide) if pos in ('LW','RW','LM','RM','LB','RB') and wide else wide
    tracking=set(); clearance_chance=None
    movement_positions=[{},{}]
    def position(k,team,phase):
        return movement_positions[team].get(k,phase_assignments[team][phase].get(k,(role(k),0,.5)))
    def defensive_width(k,team): return position(k,team,"defend")[1]
    def defensive_depth(k,team):
        return position(k,team,"defend")[2]
    def coverage(k,z,attacking,team):
        pos,base_x,depth=position(k,team,"attack" if attacking else "defend"); side=base_x/.75
        if not attacking: depth=defensive_depth(k,team)
        mobility=(eff(k,'pace')+eff(k,'stamina'))/200
        x=side*.75+clamp(z-side*.75,-1,1)*mobility*(.25 if attacking else .18+.22*press[team])
        y=clamp(depth+(.12 if attacking else -.12)*mobility,0,1)
        instruction=instructions[team]
        if instruction and instruction[0]==k:
            problem,zone=instruction[1:]
            if not attacking and problem!="limited_attack": x+=.20*(zone*.75-x); y+=.12*(.35-y)
            if attacking and problem=="limited_attack": y=min(1,y+.08)
        if not attacking:
            x*=.92; y+=.10*(.35-y)
            if transition==team: y+=.06*mobility
        elif transition==team:
            y=min(1,y+.08*mobility)
        target=.75 if attacking else .35
        return math.exp(-1.8*(x-z*.75)**2-2*(y-target)**2)
    def pressure_reach(k,team):
        x=ball[0]/105 if team==0 else 1-ball[0]/105
        y=(ball[1]-34)/34*(1 if team==0 else -1)
        wide=defensive_width(k,team)
        distance=math.hypot(105*(defensive_depth(k,team)-x),34*(wide-y))
        return math.exp(-distance/(12+eff(k,'pace')/5))
    def pass_geometry(receiver):
        x=ball[0] if i==0 else 105-ball[0]
        y=(ball[1]-34)*(1 if i==0 else -1)
        dx=105*position(receiver,i,'attack')[2]-x
        dy=34*attack_width(receiver,i)-y
        distance=math.hypot(dx,dy)
        obstruction=0
        for d in line[j]:
            if role(d)=='GK': continue
            px=105*(1-defensive_depth(d,j))-x; py=-34*defensive_width(d,j)-y
            t=(px*dx+py*dy)/(distance**2+1e-9)
            if 0<t<=1:
                obstruction=max(obstruction,math.exp(-math.hypot(px-t*dx,py-t*dy)/3)*eff(d,'defend')/100)
        return distance,dx,obstruction
    def pass_probability(k,receiver,kind='short',geometry=None):
        distance,forward,obstruction=geometry if geometry is not None else pass_geometry(receiver)
        pressure=max((pressure_reach(d,j) for d in line[j] if role(d)!='GK'),default=0)*press[j]
        return clamp(.96+(eff(k,'passing')-70)/350-.0018*distance-.07*pressure+.4*difficulty.get(kind,0),.35,.99)
    def select_receiver(k,options,progressive=False):
        weights=[]
        for receiver in options:
            geometry=pass_geometry(receiver)
            distance,forward,_=geometry
            safety=pass_probability(k,receiver,geometry=geometry)-.12*geometry[2]
            ambition=(.4+direct[i]+.35*progressive+.3*(transition==i))
            reward=clamp(forward/35,-1,1)*ambition
            weights.append(math.exp((2+8*eff(k,'decision')/100)*safety+reward)*(.7+.3*eff(receiver,'decision')/100))
        return choose(options,weights)
    def pressure_order(candidates,team):
        return sorted((k for k in candidates if k in line[team]),key=lambda k:pressure_reach(k,team)*(.5+eff(k,'decision')/200)*(.5+eff(k,'defend')/200),reverse=True)
    def intervention(k,kind,outcome):
        stats[k][kind]+=1
        defensive_events.append(dict(minute=minute,player=k,technique=kind,outcome=outcome))
    def recover_deflection():
        def reach(k,team):
            depth=position(k,team,"attack")[2] if team==i else defensive_depth(k,team)
            x=ball[0]/105 if team==0 else 1-ball[0]/105
            y=(ball[1]-34)/34*(1 if team==0 else -1)
            return math.exp(-12*(depth-x)**2-3*((attack_width(k,team) if team==i else defensive_width(k,team))-y)**2)*eff(k,'decision')
        coordinated['second_ball_contests']+=1
        return max((i,j),key=lambda team:max((reach(k,team) for k in line[team]),default=0)*defense_rng.uniform(.7,1.3))
    def read_pass(candidates,receiver,kind,passer):
        if kind=='chipped': return None
        active=[k for k in candidates if k in line[j] and role(k)!='GK']
        if not active: return None
        x=ball[0]/105 if i==0 else 1-ball[0]/105
        y=(ball[1]-34)/34*(1 if i==0 else -1)
        dx=position(receiver,i,"attack")[2]-x
        dy=attack_width(receiver,i)-y
        def reach(k):
            px=1-defensive_depth(k,j)-x; py=-defensive_width(k,j)-y
            t=clamp((px*dx+py*dy)/(dx*dx+dy*dy+1e-9),0,1)
            return math.exp(-18*(px-t*dx)**2-5*(py-t*dy)**2)
        k=max(active,key=lambda k:reach(k)*(eff(k,'decision')+eff(k,'defend')))
        chance=.035*reach(k)*(eff(k,'decision')+eff(k,'defend'))/150*(1+.35*(kind in ('forward','through_ball','cutback')))*(1.5-eff(passer,'passing')/150)
        if defense_rng.random()<chance:
            locate(j,defensive_depth(k,j),defensive_width(k,j))
            control=clamp((eff(k,'decision')+eff(k,'passing'))/200-.12*press[i]-.12*(kind in ('forward','through_ball','cutback')),.25,.95)
            if defense_rng.random()<control:
                intervention(k,'interceptions','possession won')
                return j
            intervention(k,'interceptions','deflected')
            if deflect_path(j,'interception deflection',math.hypot(105*dx,34*dy)*.8,12,math.atan2(-34*dy,-105*dx),eff(k,'defend'),reach(k)): return j
            return recover_deflection()
    def goal_line_deflection(marker):
        locate(j,.005,restart_rng.uniform(-.108,.108))
        if deflect_path(j,'goal line block',30,30,math.pi,eff(marker,'defend')): return j
        return recover_deflection()
    def intercept(candidates,z,receiver,kind):
        active=[k for k in candidates if k in line[j]]
        if not active: return j
        k=defense_rng.choices(active,[coverage(k,z,False,j)*(eff(k,'decision')+eff(k,'defend')) for k in active])[0]
        intervention(k,'blocked_passes' if defense_rng.random()<.10 else 'pass_errors_recovered','possession won')
        depth=position(receiver,i,"attack")[2]
        if depth>=.65 and clear_danger(k,z,press[i],depth): return clearance_recovery
        return j
    clearance_recovery=None
    def clear_danger(k,z,pressure,depth=.85):
        # Clear only when a defender reaches a dangerous ball and lacks a safe outlet.
        if k not in line[j]: return False
        # Reject clearances outside the defensive danger area.
        own_depth=ball[0]/105 if j==0 else 1-ball[0]/105
        if own_depth>.55: return False
        cover=[d for d in line[j] if d!=k and role(d)!='GK']
        outlets=sum(coverage(d,z,False,j) for d in cover if .30<defensive_depth(d,j)<=.55)
        urgency=clamp(.12+.48*depth+.32*pressure+.20*(1-eff(k,'decision')/100)-.055*outlets+.12*direct[j],.08,.95)
        if defense_rng.random()>=urgency: return False
        pressure=clamp(pressure,0,1)
        facing_goal=defense_rng.random()<clamp(.2+.4*pressure+.2*depth-.2*eff(k,'decision')/100,.1,.8)
        kind=defense_rng.choices(['short clearance','touchline clearance','long clearance'],[3+5*pressure,2+4*facing_goal,3+3*direct[j]+3*(not facing_goal)*(1-pressure)])[0]
        intervention(k,'clearances',kind)
        coordinated['clearance_'+kind.replace(' ','_')]+=1
        nonlocal clearance_recovery, clearance_chance
        clearance_recovery=None; clearance_chance=None
        if kind=='touchline clearance':
            # Under pressure a clearance aimed sideways can also travel behind goal.
            dx=defense_rng.uniform(-.35,.35) if facing_goal else defense_rng.uniform(0,.35)
            wide=(ball[1]-34)/34*(1 if j==0 else -1)
            ball_path(j,dx,1.1 if wide>=0 else -1.1,'emergency clearance'); return True
        a=[d for d in line[i] if role(d)!='GK']; b=[d for d in line[j] if role(d)!='GK']
        if not a or not b: return True
        # Travel to the landing area before resolving the second ball.
        distance=defense_rng.uniform(8,22) if kind=='short clearance' else defense_rng.uniform(30,60)
        dx=distance/105
        if facing_goal: dx*=defense_rng.uniform(-.35,1)
        if ball_path(j,dx,defense_rng.uniform(-distance*.65,distance*.65)/34,kind): return True
        landing=(ball[1]-34)/34*(1 if j==0 else -1)
        def weight(d,t): return coverage(d,landing if t==j else -landing,t==i,t)*(.5+eff(d,'decision')/100)
        x=defense_rng.choices(a,[weight(d,i) for d in a])[0]; y=defense_rng.choices(b,[weight(d,j) for d in b])[0]
        coordinated['second_ball_contests']+=1; coordinated['clearance_contests']+=1
        skill='aerial' if kind=='long clearance' else 'strength'
        chance=clamp(.5+(eff(x,skill)-eff(y,skill))/180+.12*(weight(x,i)-weight(y,j)),.15,.85)
        if kind=='long clearance' and aerial_rng.random()<.75:
            winner,event=aerial_duel(x,y,'long clearance',clamp(.5+(aerial_skill(x)-aerial_skill(y))/140,.12,.88))
            if winner is None: return True
            chance=clamp(chance+(.20 if winner==x else -.20),.10,.90)
            clearance_recovery=i if defense_rng.random()<chance else j
            event['possession']=sides[clearance_recovery]
        else:
            clearance_recovery=i if defense_rng.random()<chance else j
        if kind=='short clearance' and clearance_recovery==i and defense_rng.random()<.35*pressure:
            clearance_chance=(i,x,'poor clearance')
        elif kind=='long clearance' and clearance_recovery==j and defense_rng.random()<.22*eff(y,'pace')/100:
            clearance_chance=(j,y,'long clearance counter')
        if contest_foul(x,y,'second-ball',.09):
            clearance_chance=None
            clearance_recovery=None
            coordinated['clearance_fouls']+=1
        return True
    def caution_player(k,t,reason):
        st=stats[k]; q=p(k); st['yellow']+=1
        events.append([minute,'yellow',sides[t],q['name'],reason])
        if st['yellow']==2:
            st['second_yellow']+=1; st['red']+=1; q['ban']=max(q['ban'],1)
            q['yellows']=max(0,q['yellows']-1)
            events.append([minute,'red',sides[t],q['name'],'second yellow: '+reason]); line[t].remove(k)
            return True
        q['yellows']+=1
        return False
    def dismiss(k,t,reason,ban=3):
        stats[k]['straight_red']+=1; stats[k]['red']+=1; p(k)['ban']=max(p(k)['ban'],ban)
        events.append([minute,'red',sides[t],p(k)['name'],reason]); line[t].remove(k)
    def misconduct(k,t,reason):
        stats[k]['misconduct']+=1
        return caution_player(k,t,reason)
    def misconduct_risk(k):
        q=p(k)
        return (.5+q['dirtiness']/20)*(1.5-q['professionalism']/20)*(1.5-q['temperament']/20)*(.65 if stats[k]['yellow'] else 1)
    def foul_type(k,v,severity,straight,caution):
        physical=1+has(k,'physical'); aggressive=1+has(k,'aggressive')
        if straight:
            return discipline_rng.choices(['dangerous studs-up tackle','excessive-force scissor tackle','excessive-force late tackle'],[5,2*aggressive,4])[0]
        if caution and severity>.85:
            return discipline_rng.choices(['reckless late tackle','reckless sliding tackle','reckless trip'],[4,3*aggressive,3])[0]
        return discipline_rng.choices(['shirt pull','trip','push','holding','late tackle'],[2+max(0,eff(v,'pace')-eff(k,'pace'))/15,5,2*physical,2,4+(100-p(k)['fitness'])/20])[0]
    standings=table(s)
    ranks={row['club']:i for i,row in enumerate(standings)}
    points={row['club']:row['Pts'] for row in standings}
    strength=[mean([int(x.rsplit(':',1)[1]) for x in ROSTERS[t].split(',')]) for t in sides]
    waste_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:game_management")
    possession_team=kickoff_team; holder=None
    clock=0.0; timing_rng=random.Random(f"{s['seed']}:{s['day']}:{h}:{a}:timing"); sequence_lengths=[]
    for minute in range(1,91):
        for t in (0,1):
            desire=protect_result(minute,score[t]-score[1-t],strength[1-t]-strength[t],ranks[sides[t]]-ranks[sides[1-t]],points[sides[1-t]]-points[sides[t]],s['day'])
            if line[t] and waste_rng.random()<.14*desire:
                k=waste_rng.choices(line[t],weights=[(4 if p(k)['pos'] in ('GK','LB','RB') else 1)*misconduct_risk(k) for k in line[t]])[0]
                reason=waste_rng.choice(['delaying restart','kicking ball away','carrying ball away','delaying throw-in']+(['delaying goal kick']*3 if p(k)['pos']=='GK' else []))
                stats[k]['time_wasting_attempts']+=1
                if waste_rng.random()<.32*min(1,misconduct_risk(k)):
                    misconduct(k,t,reason)
                else:
                    events.append([minute,'time_wasting',sides[t],p(k)['name'],reason])
            if instructions[t] and (instructions[t][0] not in line[t]): instructions[t]=None
            if instructions[t] and minute-instruction_start[t]==15:
                _,problem,zone=instructions[t]; start=instruction_start[t]
                def evidence(lo,hi):
                    if problem=='limited_attack': return sum(q for m,z,q in recent[t] if lo<=m<hi)
                    if problem=='central_control': return -sum(z==0 for m,z in turnovers[t] if lo<=m<hi)
                    return -sum(q for m,z,q in recent[1-t] if lo<=m<hi and -z==zone)
                before=evidence(start-15,start); after=evidence(start,minute)
                events.append([minute,'instruction_review',sides[t],problem,round(before,3),round(after,3)])
                if after<before: instructions[t]=None
            if minute in (46,61,76) and minute-last_change[t]>=25 and len(line[t])==11:
                problem,zone=diagnose(recent[t],recent[1-t],minute,score[t]-score[1-t],turnovers[t])
                if problem and sum(e[1]=='formation' and e[2]==sides[t] for e in events)<2:
                    tactical,judgement,adaptability,risk,decisiveness=MANAGERS[sides[t]]
                    # Evaluate each candidate once, using the diagnosed area rather than the score alone.
                    def merit(name):
                        a=assign(line[t],name); fit=mean([player_fit(P[k],v[0]) for k,v in a.items()])
                        if problem=='exposed_zone':
                            support=sum(math.exp(-2*(v[1]-zone*.75)**2-5*(v[2]-.35)**2) for v in a.values())
                            return fit+.055*support
                        if problem=='central_control':
                            return fit+.045*sum(math.exp(-3*v[1]**2-8*(v[2]-.55)**2) for v in a.values())
                        return fit+.045*sum(v[2]>.7 for v in a.values())
                    merits={name:merit(name) for name in FORMATIONS}
                    candidate=max(merits,key=merits.get)
                    gain=merits[candidate]-merits[shapes[t]]
                    events.append([minute,'diagnosis',sides[t],problem,zone,round(gain,3)])
                    if instructions[t] is None and ENABLE_INSTRUCTIONS:
                        roles=('CM','DM','LM','RM','LB','RB') if problem!='limited_attack' else ('AM','CM','LW','RW')
                        options=[k for k in line[t] if role(k) in roles]
                        if options:
                            k=max(options,key=lambda k:(lane(k)==zone,eff(k,'decision')))
                            instructions[t]=(k,problem,zone); instruction_start[t]=minute; last_change[t]=minute
                            events.append([minute,'instruction',sides[t],P[k]['name'],problem,zone])
                            continue
                    if candidate!=shapes[t] and gain>.025+(20-tactical)*.002 and detail.random()<judgement/20:
                        events.append([minute,'formation',sides[t],shapes[t],candidate]); shapes[t]=candidate; last_change[t]=minute; shape_keys[t]=None
            if shape_keys[t]!=(tuple(line[t]),shapes[t]):
                assignments[t]=assign(line[t],shapes[t]); refresh(t); shape_keys[t]=(tuple(line[t]),shapes[t])
        if minute==46 or 50<=minute<=88:
            for i in (0,1):
                if used[i]>= (2 if minute<65 else 3 if minute<75 else 5): continue
                if minute!=46 and (windows[i] and minute-max(windows[i])<8 or detail.random()>.32): continue
                candidates=sorted((k for k in line[i] if p(k)['pos']!='GK' and stats[k]['minutes']>=15),key=lambda k:p(k)['fitness']+8*(match_rating(stats[k],p(k)['pos'],score[i],score[1-i])-6.5)-5*bool(stats[k]['yellow']))
                for k in candidates:
                    if substitute(i,k):
                        if minute<60 or used[i]>=5: break
                        # At most two planned changes per window.
                        if sum(e[0]==minute and e[1]=='substitution' and e[2]==sides[i] for e in events)>=2: break

        for t in (0,1):
            if shape_keys[t]!=(tuple(line[t]),shapes[t]):
                assignments[t]=assign(line[t],shapes[t]); refresh(t); shape_keys[t]=(tuple(line[t]),shapes[t])
        if minute in (30,60,75):
            for z in (0,1):
                if aerial_losses[z]>=3: direct[z]=max(.15,direct[z]-.15)
                press[z]=clamp(TACTICS[sides[z]][1]+(.12 if score[z]<score[1-z] else -.10 if score[z]>score[1-z] else 0),.15,.9)
        for i,keys in enumerate(line):
            for k in keys:
                stats[k]['minutes']+=1; q=p(k); q['fitness']=max(35,q['fitness']-(.20+.16*press[i])*(1.35-q['stamina']/150)*(.90 if has(k,'tireless') else 1.08 if has(k,'press') else 1))
        if not line[0] or not line[1]: break
        if minute in (1,46): clock=(minute-1)*60
        phase=0
        while clock<minute*60:
            phase+=1
            clock+=timing_rng.uniform(3,7)
            for t in (0,1): assignments[t]=assignments[t] if shape_keys[t] is None else phase_assignments[t]['base']
            previous_team=possession_team
            if transition is not None: possession_team=transition
            if possession_team!=previous_team: holder=None
            i=possession_team; j=1-i; poss[i]+=1
            if goal_kick_team is not None: award('goal_kick',goal_kick_team,'missed shot')
            goal_kick_team=None
            if phase==1 and minute in (1,46):
                next_restart=None
                award('kick_off',kickoff_team if minute==1 else 1-kickoff_team,'start of half')
            active_restart=next_restart; next_restart=None
            goal_kick=active_restart[1] if active_restart and active_restart[0]=='goal_kick' else None
            if active_restart:
                holder=None
                kind,team,reason=active_restart
                clock+=timing_rng.uniform(*{"throw_in":(8,20),"corner":(15,30),"goal_kick":(12,25),"kick_off":(8,18),"free_kick":(10,25),"indirect_free_kick":(10,25)}.get(kind,(10,25)))
                if kind=="kick_off": locate(team,.5,0)
                elif kind=="goal_kick": locate(team,.055,0)
                restart_events.append(dict(minute=minute,type=kind,team=sides[team],reason=reason)); coordinated[kind+'_restarts']+=1
                if goal_kick is None: poss[i]-=1; i=team; j=1-i; poss[i]+=1; transition=None
            if goal_kick is not None:
                poss[i]-=1; i=goal_kick; j=1-i; poss[i]+=1; transition=None
            pending=clearance_chance; clearance_chance=None
            if active_restart: pending=None
            if pending and pending[1] in line[pending[0]]:
                poss[i]-=1; i=pending[0]; j=1-i; poss[i]+=1; transition=i
            else: pending=None
            possession_team=i
            tracking.clear()
            for t in (i,j):
                phase_name='attack' if t==i else 'defend'
                for k in list(movement_positions[t]):
                    if k not in line[t]: del movement_positions[t][k]
                for k in line[t]:
                    pos,w,d=phase_assignments[t][phase_name].get(k,(p(k)['pos'],0,.055))
                    if phase_name=='attack' and pos in ('LW','RW','LM','RM','LB','RB') and w: w=math.copysign(.90,w)
                    if active_restart and active_restart[0]=='kick_off' or k not in movement_positions[t]:
                        movement_positions[t][k]=(pos,w,min(d,.49) if active_restart and active_restart[0]=='kick_off' else d)
                        continue
                    _,old_w,old_d=movement_positions[t][k]
                    distance=math.hypot(34*(w-old_w),105*(d-old_d))
                    fraction=min(1,(2+eff(k,'pace')/20)*(.5+eff(k,'stamina')/200)/max(distance,.01))
                    movement_positions[t][k]=(pos,old_w+(w-old_w)*fraction,old_d+(d-old_d)*fraction)
                    if distance>.01: coordinated['gradual_repositioning']+=1
            for k in line[j]:
                if p(k)['pos']!='GK' and defensive_depth(k,j)>.30 and defense_rng.random()<.045*(eff(k,'stamina')/75)*(p(k)['professionalism']/10)*(1+.6*(score[j]>score[i]))*clamp((defensive_depth(k,j)-.30)/.45,.1,1)*(4 if p(k)['pos'] in ('LW','RW') else 1):
                    tracking.add(k); pos,w,d=position(k,j,'defend'); movement_positions[j][k]=(pos,w,max(.30,d-(3+eff(k,'pace')/15)/105)); coordinated['recovery_runs']+=1; coordinated['recovery_runs_'+p(k)['pos']]+=1
            if transition==i and i!=previous_team: coordinated['counterattacks']+=1
            else: transition=None
            assignments[i]=phase_assignments[i]['attack']; assignments[j]=phase_assignments[j]['defend']
            for t in (i,j):
                for k in line[t]:
                    minutes=P[k].setdefault('role_minutes',{}); pos=role(k); minutes[pos]=minutes.get(pos,0)+(1 if phase==1 else 0)
            attackers=[k for k in line[i] if role(k)!='GK']; defenders=[k for k in line[j] if role(k)!='GK']; keepers=[k for k in line[j] if role(k)=='GK']
            if not attackers or not defenders: continue
            def offside(receiver,carrier,kind):
                if kind not in ('through_ball','chipped','forward') or role(receiver) not in ('ST','LW','RW','AM','LM','RM'): return False
                back=[d for d in defenders if defensive_depth(d,j)<=.40 and d in line[j]]
                if not back: return False
                depth=position(receiver,i,"attack")[2]
                if depth<.65: return False
                organisation=mean([eff(d,'decision') for d in back])/100
                height=clamp(.25+.55*press[j]-.15*(transition==i),.1,.9)
                timing=(eff(receiver,'decision')+eff(carrier,'decision'))/200
                risk=clamp((.035+.18*height)*organisation*(1.5-timing)*(1.4 if kind=='through_ball' else .55),.005,.25)
                if defense_rng.random()>=risk: return False
                stats[receiver]['offsides']+=1
                intervention(max(back,key=lambda d:eff(d,'decision')),'offsides_provoked','offside')
                return True
            # Each minute contains several short possession chains. A failed pass ends its chain.
            creator=None; restart=None; next_transition=None
            if active_restart and active_restart[0] in ('corner','penalty','direct_free_kick'):
                restart=active_restart[0]; creator=max(attackers,key=lambda k:p(k)['delivery'])
            for chain in range(0 if pending or restart else 1):
                if next_restart is not None: break
                if holder in line[i]:
                    carrier=holder; coordinated['retained_carrier_phases']+=1
                else:
                    bx=ball[0]/105 if i==0 else 1-ball[0]/105
                    by=(ball[1]-34)/34*(1 if i==0 else -1)
                    carrier=min(line[i],key=lambda k:math.hypot(105*(position(k,i,"attack")[2]-bx),34*(attack_width(k,i)-by))/(.5+eff(k,"decision")/100))
                holder=carrier
                kick=goal_kick==i and chain==0
                if kick:
                    carrier=next((k for k in line[i] if role(k)=='GK'),carrier)
                    holder=carrier
                    coordinated['goal_kicks']+=1
                step=-1
                while clock<minute*60:
                    step+=1
                    clock+=timing_rng.uniform(2,6)*(1.15-.3*press[j])
                    options=[k for k in attackers if k!=carrier]
                    receiver=select_receiver(carrier,options)
                    nearby=pressure_order(defenders,j)[:2]
                    pressure=press[j]*mean([eff(k,'stamina')/100 for k in nearby])
                    trigger=eff(carrier,'decision')<75 or step==0
                    if trigger and len(nearby)>=2: coordinated['press_triggers']+=1
                    # Take-ons during build-up replace a pass, rather than adding free progression.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and move_rng.random()<0.78*clamp(.048+.035*has(carrier,'dribbler')+.018*has(carrier,'flair')+.012*(role(carrier) in ('LW','RW','LM','RM')),.02,.15):
                        opponent=nearby[0]
                        pace=eff(carrier,'pace'); technique=(eff(carrier,'passing')+eff(carrier,'finish'))/2
                        move=move_rng.choices(['burst','knock_and_run','body_feint','stepover','nutmeg','roulette','drag_back','elastico','rainbow_flick'],[pace/4,pace/6,technique/4,technique/7*(1+has(carrier,'flair')),2,1,5,.5,.08])[0]
                        skill=pace if move in ('burst','knock_and_run') else technique
                        kind=tackle_type(opponent,carrier)
                        if kind=='contain':
                            ground_duel(opponent,carrier,kind,'contained'); continue
                        won=move_rng.random()<clamp(.53-tackle_adjust(opponent,carrier,kind)+(skill-eff(opponent,'defend'))/180-.05*pressure-{'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22}.get(move,0),.15,.85)
                        outcome='beaten defender' if won else move_rng.choices(['dispossessed','heavy touch','forced backwards'],[65,15,20])[0]
                        stats[carrier]['dribbles']+=1; stats[carrier]['dribble_'+move]+=1; stats[carrier]['dribbles_completed']+=int(won)
                        if outcome=='dispossessed' and duel_rng.random()<.16: outcome='loose ball retained'
                        if (outcome in ('dispossessed','loose ball retained') or not in_box(j) and outcome=='beaten defender') and challenge_foul(opponent,carrier,kind,i,j): break
                        out=outcome in ('dispossessed','loose ball retained') and tackle_path(j,kind,opponent,carrier,outcome=='loose ball retained')
                        if out: outcome='dispossessed'
                        ground_duel(opponent,carrier,kind,{'dispossessed':'won','loose ball retained':'lost','beaten defender':'missed','forced backwards':'contained','heavy touch':'miscontrol'}[outcome])
                        dribble_events.append(dict(minute=minute,player=carrier,defender=opponent,technique=move,completed=won,zone=lane(carrier),outcome=outcome))
                        if out: break
                        if outcome=='dispossessed' or outcome=='heavy touch' and move_rng.random()<.65:
                            turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                        continue
                    # Pressing challenges can interrupt a pass before it is attempted.
                    if not (kick and step==0) and role(carrier)!='GK' and nearby and duel_rng.random()<.0455*(.7+pressure):
                        opponent=nearby[0]
                        if transition==i and not in_box(j) and eff(carrier,'pace')>eff(opponent,'pace') and challenge_foul(opponent,carrier,'tactical trip',i,j,.12*misconduct_risk(opponent)): break
                        tackle=tackle_type(opponent,carrier)
                        if tackle=='contain':
                            ground_duel(opponent,carrier,tackle,'contained'); continue
                        contact=duel_rng.random()<clamp(.55+(eff(opponent,'defend')-eff(carrier,'decision'))/180+tackle_adjust(opponent,carrier,tackle),.25,.8)
                        if (contact or not in_box(j)) and challenge_foul(opponent,carrier,tackle,i,j): break
                        if contact:
                            recover=duel_rng.random()<clamp(.70+.12*(pressure-.5),.55,.85)
                            out=tackle_path(j,tackle,opponent,carrier,not recover)
                            ground_duel(opponent,carrier,tackle,'won' if recover or out else 'lost')
                            if out: break
                            coordinated['second_ball_contests']+=1
                            if recover:
                                turnovers[i].append((minute,lane(carrier))); next_transition=j; break
                            carrier=receiver; holder=carrier
                        else:
                            ground_duel(opponent,carrier,tackle,'missed')
                        continue
                    from_goal_kick=kick and step==0
                    launch=from_goal_kick and aerial_rng.random()<clamp(.40+.45*(direct[i]-.5)+.20*(press[j]-.5),.15,.80)
                    if from_goal_kick:
                        targets=[k for k in options if position(k,i,"attack")[2]>=.5] if launch else [k for k in options if position(k,i,"attack")[2]<.5]
                        if targets: receiver=choose(targets,[eff(k,'aerial') if launch else eff(k,'passing') for k in targets])
                        kind='chipped' if launch else 'short'
                        coordinated['long_goal_kicks']+=int(launch)
                    else: kind=pass_type(carrier,receiver)
                    if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) and offside(receiver,carrier,kind):
                        record_pass(carrier,receiver,kind,False,'build_up'); next_transition=j; award('indirect_free_kick',j,'offside'); break
                    # A dangerous delivery can be reached by a defender before its intended receiver.
                    depth=position(receiver,i,"attack")[2]
                    back=[d for d in defenders if d in line[j] and defensive_depth(d,j)<=.55]
                    if not from_goal_kick and depth>=.65 and kind in ('forward','through_ball','chipped') and back:
                        defender=max(back,key=lambda d:coverage(d,-lane(receiver),False,j)*eff(d,'defend'))
                        danger=clamp((depth-.5)*.85*coverage(defender,-lane(receiver),False,j)*eff(defender,'defend')/75,.02,.30)
                        if defense_rng.random()<danger and clear_danger(defender,-lane(receiver),pressure+.35,depth):
                            record_pass(carrier,receiver,kind,False,'build_up')
                            next_transition=clearance_recovery
                            break
                    intercepted=read_pass(defenders,receiver,kind,carrier) if not from_goal_kick and not (active_restart and active_restart[0]=='throw_in' and chain==step==0) else None
                    if intercepted is not None:
                        record_pass(carrier,receiver,kind,False,'build_up'); next_transition=intercepted
                        turnovers[i].append((minute,lane(carrier))); break
                    complete=r.random()<=pass_probability(carrier,receiver,kind)
                    # High deliveries may be contested at their destination, not the passer's location.
                    high_kind = 'goalkeeper launch' if role(carrier)=='GK' and kind=='chipped' else 'chipped pass' if kind=='chipped' else None
                    if high_kind:
                        candidates=[d for d in defenders if d in line[j]]
                        if candidates:
                            weights=[math.exp(-5*(defensive_depth(d,j)-(1-depth))**2-1.8*(lane(d)+lane(receiver))**2) for d in candidates]
                            opponent=aerial_rng.choices(candidates,weights)[0]
                            if aerial_rng.random()<(.95 if launch else .34)*weights[candidates.index(opponent)]*(.7+.6*direct[i]):
                                winner,event=aerial_duel(receiver,opponent,high_kind,clamp(.5+(aerial_skill(receiver)-aerial_skill(opponent))/140,.12,.88))
                                if winner is None: break
                                complete=winner==receiver
                                event['outcome']='directed header' if aerial_rng.random()<eff(winner,'decision')/100 else 'loose ball'
                                if event['outcome']=='loose ball':
                                    coordinated['second_ball_contests']+=1
                                    event['recovery_team']=sides[i] if aerial_rng.random()<(.65 if complete else .35) else sides[j]
                                else: event['recovery_team']=sides[i] if complete else sides[j]
                                record_pass(carrier,receiver,kind,complete,'build_up')
                                if event['recovery_team']==sides[j]:
                                    next_transition=j; turnovers[i].append((minute,lane(receiver))); break
                                carrier=receiver if complete and event['outcome']=='directed header' else choose(options,[coverage(k,lane(receiver),True,i)*eff(k,'decision') for k in options])
                                holder=carrier
                                continue

                    record_pass(carrier,receiver,kind,complete,'build_up')
                    if not complete:
                        if inaccurate_path(i,depth,attack_width(receiver,i),'misplaced pass',eff(carrier,'passing'),pressure,.18 if kind=='short' else .32):
                            next_transition=j; break
                        turnovers[i].append((minute,lane(carrier))); zones[i][{-1:"left",0:"centre",1:"right"}[lane(carrier)]+"_turnovers"]+=1
                        depth=position(receiver,i,"attack")[2]
                        back=[d for d in defenders if d in line[j] and defensive_depth(d,j)<=.55]
                        if depth>=.65 and kind in ('forward','through_ball','chipped') and back and defense_rng.random()<.48:
                            defender=max(back,key=lambda d:coverage(d,-lane(receiver),False,j)*eff(d,'defend'))
                            if not clear_danger(defender,-lane(receiver),pressure): next_transition=intercept(defenders,-lane(receiver),receiver,kind); break
                            else: next_transition=clearance_recovery; break
                        else: next_transition=intercept(defenders,-lane(receiver),receiver,kind)
                        break
                    carrier=receiver
                    # Advance to chance creation when the carrier sees an attacking opening.
                    if timing_rng.random()<clamp((depth-.25)*.65*eff(carrier,'decision')/80,.025,.65):
                        creator=carrier; break
                else:
                    creator=None; next_transition=i; holder=carrier
                sequence_lengths.append(step+1)
            if pending: creator=pending[1]; holder=creator
            if creator is not None: clock+=timing_rng.uniform(1,4) if pending else timing_rng.uniform(4,10)
            if next_restart is not None: continue
            if creator is None: transition=next_transition; continue
            q=p(creator)
            if discipline_rng.random()<.0015*misconduct_risk(creator):
                misconduct(creator,i,'diving to win a free kick'); transition=j; continue
            counterattack=transition==i; transition=None
            zone=detail.choices([-1,0,1],weights=[(3 if z==lane(creator) else 1)*(1+eff(creator,'decision')/100*(1-mean([coverage(d,-z,False,j) for d in defenders]))) for z in (-1,0,1)])[0]
            wide=zone!=0
            # Opponents face the opposite direction: attacking left meets defensive right.
            local=[coverage(k,-zone,False,j) for k in defenders]
            marker=choose(defenders,[pressure_reach(k,j)*eff(k,'decision')*eff(k,'defend')*(.5+.5*w) for k,w in zip(defenders,local)])
            support=sum(w*math.exp(-4*(defensive_depth(k,j)-.35)**2) for k,w in zip(defenders,local) if k!=marker)
            runners=sum(coverage(k,zone,True,i) for k in attackers if role(k) in ('ST','LW','RW','LM','RM','AM','CM'))
            overload=clamp(runners-support-1,-3,3)
            zone_name={-1:'left',0:'centre',1:'right'}[zone]
            zones[i][zone_name+'_attacks']+=1
            stats[marker]['defensive_contests']+=1
            stats[marker][zone_name+'_contests']+=1
            if restart is None and (overload>-.9 or counterattack):
                cover=[d for d in defenders if d!=marker and defensive_depth(d,j)<=.55]
                if cover:
                    helper=max(cover,key=lambda d:coverage(d,-zone,False,j)*eff(d,'decision')*(.5+.5*pressure_reach(d,j)))
                    if defense_rng.random()<.45*coverage(helper,-zone,False,j)*eff(helper,'decision')/100:
                        intervention(marker,'jockeying','attacker delayed')
                        intervention(helper,'covering_runs','space protected')
                        support+=.5; overload=max(-3,overload-.5)
            if discipline_rng.random()<.00012*misconduct_risk(marker)*(1+has(marker,'aggressive')):
                stats[marker]['misconduct']+=1
                dismiss(marker,j,discipline_rng.choices(['off-ball retaliation','punching','headbutting','spitting','biting','abusive language'],[8,4,2,1,.3,4])[0]); continue
            if r.random()<.005:
                k=choose(line[i],[.6+.04*p(k)['injury_proneness'] for k in line[i]]); q=p(k); q['injury']=r.randint(1,3); events.append([minute,'injury',sides[i],q['name']]); 
                if not substitute(i,k,True): line[i].remove(k)
                award('dropped_ball',i,'injury stoppage')
                continue
            aerial_edge=max(eff(k,'aerial') for k in attackers)-max(eff(k,'aerial') for k in defenders)
            early_delivery=not pending and (restart in ("corner","indirect_free_kick") or (restart is None and abs(ball[1]-34)>=14 and (ball[0] if i==0 else 105-ball[0])>=52.5 and r.random()<clamp((.30+.38*direct[i]+.12*has(creator,'crosser'))*(1+eff(creator,'decision')/100*aerial_edge/100),.05,.80)))
            # Each minute samples a possession, then a contest, then a possible shot.
            if not pending and not early_delivery and restart is None and r.random()>.83:
                holder=creator; coordinated["possession_recycles"]+=1; continue
            dribble=not pending and not early_delivery and restart is None and r.random()<clamp(.18+.08*has(creator,'dribbler')+.05*has(creator,'flair')+.025*wide-.02*max(0,support-2),.08,.42)
            if dribble:
                pace=eff(creator,'pace'); technique=(eff(creator,'passing')+eff(creator,'finish'))/2; power=eff(creator,'strength'); flair=has(creator,'flair')
                moves=['burst','knock_and_run','body_feint','stepover','shield_and_turn','nutmeg','roulette','drag_back','elastico','rainbow_flick']
                move=move_rng.choices(moves,[pace/4,pace/6*(1+wide),technique/4,technique/7*(1+flair),0,2*(1+flair),1*(1+flair),5, .5*(1+flair),.08*(1+flair)])[0]
                skill=pace if move in ('burst','knock_and_run') else power if move=='shield_and_turn' else technique
                penalty={'nutmeg':.08,'roulette':.07,'elastico':.12,'rainbow_flick':.22,'stepover':.025}.get(move,0)
            else: skill=0; penalty=0
            attack=skill if dribble else eff(creator,'passing'); defense=eff(marker,'defend')+2*has(marker,'press')+(.18*(eff(marker,'strength')-eff(creator,'strength')) if dribble else 0)+2*has(marker,'blocker')
            success=clamp(.65+(attack-defense)/180+.01*has(creator,'adaptable')-.06*press[j]+.018*overload,.22,.90)
            if dribble:
                if counterattack and not in_box(j) and eff(creator,'pace')>eff(marker,'pace') and challenge_foul(marker,creator,'holding',i,j,.12*misconduct_risk(marker)): continue
                if move=='body_feint' and challenge_foul(marker,creator,'push',i,j,.04): continue
                tackle=tackle_type(marker,creator)
                success=clamp(success-penalty-(0 if tackle=='contain' else tackle_adjust(marker,creator,tackle)),.15,.90)
            if not pending and not early_delivery and not dribble:
                target=select_receiver(creator,[k for k in attackers if k!=creator],True) if len(attackers)>1 else creator
                kind=pass_type(creator,target,True)
                success=clamp(pass_probability(creator,target,kind)+.018*overload+.01*has(creator,'adaptable'),.35,.99)
            if not pending and not early_delivery:
                stats[creator]['attempts']+=1; stats[creator]['dribbles' if dribble else 'progressive_passes']+=1
                intercepted=read_pass(defenders,target,kind,creator) if not dribble and restart is None else None
                if intercepted is not None:
                    record_pass(creator,target,kind,False,'progression'); transition=intercepted; continue
                complete=restart is not None or r.random()<=success
                if dribble:
                    outcome='beaten defender' if complete else 'forced wide' if tackle=='contain' else move_rng.choice(['dispossessed','heavy touch','forced wide'])
                    if outcome=='dispossessed' and duel_rng.random()<.16: outcome='loose ball retained'
                    if tackle!='contain' and (outcome in ('dispossessed','loose ball retained') or not in_box(j) and outcome=='beaten defender') and challenge_foul(marker,creator,tackle,i,j): continue
                    out=outcome in ('dispossessed','loose ball retained') and tackle_path(j,tackle,marker,creator,outcome=='loose ball retained')
                    if out: outcome='dispossessed'
                    ground_duel(marker,creator,tackle,{'beaten defender':'missed','dispossessed':'won','heavy touch':'miscontrol','forced wide':'contained','loose ball retained':'lost'}[outcome])
                    dribble_events.append(dict(minute=minute,player=creator,defender=marker,technique=move,completed=complete,zone=zone,outcome=outcome))
                    stats[creator]['dribble_'+move]+=1
                if dribble and out: continue
                if not dribble: record_pass(creator,target,kind,complete,'progression')
                if not complete:
                    if dribble and outcome in ('forced wide','loose ball retained'): transition=i; continue
                    if not dribble:
                        transition=intercept(defenders,-lane(target),target,kind); continue
                    transition=clearance_recovery if outcome=='dispossessed' and clear_danger(marker,-zone,.45+max(0,overload)/3) else j; continue
                stats[creator]['completed']+=1; stats[creator]['dribbles_completed' if dribble else 'progressive_passes_completed']+=1
                if not dribble and restart is None: creator=target
            if next_restart is not None: continue
            if restart:
                creator=max(attackers,key=lambda k:p(k)["penalty" if restart=="penalty" else "delivery"]); stats[creator][restart+"s_taken"]+=1
            run=None; runner=None
            if not pending and restart is None and len(attackers)>1:
                eligible=[k for k in attackers if k!=creator and role(k) in ('ST','LW','RW','LM','RM','AM','CM','LB','RB')]
                if eligible and move_rng.random()<.45:
                    runner=move_rng.choices(eligible,[coverage(k,zone,True,i)*(.5+eff(k,'decision')/100) for k in eligible])[0]
                    run=move_rng.choices(['blindside','overlap','support','decoy','underlap','in_behind','drop_deep'],[3,3 if wide and role(runner) in ('LB','RB','LM','RM','LW','RW') else 0,4,2,2 if wide else 0,3*(1+press[j]+counterattack),2])[0]
                    movement_events.append(dict(minute=minute,player=runner,carrier=creator,technique=run,zone=zone))
                    stats[runner]['run_'+run]+=1
                    pos,w,d=position(runner,i,'attack'); w=attack_width(runner,i)
                    bx=(ball[0] if i==0 else 105-ball[0])/105; by=(ball[1]-34)/34*(1 if i==0 else -1)
                    side=1 if by>=0 else -1
                    targets={'overlap':(side*.94,max(d,bx)+.10),'underlap':(by*.45,max(d,bx)+.08),'blindside':(w*.65,d+.10),'in_behind':(w,d+.15),'drop_deep':(w,d-.12),'support':(by,bx-.06),'decoy':(-side*.85,d+.08)}
                    def shift(k,team,phase,tw,td):
                        pos,w,d=position(k,team,phase)
                        w=attack_width(k,team) if phase=='attack' else defensive_width(k,team)
                        d=defensive_depth(k,team) if phase=='defend' else d
                        distance=math.hypot(34*(tw-w),105*(td-d))
                        fraction=min(1,(4+eff(k,'pace')/8)*(.6+eff(k,'decision')/200)/max(distance,.01))
                        movement_positions[team][k]=(pos,clamp(w+(tw-w)*fraction,-.98,.98),clamp(d+(td-d)*fraction,.02,.98))
                    shift(runner,i,'attack',*targets[run])
                    rw=attack_width(runner,i); rd=position(runner,i,'attack')[2]
                    available=[k for k in defenders if k!=marker and k in line[j]]
                    if available:
                        tracker=min(available,key=lambda k:math.hypot(105*(defensive_depth(k,j)-(1-rd)),34*(defensive_width(k,j)+rw))/(.5+eff(k,'decision')/100))
                        if defense_rng.random()<eff(tracker,'decision')/100:
                            shift(tracker,j,'defend',-rw,1-rd-.025)
                            intervention(tracker,'tracking_runs','runner tracked')
                        else:
                            shift(tracker,j,'defend',-by*.55,clamp(1-bx-.06,.05,.8))
                            intervention(tracker,'covering_runs','space covered')
                    movement_events[-1]['end_position']=[rd,rw]
                    if run=='overlap' and runner is not None and not early_delivery and lane(runner)==lane(creator) and lane(runner)!=0:
                        intercepted=read_pass(defenders,runner,'forward',creator)
                        complete=intercepted is None and pass_rng.random()<pass_probability(creator,runner,'forward')
                        record_pass(creator,runner,'forward',complete,'progression')
                        if not complete:
                            transition=intercepted if intercepted is not None else j; continue
                        locate(i,position(runner,i,"attack")[2],attack_width(runner,i))
                        pass_events[-1]['end_xy']=ball.copy()
                        creator=runner
            aerial_edge=max(eff(k,'aerial') for k in attackers)-max(eff(k,'aerial') for k in defenders)
            cross=early_delivery or (not pending and (restart in ("corner","indirect_free_kick") or (restart is None and abs(ball[1]-34)>=14 and (ball[0] if i==0 else 105-ball[0])>=52.5 and r.random()<clamp((.30+.38*direct[i]+.12*has(creator,'crosser'))*(1+eff(creator,'decision')/100*aerial_edge/100),.05,.80)))); candidates=attackers
            shooter=choose(candidates,[(3 if role(k)=='ST' else 1.6 if role(k) in ('LW','RW','AM') else .35 if role(k) in ('CB','LB','RB') else .8)*(eff(k,'aerial')/65 if cross else eff(k,'finish')/65)*(1.15 if cross and has(k,'aerial') else 1)*coverage(k,zone,True,i) for k in candidates])
            if cross and restart is None:
                central=[k for k in candidates if k!=creator and abs(attack_width(k,i))<.6]
                if central and shooter not in central: shooter=max(central,key=lambda k:eff(k,"aerial")*coverage(k,0,True,i))
                if not central: cross=False
            if restart in ("penalty","direct_free_kick"): shooter=creator
            delivery=None; second_ball=False
            if pending: shooter=creator; cross=False; second_ball=True; coordinated["rebound_chances" if pending[2]=="goalkeeper rebound" else "clearance_chances"]+=1
            if cross:
                depth=(ball[0] if i==0 else 105-ball[0])/105
                width=(ball[1]-34)/34*(1 if i==0 else -1)
                opponents=[k for k in defenders if k in line[j] and role(k)!='GK']
                def marking_distance(k,d):
                    return math.hypot(105*(1-position(k,i,'attack')[2]-defensive_depth(d,j)),34*(-attack_width(k,i)-defensive_width(d,j)))
                def space(k):
                    return min((marking_distance(k,d) for d in opponents),default=15)
                pressure=max((pressure_reach(d,j) for d in opponents),default=0)
                if restart is None:
                    options=[k for k in central if position(k,i,'attack')[2]>=.60]
                    if options:
                        shooter=choose(options,[(1+space(k)/8)*(eff(k,'finish')+eff(k,'aerial'))*(1+eff(creator,'decision')/100*space(k)/10) for k in options])
                marker=min(opponents,key=lambda d:marking_distance(shooter,d)/(1+eff(d,'decision')/100),default=marker)
                target_depth=position(shooter,i,'attack')[2]
                intelligence=eff(creator,'decision')/100
                kind=pass_rng.choices(['lofted_cross','driven_cross','early_cross','whipped_cross','ground_cross','cutback_cross'],[
                    40*clamp(1+aerial_edge/60,.4,1.6),
                    20*(1+pressure),
                    25*max(0,1-depth)*intelligence if restart is None else 0,
                    15*(1+pressure)*eff(creator,'passing')/75,
                    18*(1+space(shooter)/10)*intelligence if restart is None else 0,
                    45*intelligence if restart is None and depth>.82 and target_depth<depth-.04 else 0])[0]
                stats[creator]['crosses']+=1
                stats[creator]['open_play_crosses' if restart is None else 'set_piece_crosses']+=1
                aerial=kind in ('lofted_cross','early_cross','whipped_cross')
                skill='aerial' if aerial else 'decision'
                duel=clamp(.5+(eff(shooter,skill)-eff(marker,skill))/140+(space(shooter)-3)/35,.12,.88)
                # Delivery pressure is separate from marking the receiver.
                x=ball[0]/105 if j==0 else 1-ball[0]/105
                y=(ball[1]-34)/34*(1 if j==0 else -1)
                dx=1-position(shooter,i,"attack")[2]-x
                dy=-attack_width(shooter,i)-y
                def cross_contact(k):
                    px=defensive_depth(k,j)-x
                    py=defensive_width(k,j)-y
                    t=clamp((105**2*px*dx+34**2*py*dy)/(105**2*dx*dx+34**2*dy*dy+1e-9),0,1)
                    distance=math.hypot(105*(px-t*dx),34*(py-t*dy))
                    reach=math.exp(-max(0,distance-(2+eff(k,'pace')/15)*(1+press[j]))/(2+eff(k,'pace')/20))*(1-.65*t if aerial else 1)*(1-.25*t if kind in ('driven_cross','whipped_cross') else 1)
                    return reach,t
                blocker=max((k for k in defenders if k in line[j] and role(k)!='GK'),key=lambda k:cross_contact(k)[0]*(eff(k,'defend')+eff(k,'decision')),default=None)
                if restart is None and blocker is not None and defense_rng.random()<.35*cross_contact(blocker)[0]*(eff(blocker,'defend')+eff(blocker,'decision'))/150:
                    record_pass(creator,shooter,kind,False,'cross'); intervention(blocker,'cross_blocks','delivery stopped')
                    t=cross_contact(blocker)[1]
                    locate(j,x+t*dx,y+t*dy)
                    angle=math.atan2(34*dy,105*dx)+restart_rng.uniform(-math.pi*.75,math.pi*.75)
                    # Under pressure near the byline, a defender can deliberately concede a corner.
                    distance=restart_rng.uniform(3,35)
                    if x+t*dx<1/3 and defense_rng.random()<eff(blocker,'decision')/100:
                        angle=math.pi+restart_rng.uniform(-.35,.35)
                        distance=restart_rng.uniform(25,50)
                    if ball_path(j,distance*math.cos(angle)/105,distance*math.sin(angle)/34,'deflected cross'): continue
                    transition=recover_deflection(); continue
                accuracy=clamp((.48 if restart else .39)+(eff(creator,'passing')-75)/180+(.03 if has(creator,'crosser') else 0)-.08*pressure+{'driven_cross':-.03,'early_cross':-.05,'whipped_cross':-.04,'ground_cross':.02,'cutback_cross':.03}.get(kind,0),.15,.75)
                accurate=pass_rng.random()<accuracy
                complete=accurate and r.random()<=duel
                contested=accurate and aerial and aerial_rng.random()<clamp(.55+.35*coverage(marker,-zone,False,j)-.06*overload-space(shooter)/40,.25,.95)
                if contested:
                    winner,event=aerial_duel(shooter,marker,'cross',clamp(.5+(aerial_skill(shooter)-aerial_skill(marker))/140,.12,.88))
                    if winner is None: continue
                    complete=winner==shooter
                elif accurate and aerial:
                    complete=aerial_rng.random()<.80
                    coordinated['uncontested_aerial_deliveries']+=1
                delivery=record_pass(creator,shooter,kind,complete,'cross')
                if not complete:
                    if not accurate and inaccurate_path(i,position(shooter,i,'attack')[2],attack_width(shooter,i),'overhit cross',eff(creator,'passing'),press[j],.38): continue
                    if accurate:
                        if contested: aerial_losses[i]+=1
                        if not clear_danger(marker,-zone,.7+max(0,overload)/3):
                            intervention(marker,'cross_recoveries','ball controlled'); transition=j; continue
                        if next_restart is not None or clearance_recovery!=i: transition=clearance_recovery; continue
                    # A clearance or deflection can fall to an attacker, without completing the cross.
                    if pass_rng.random()>=clamp(.22+.025*overload,.08,.38): continue
                    second_ball=True; cross=False; restart=None; delivery=None
                    shooter=choose(attackers,[eff(k,'decision')*(2 if role(k) in ('ST','AM','CM') else 1) for k in attackers]); creator=shooter
                    events.append([minute,'second_ball',sides[i],p(shooter)['name']])
                else:
                    stats[creator]['crosses_completed']+=1
                    stats[creator]['open_play_crosses_completed' if restart is None else 'set_piece_crosses_completed']+=1
            if not pending and restart not in ("penalty","direct_free_kick") and r.random()>(.72 if restart=='corner' else .84)+.04*has(shooter,'longshot'): continue
            if not cross and not second_ball and creator!=shooter:
                kind=pass_type(creator,shooter,True)
                if offside(shooter,creator,kind):
                    record_pass(creator,shooter,kind,False,'chance_creation'); transition=j; award('indirect_free_kick',j,'offside'); continue
                intercepted=read_pass(defenders,shooter,kind,creator) if restart is None else None
                if intercepted is not None:
                    record_pass(creator,shooter,kind,False,'chance_creation'); transition=intercepted; continue
                complete=pass_rng.random()<pass_probability(creator,shooter,kind)
                delivery=record_pass(creator,shooter,kind,complete,'chance_creation')
                if not complete:
                    # A deflected final pass can return to the ball carrier.
                    if pass_rng.random()>=.22:
                        transition=clearance_recovery if clear_danger(marker,-zone,.8+max(0,overload)/3) else j; continue
                    shooter=creator; delivery=None; second_ball=True
            # Shot quality is separate from finishing and goalkeeper ability.
            quality=r.choices([.035,.085,.16,.32,.52],[30,36,23,9,2])[0]; quality=clamp(quality*(.8+eff(creator,'decision')/250)*(1.1-eff(marker,'defend')/500),.015,.65)
            error=restart is None and detail.random()<.035*(1.5-eff(marker,'decision')/100)*clamp(1+.12*overload+.25*(1-player_fit(P[marker],role(marker))),.6,1.6)
            if error: quality=min(.65,quality*1.5); stats[marker]['errors_to_shot']+=1; events.append([minute,'defensive_error',sides[j],p(marker)['name']])
            if second_ball: quality*=.85
            if delivery and not restart: quality=clamp(quality*{'through_ball':1.55,'cutback':1.40,'backheel':1.08,'early_cross':.9}.get(delivery['technique'],1),.015,.65)
            if restart: quality={'penalty':.76,'direct_free_kick':.065,'corner':.105,'indirect_free_kick':.13}[restart]
            if restart is None and has(shooter,'longshot') and r.random()<.35: quality*=.55
            # Technique is chosen before resolution; cross represents an aerial delivery.
            flair=1+has(shooter,'flair')
            if cross and aerial:
                technique=shot_rng.choices(['header','diving_header','volley','half_volley','overhead_kick'],[75+eff(shooter,'aerial')/10,2,12,10,flair])[0]
            elif restart=='penalty':
                technique=shot_rng.choices(['placed','power','panenka'],[65,34,flair])[0]
            elif restart=='direct_free_kick':
                technique=shot_rng.choices(['curl','power','placed'],[55,30,15])[0]
            else:
                technique=shot_rng.choices(['placed','power','curl','tap_in','half_volley','volley','chip','backheel'],[35+8*has(shooter,'composed'),25+15*has(shooter,'power'),12*flair,15 if quality>=.30 else 0,14,5,2*flair if quality>=.16 else 0,.4*flair if quality>=.16 else 0])[0]
            headed=technique in ('header','diving_header')
            factor={'header':.92,'diving_header':.82,'volley':.90,'half_volley':.95,'overhead_kick':.65,'chip':.90,'backheel':.75,'panenka':.95,'tap_in':1.10}.get(technique,1.0)
            if restart!='penalty': quality=clamp(quality*factor,.008,.76)
            shot=dict(minute=minute,team=sides[i],player=p(shooter)['name'],technique=technique,body_part='head' if headed else 'foot',type=restart or 'open_play',xg=round(quality,4),first_time=cross or technique in ('tap_in','volley','half_volley','backheel'),zone=zone_name,origin=pending[2] if pending else 'second_ball' if second_ball else 'delivery' if delivery else 'individual')
            holder=None
            shot_events.append(shot)
            if creator!=shooter:
                stats[creator]['key_passes']+=1; stats[creator]['xa']+=quality
                if delivery: delivery['shot_index']=len(shot_events)-1; shot['delivery']=delivery['technique']
            if quality>=.30: stats[shooter]['big_chances']+=1
            if restart=='penalty': stats[marker]['penalties_conceded']+=1
            if headed: stats[shooter]['headed_shots']+=1
            stats[shooter]['shots_'+technique]+=1
            zones[i][zone_name+'_shots']+=1; zones[i][zone_name+'_xg']+=quality
            recent[i].append((minute,zone,quality)); xg[i]+=quality; stats[shooter]['shots']+=1; stats[shooter]['xg']+=quality
            gk=keepers[0] if keepers else None; keeper=eff(gk,'keeping') if gk else 25
            chance=clamp(quality*.83*math.exp((eff(shooter,'finish')+2*has(shooter,'power')-75)/85-(keeper-75)/85),.008,.85)
            if restart=='penalty': chance=clamp(.76+(p(shooter)['penalty']-75)/300-(keeper-75)/400,.55,.9)
            if restart!='penalty' and defense_rng.random()<clamp(.18*(eff(marker,'defend')/75)*coverage(marker,-zone,False,j)*(1+.25*has(marker,'blocker')),.03,.32):
                shot['outcome']='blocked'; stats[shooter]['shots_blocked']+=1; intervention(marker,'shot_blocks','shot stopped')
                if deflect_path(j,'blocked shot',35*{'power':1.25,'volley':1.15,'chip':.55,'tap_in':.65}.get(technique,1),25,math.atan2(-(ball[1]-34)*(1 if j==0 else -1),-max(.5,ball[0] if j==0 else 105-ball[0])),eff(marker,'defend')): pass
                else: transition=clearance_recovery if clear_danger(marker,-zone,.85) else j
            elif r.random()<chance:
                if restart!='penalty' and defense_rng.random()<.025*eff(marker,'decision')/75:
                    shot['outcome']='goal_line_block'; stats[shooter]['on_target']+=1; intervention(marker,'goal_line_clearances','goal prevented'); transition=goal_line_deflection(marker); continue
                shot['outcome']='goal'; stats[shooter]['goals_'+technique]+=1
                zones[i][zone_name+'_goals']+=1
                score[i]+=1; stats[shooter]['goals']+=1;
                if error: stats[marker]['errors_to_goal']+=1
                if gk: stats[gk]['goals_conceded']+=1
                if restart: stats[shooter][restart+'_goals']+=1
                stats[shooter]['on_target']+=1; assist=creator if creator!=shooter else None
                if assist:
                    stats[assist]['assists']+=1
                    if delivery: delivery['goal_assist']=True; stats[assist]['assists_'+delivery['technique']]+=1
                goals.append(dict(minute=minute,team=sides[i],player=p(shooter)['name'],type=restart or 'open_play',technique=technique,assist=p(assist)['name'] if assist else None)); events.append([minute,'goal',sides[i],p(shooter)['name']])
                award('kick_off',j,'goal scored')
                q=p(shooter)
                if discipline_rng.random()<.006*(1+.6*has(shooter,'flair'))*misconduct_risk(shooter)*(1+.5*(minute>=75 and score[i]-score[j]==1)):
                    misconduct(shooter,i,discipline_rng.choices(['removing shirt during celebration','provocative celebration','mask celebration','climbing perimeter fence'],[12,4,1,1])[0])
            else:
                if quality>=.30: stats[shooter]['big_chances_missed']+=1
                if restart=='penalty': stats[shooter]['penalties_missed']+=1
                if r.random()<.34:
                    shot['outcome']='saved' if gk else 'goal_line_block'
                    stats[shooter]['on_target']+=1
                    if gk: stats[gk]['saves']+=1
                    if gk:
                        force={'power':1.4,'volley':1.25,'half_volley':1.1,'chip':.55,'tap_in':.65}.get(technique,1)
                        control=clamp(keeper/85,.45,1.2)
                        save_type=restart_rng.choices(['caught','collected','parried_safe','parried_danger','fumble','fingertip'],[32*control/force,15*control/force,24*force,15*force/control,3/control,11*force])[0]
                        shot['save_type']=save_type; stats[gk]['save_'+save_type]+=1
                        transition=j
                        if save_type in ('caught','collected'): locate(j,.025,0)
                        else:
                            dx,dy={'parried_safe':(restart_rng.uniform(-.09,.10),.38),'parried_danger':(restart_rng.uniform(-.04,.07),.12),'fumble':(.025,.04),'fingertip':(-.055,.18)}[save_type]
                            placement=restart_rng.uniform(-.108,.108)  # estimated on-target placement within goal width
                            shot['placement']=placement
                            locate(j,.025,placement)
                            if not ball_path(j,dx*force*restart_rng.uniform(.5,1.5),dy*force*restart_rng.uniform(-1,1),'save '+save_type):
                                x=max(attackers,key=lambda k:coverage(k,zone,True,i)*eff(k,'decision'))
                                y=max(defenders,key=lambda k:coverage(k,-zone,False,j)*eff(k,'decision'))
                                attack=coverage(x,zone,True,i)*eff(x,'decision'); defend=coverage(y,-zone,False,j)*eff(y,'decision')
                                if restart_rng.random()<attack/(attack+defend*(2 if save_type=='parried_safe' else 1)):
                                    transition=i; clearance_chance=(i,x,'goalkeeper rebound'); shot['recovery']=sides[i]
                                else:
                                    shot['recovery']=sides[j]
                                    if clear_danger(y,-zone,.95): transition=clearance_recovery if clearance_recovery is not None else j
                    else:
                        intervention(marker,'goal_line_clearances','goal prevented'); transition=goal_line_deflection(marker)
                else:
                    shot['outcome']=shot_rng.choices(['blocked','wide','over','woodwork','mishit'],[0,35,24,5,6])[0]
                    stats[shooter]['shots_'+shot['outcome']]+=1
                    if shot['outcome'] in ('wide','over'): award('goal_kick',j,'missed shot')
                    elif shot['outcome']=='mishit':
                        if not inaccurate_path(i,1,0,'mishit shot',eff(shooter,'finish'),press[j],.55): transition=j
                    else: # Woodwork: the ball rebounds into the field, not automatic keeper possession.
                        post=restart_rng.choice([-.108,.108])
                        locate(j,0,post)  # shot reaches the post before rebounding
                        if not ball_path(j,restart_rng.uniform(.03,.18),restart_rng.uniform(-.25,.25),'woodwork rebound'):
                            x=max(attackers,key=lambda k:coverage(k,zone,True,i)*eff(k,'decision'))
                            y=max(defenders,key=lambda k:coverage(k,-zone,False,j)*eff(k,'decision'))
                            attack=coverage(x,zone,True,i)*eff(x,'decision'); defend=coverage(y,-zone,False,j)*eff(y,'decision')
                            if restart_rng.random()<attack/(attack+defend):
                                transition=i; clearance_chance=(i,x,'woodwork rebound')
                            else: transition=clearance_recovery if clear_danger(y,-zone,.85) else j
            if gk: stats[gk]['xg_faced']+=quality
    coordinated["max_build_up_actions"]=max(sequence_lengths,default=0)
    coordinated["long_build_up_sequences"]=sum(n>=10 for n in sequence_lengths)
    ratings={}
    for k,st in stats.items():
        st['shots_off_target']=st['shots']-st['on_target']-st['shots_blocked']
        if p(k)['pos']=='GK': st['clean_sheet']=int(st['goals_conceded']==0 and st['minutes']>=60)
    for k,st in stats.items():
        q=p(k); i=0 if k.startswith(h+'/') else 1
        rating=match_rating(st,q['pos'],score[i],score[1-i])
        ratings[k]=round(rating,1)
        if st['yellow']==1 and not st['second_yellow'] and q['yellows']>=5:
            q['ban']=max(q['ban'],1); q['yellows']-=5
        if k in P:
            q['apps']+=1; q['rated_apps']+=1; q['rating_sum']+=ratings[k]; q['goals']+=st['goals']; q['assists']+=st['assists']; q['form']=clamp(.60*q['form']+(1.0+.01*q['ambition'])*(rating-6.8),-3,3)
    team_stats={t:dict(sum((Counter(st) for k,st in stats.items() if k.startswith(t+'/')),Counter())) for t in sides}
    return dict(ball_events=ball_events,final_ball_xy=ball,restart_events=restart_events,aerial_events=aerial_events,defensive_events=defensive_events,tackle_events=tackle_events,dribble_events=dribble_events,movement_events=movement_events,pass_events=pass_events,shot_events=shot_events,coordinated=dict(coordinated),tactical_evidence=dict(shots=recent,turnovers=turnovers),phase_formations=dict(zip(sides,phase_shapes)),formations=dict(zip(sides,shapes)),zones={t:dict(zones[i]) for i,t in enumerate(sides)},team_stats=team_stats,day=s['day']+1,home=h,away=a,score=score,xg=[round(x,2) for x in xg],possession=[round(100*x/max(1,sum(poss))) for x in poss],goals=goals,events=events,ratings=ratings,stats={k:dict(v) for k,v in stats.items()})
def table(s):
    t={k:dict(club=k,P=0,W=0,D=0,L=0,GF=0,GA=0,GD=0,Pts=0) for k in ROSTERS}
    for m in s['history']:
        for i,k in enumerate([m['home'],m['away']]):
            x,y=m['score'][i],m['score'][1-i]; z=t[k]; z['P']+=1; z['GF']+=x; z['GA']+=y; z['GD']+=x-y; z['W']+=x>y; z['D']+=x==y; z['L']+=x<y; z['Pts']+=3 if x>y else int(x==y)
    return sorted(t.values(),key=lambda z:(-z['Pts'],-z['GD'],-z['GF'],z['club']))
def player_totals(s):
    totals={k:Counter() for k in s['players']}
    for m in s['history']:
        for k,st in m.get('stats',{}).items():
            if k in totals: totals[k].update(st)
    return {k:dict(v, historical_goals=s['players'][k]['goals'], historical_apps=s['players'][k]['apps']) for k,v in totals.items()}
def advance(s):
    if s['day']>=18: return []
    r=random.Random(s['seed']+s['day']); ms=[match(s,h,a,r) for h,a in fixtures()[s['day']]]; s['history']+=ms; s['day']+=1; return ms
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('command',choices=['next','table','reset','season','stats']); ap.add_argument('--save',default='cartoon_save_v333e6z13.json'); args=ap.parse_args(); path=Path(args.save); s=json.loads(path.read_text()) if path.exists() and args.command!='reset' else new()
    if args.command=='stats': print(json.dumps(player_totals(s),indent=2))
    if args.command=='next': print(json.dumps(advance(s),indent=2))
    if args.command=='season':
        while s['day']<18: advance(s)
    print(json.dumps(table(s),indent=2)); path.write_text(json.dumps(s,indent=2))
