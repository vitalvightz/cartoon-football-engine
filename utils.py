GRAVITY=9.81

def clamp(x,a,b): return max(a,min(b,x))
def mean(xs): return sum(xs)/max(1,len(xs))


def replace(thing, **changes):
    """``dataclasses.replace`` for a frozen dataclass, checks and all, several
    times faster: a posed body is some hundred such copies."""
    new=object.__new__(type(thing)); fields=new.__dict__
    fields.update(thing.__dict__); known=len(fields); fields.update(changes)
    if len(fields)!=known: raise TypeError(f'{type(thing).__name__} has no such field: {changes.keys()-thing.__dict__.keys()}')
    if hasattr(new,'__post_init__'): new.__post_init__()
    return new
