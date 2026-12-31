from checked_views import Axis, View


def transform(dims, codes, observe, actions, op, args):
    view = View(codes, dims, codes.__getitem__)
    if op=="project":
        view = view.project(*args)
    elif op=="reshape":
        view = view.reshape(*[(Axis(a,b),n) for a,b,n in args])
    elif op=="refine":
        view = view.refine(Axis(*args), observe, actions)
    return view.axes,view.codes,view.check(observe,actions)
