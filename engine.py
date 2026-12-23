"""Front door: a new season, its fixtures, and playing a match. The match itself is in match/."""
from league import fixtures
from match import match
from physics import PhysicalFrame
from players import add_benches, new

if __name__=='__main__':
    from main import main
    main()
