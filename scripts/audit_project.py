"""Inventory tracked Python, static/lazy/dynamic imports, routes and dependency cycles."""
import argparse
import ast
import json
import subprocess
from collections import defaultdict
from pathlib import Path


def module_graph(root):
    root=Path(root)
    names=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=root,text=True).splitlines()
    modules={Path(p).with_suffix('').as_posix().replace('/','.'):(Path(p),ast.parse((root/p).read_text(encoding='utf-8-sig')))
        for p in names if p.endswith('.py') and (root/p).is_file()}
    edges=defaultdict(set);inventory=[]
    for name,(path,tree) in modules.items():
        imports=[];dynamic=[];routes=[];models=set()
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):imports.extend(a.name for a in node.names)
            elif isinstance(node,ast.ImportFrom):
                base=name.rsplit('.',node.level)[0] if node.level else ''
                target='.'.join(x for x in (base,node.module or '') if x)
                imports.append(target);imports.extend(target+'.'+a.name for a in node.names if a.name!='*')
            elif isinstance(node,ast.Call):
                if isinstance(node.func,ast.Name) and node.func.id=='__import__' and node.args and isinstance(node.args[0],ast.Constant):dynamic.append(node.args[0].value)
                if isinstance(node.func,ast.Attribute) and node.func.attr in ('get','post','put','delete','patch') and isinstance(node.func.value,ast.Name) and node.func.value.id=='app' and node.args and isinstance(node.args[0],ast.Constant):routes.append([node.func.attr.upper(),node.args[0].value])
            elif isinstance(node,ast.Attribute) and isinstance(node.value,ast.Name) and node.value.id=='m':models.add(node.attr)
        for imported in imports+dynamic:
            if imported in modules:edges[name].add(imported)
        inventory.append(dict(path=path.as_posix(),lines=len((root/path).read_text(encoding='utf-8-sig').splitlines()),
            docstring=ast.get_docstring(tree),imports=sorted(set(imports)),dynamic_imports=dynamic,models=sorted(models),routes=routes,
            functions=[dict(name=n.name,line=n.lineno,lines=n.end_lineno-n.lineno+1) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]))
    index=0;indices={};low={};stack=[];active=set();cycles=[]
    def visit(v):
        nonlocal index
        indices[v]=low[v]=index;index+=1;stack.append(v);active.add(v)
        for w in edges[v]:
            if w not in indices:visit(w);low[v]=min(low[v],low[w])
            elif w in active:low[v]=min(low[v],indices[w])
        if low[v]==indices[v]:
            part=[]
            while True:
                w=stack.pop();active.remove(w);part.append(w)
                if w==v:break
            if len(part)>1:cycles.append(sorted(part))
    for name in modules:
        if name not in indices:visit(name)
    return dict(modules=inventory,edges={k:sorted(v) for k,v in edges.items()},cycles=cycles)


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=module_graph(a.root);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
    print(json.dumps(dict(modules=len(result['modules']),cycles=result['cycles'])))


if __name__=='__main__':main()
