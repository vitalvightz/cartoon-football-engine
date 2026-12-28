"""Numbers shared by the match files."""
GOAL_HALF_WIDTH=3.66
# How often a beaten marker gets the chance to foul on purpose. Set so that the
# fouls given for it stay as common as before the referee could miss one.
DELIBERATE = .14
# How much likelier (or less) a pass is to arrive, by kind.
PASS_DIFFICULTY={'through_ball':-.12,'switch':-.07,'chipped':-.08,'backheel':-.12,'cutback':-.05,'backward':.04,'layoff':.02}
PLAYING_DISTANCE=1.3   # m, as discipline.physical_challenge judges a ball within playing distance
