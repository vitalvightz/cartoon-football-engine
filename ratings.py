import math
from utils import clamp

def match_rating(st,pos,gf,ga,*,analytics=None):
    defense=pos in ('CB','LB','RB'); midfield=pos in ('CM','DM','AM','LM','RM')
    minutes=st['minutes']/90
    passing=(st['passes_completed']-.82*st['passes'])*(.055 if midfield else .035)
    defending=(.055*st['interceptions']+.12*st['tackles']+.09*st['aerials'])* (1.35 if defense else .8 if midfield else .5)
    defending-=.06*(st['tackle_attempts']-st['tackles']+st['aerial_attempts']-st['aerials'])
    creation=.11*(st['key_passes']+st['assists'])+.09*st['dribbles_completed']-.05*(st['dribbles']-st['dribbles_completed'])
    shooting=.78*st['goals']+.55*st['assists']+.035*st['on_target']-.22*max(0,st['big_chances_missed']-st['penalties_missed'])-.65*st['penalties_missed']
    keeping=(.10*st['saves']+.65*(st['xg_faced']-st['goals_conceded'])) if pos=='GK' else 0
    clean=(.35 if ga==0 and st['minutes']>=60 else -.10*ga*minutes) if defense or pos=='GK' else 0
    discipline=.22*st['yellow']+1.25*st['red']+.55*st['penalties_conceded']
    raw=6.17+passing+defending+creation+shooting+keeping+clean-discipline+.12*((gf>ga)-(gf<ga))*minutes-.35*st['errors_to_shot']-.50*st['errors_to_goal']
    if analytics is not None:
        # Replace only the keeper expectation when exact attribution is available.
        # Replace the existing missed-chance count, not its weight.
        missed = max(0,st['big_chances_missed']-st['penalties_missed'])
        raw += .22*(missed-analytics.get('model_big_chances_missed', missed))
        raw += .65*(analytics.get('xg_faced', st['xg_faced'])-st['xg_faced']) if pos=='GK' else 0
    return clamp(raw if raw<=8 else 8+3.5*(1-math.exp(-(raw-8)/3.5)),3,10)
