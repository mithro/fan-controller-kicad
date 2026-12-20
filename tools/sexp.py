# SPDX-License-Identifier: Apache-2.0
import re
TOK = re.compile(r'\s*(\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+)')
def parse(s):
    pos=0; stack=[[]]
    for m in TOK.finditer(s):
        t=m.group(1)
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0]
def dump(x, ind=0):
    if isinstance(x,list):
        if not x: return '()'
        simple = all(not isinstance(e,list) for e in x)
        if simple: return '('+' '.join(x)+')'
        out='('+x[0]
        for e in x[1:]:
            if isinstance(e,list): out+='\n'+'  '*(ind+1)+dump(e,ind+1)
            else: out+=' '+e
        return out+')'
    return x
def find(x, key):
    return [e for e in x if isinstance(e,list) and e and e[0]==key]
def unq(s): return s[1:-1] if s.startswith('"') else s
