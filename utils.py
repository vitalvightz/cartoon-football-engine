GRAVITY=9.81

def clamp(x,a,b): return max(a,min(b,x))
def mean(xs): return sum(xs)/max(1,len(xs))

def replace(thing, **changes):
    """dataclasses.replace for a frozen dataclass, checks and all, by copying its fields at once."""
    new=object.__new__(type(thing)); fields=new.__dict__
    fields.update(thing.__dict__); known=len(fields); fields.update(changes)
    if len(fields)!=known: raise TypeError(f'{type(thing).__name__} has no such field: {changes.keys()-thing.__dict__.keys()}')
    if hasattr(new,'__post_init__'): new.__post_init__()
    return new


def mix(seed):
    """(value 0-1, next seed): SplitMix64, the same in any language to the last digit."""
    seed=(seed+0x9E3779B97F4A7C15)&(2**64-1); z=seed
    z=(z^z>>30)*0xBF58476D1CE4E5B9&(2**64-1); z=(z^z>>27)*0x94D049BB133111EB&(2**64-1)
    return ((z^z>>31)>>11)/2**53,seed
