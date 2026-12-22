"""What each player attribute means in the finished game, and how they are shown.

Meanings and titles follow Football Manager; the headline scores and their
shares follow EA Sports FC. Descriptions are the aim, not what matches do today.
`python3 attributes.py > ATTRIBUTES.md` rewrites the guide.
"""

GROUPS = {
'Technical': dict(
    finish=('Finishing', 'Putting shots where he wants from inside the box'),
    long_shots=('Long shots', 'Putting shots where he wants from outside the box'),
    passing=('Short passing', 'Accuracy and weight of passes over short distances'),
    long_passing=('Long passing', 'Accuracy and weight of passes over long distances'),
    delivery=('Crossing', 'Putting crosses and corners where teammates can attack them'),
    first_touch=('First touch', 'Bringing the ball under control when it arrives'),
    dribbling=('Dribbling', 'Keeping the ball close while running and beating opponents'),
    technique=('Technique', 'Pulling off the hard things: volleys, curl, outside of the foot'),
    heading=('Heading', 'Directing the ball with the head'),
    defend=('Tackling', 'Timing a challenge to win the ball cleanly'),
    marking=('Marking', 'Staying close to an opponent and following his runs'),
    free_kicks=('Free kicks', 'Accuracy and bend of direct free kicks'),
    penalty=('Penalties', 'Accuracy from the penalty spot')),
'Mental': dict(
    decision=('Decisions', 'Picking the right option at the right time'),
    vision=('Vision', 'Spotting passes and openings others miss'),
    anticipation=('Anticipation', 'Reading what happens next: interceptions and loose balls'),
    composure=('Composure', 'Staying calm on the ball with an opponent close'),
    concentration=('Concentration', 'Staying switched on for 90 minutes, with few late lapses'),
    positioning=('Positioning', 'Being in the right place when defending'),
    off_the_ball=('Off the ball', 'Finding space and timing runs when attacking'),
    flair=('Flair', 'Trying skills and the unexpected; harder to predict'),
    work_rate=('Work rate', 'How much running he chooses to do, both ways'),
    teamwork=('Teamwork', 'Sticking to the plan and helping teammates'),
    aggression=('Aggression', 'How hard he goes into physical battles; not the same as dirty'),
    bravery=('Bravery', 'Putting his body in where it might hurt: blocks, headers, tackles'),
    determination=('Determination', 'Not giving up when losing or tired; drives training'),
    leadership=('Leadership', 'Lifting and steadying teammates; makes a good captain')),
'Physical': dict(
    pace=('Sprint speed', 'Fastest running speed'),
    acceleration=('Acceleration', 'How quickly he reaches that speed'),
    agility=('Agility', 'How quickly he turns and changes direction'),
    balance=('Balance', 'Staying on his feet when bumped, turning or stretching'),
    strength=('Strength', 'Holding opponents off and winning shoulder battles'),
    stamina=('Stamina', 'How long he keeps going before he tires'),
    jumping_reach=('Jumping', 'How high he gets off the ground'),
    shot_power=('Shot power', 'How hard he can strike the ball'),
    height=('Height', 'In metres; helps in the air and changes his stride')),
'Goalkeeping': dict(
    gk_reflexes=('Reflexes', 'How quickly he reacts to a shot'),
    gk_diving=('Diving', 'How far and fast he gets across the goal'),
    gk_handling=('Handling', 'Holding the ball instead of spilling it'),
    gk_positioning=('Keeper positioning', 'Standing in the right spot before the shot'),
    gk_kicking=('Kicking', 'Distance and accuracy of goal kicks and clearances')),
'Hidden': dict(
    consistency=('Consistency', 'How often he plays to his level'),
    important_matches=('Big matches', 'Raising or losing his level in finals and derbies'),
    pressure=('Pressure', 'Coping with expectation off the pitch: a big fee, critics, a bad run'),
    professionalism=('Professionalism', 'How well he trains and looks after himself; shapes how he develops'),
    ambition=('Ambition', 'Wanting trophies and bigger clubs; drives transfers and contracts'),
    temperament=('Temperament', 'Keeping his temper when things go against him'),
    dirtiness=('Dirtiness', 'Willingness to foul, bend the rules and cheat'),
    adaptability=('Adaptability', 'Settling at a new club and learning new positions'),
    injury_proneness=('Injury proneness', 'How easily he gets hurt')),
}

# Overall scores the match code still reads directly. Not shown: the attributes
# above cover them.
TOTALS = dict(aerial='jumping, heading and strength', keeping='all the goalkeeping attributes')

# Percent of each headline. EA FC's volleys and curve are our technique, its
# interceptions our anticipation, and its two tackles our one.
HEADLINES = {
'Pace': dict(pace=55, acceleration=45),
'Shooting': dict(finish=45, long_shots=20, shot_power=20, off_the_ball=5, penalty=5, technique=5),
'Passing': dict(passing=35, vision=20, delivery=20, long_passing=15, free_kicks=5, technique=5),
'Dribbling': dict(dribbling=50, first_touch=35, agility=10, balance=5),
'Defending': dict(defend=40, marking=30, anticipation=20, heading=10),
'Physical': dict(strength=50, stamina=25, aggression=20, jumping_reach=5),
}
KEEPER_HEADLINES = {
'Diving': dict(gk_diving=100),
'Handling': dict(gk_handling=100),
'Kicking': dict(gk_kicking=100),
'Reflexes': dict(gk_reflexes=100),
'Speed': dict(pace=55, acceleration=45),
'Positioning': dict(gk_positioning=100),
}

def headline(p):
    """The six scores on a player's card."""
    scores = KEEPER_HEADLINES if p['pos'] == 'GK' else HEADLINES
    return {name: round(sum(p[a]*share for a, share in parts.items())/100) for name, parts in scores.items()}

def guide():
    names = {a: name for group in GROUPS.values() for a, (name, _) in group.items()}
    lines = ['# Player attributes', '',
             'What each attribute should do in the finished game. Matches do not use all of them yet.',
             'Made from `attributes.py`; change it there.', '',
             '## Headline scores', '', 'Worked out from the attributes below, for display only.', '']
    for title, scores in (('Outfield', HEADLINES), ('Goalkeeper', KEEPER_HEADLINES)):
        lines += [f'| {title} | Made from |', '|---|---|']
        lines += [f"| **{name}** | {', '.join(f'{names[a]} {share}%' for a, share in parts.items())} |" for name, parts in scores.items()]+['']
    for title, group in GROUPS.items():
        lines += [f'## {title} ({len(group)})', '']
        if title == 'Hidden': lines += ['Not shown to the player; scouts hint at them.', '']
        lines += ['| Attribute | What it should do | In code |', '|---|---|---|']
        lines += [f'| **{name}** | {what} | `{a}` |' for a, (name, what) in group.items()]+['']
    lines += ['## Not shown', '', 'Overall scores the match code still uses.', '']
    return '\n'.join(lines+[f'- `{a}`: covers {what}' for a, what in TOTALS.items()])+'\n'

if __name__ == '__main__':
    print(guide(), end='')
