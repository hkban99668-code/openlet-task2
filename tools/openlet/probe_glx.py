"""Probe the current DISPLAY using GLX, without installing glxinfo."""
from ctypes import CDLL, c_void_p as P, c_int as I, c_char_p, POINTER
x, gl = CDLL("libX11.so.6"), CDLL("libGL.so.1")
def call(lib, name, result, args, *values):
    f = getattr(lib, name)
    f.restype, f.argtypes = result, args
    return f(*values)

d = call(x, "XOpenDisplay", P, [c_char_p], None)
if not d:
    raise SystemExit("Cannot open DISPLAY")
attrs = (I*2)(4,0)
v = call(gl, "glXChooseVisual", P, [P,I,POINTER(I)], d,0,attrs)
if not v:
    raise SystemExit("No RGBA visual")
ctx = call(gl, "glXCreateContext", P, [P,P,P,I], d,v,None,1)
if not ctx or not call(gl,"glXMakeCurrent",I,[P,P,P],d,None,ctx):
    raise SystemExit("Cannot bind GLX context")
for label, key in [("vendor",0x1F00),("renderer",0x1F01),("version",0x1F02)]:
    print(label,call(gl,"glGetString",c_char_p,[I],key).decode())
