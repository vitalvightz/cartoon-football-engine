"""Swap parts of a package for a while, in every file that uses them.

    with swap(physics,advance_tick=mine): ...

A package's files each import the names they need, so replacing one on the
package alone would not reach them."""
import sys
from contextlib import contextmanager


@contextmanager
def swap(package,**new):
    files=[module for name,module in list(sys.modules.items()) if name==package.__name__ or name.startswith(package.__name__+'.')]
    was=[(module,name,vars(module)[name]) for module in files for name in new if name in vars(module)]
    missing=set(new)-{name for _,name,_ in was}
    if missing: raise AttributeError(f'{package.__name__} has no {sorted(missing)}')
    for module,name,_ in was: setattr(module,name,new[name])
    try: yield
    finally:
        for module,name,old in was: setattr(module,name,old)


def source(package):
    """The text of a module, or of every file in a package."""
    import inspect
    return '\n'.join(inspect.getsource(module) for name,module in sorted(sys.modules.items())
                     if name==package.__name__ or name.startswith(package.__name__+'.'))
