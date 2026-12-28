import importlib.machinery, importlib.util
l = importlib.machinery.SourceFileLoader("g", "vegas-charge-guard"); g = importlib.util.module_from_spec(importlib.util.spec_from_loader("g", l)); l.exec_module(g)
f = g.limit_step
assert f(0, False, True, 100, False) == False      # switch off: charges to full
assert f(80, False, True, 60, False) == False       # charging towards 80, phone kept awake
assert f(80, False, True, 80, False) == True       # stop, may sleep
assert f(80, False, True, 78, True) == True        # no flicker around 80
assert f(80, False, True, 77, True) == False        # tops up again
assert f(80, True, True, 90, True) == False        # this time to 100
assert f(80, False, False, 90, True) == False      # unplugged
print("charge limit ok")
