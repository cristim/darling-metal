import json, pathlib, shlex, subprocess, sys
root=pathlib.Path('/home/cristi/tmp-opencode/metal-resume')
build=root/'build'; donor=root/'darling/src/external/metal'
source=root/'metal-latest-mslc'; out=root/'latest-source-build'
out.mkdir(exist_ok=True); (out/'objects').mkdir(exist_ok=True)
def head(path): return subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
def clean(path):
    if subprocess.check_output(['git','-C',str(path),'status','--porcelain','--untracked-files=all'],text=True).strip(): raise RuntimeError('dirty committed source: '+str(path))
for repo in [source,source/'deps/mslc',source/'deps/indium']: clean(repo)
if head(source)!='a3f12e0a7d749523a96793c423c6a3b8c7c92fee': raise RuntimeError('wrong Metal source pin')
if head(source/'deps/mslc')!='c7452343277543e31533d57e4209d9903a97b45f': raise RuntimeError('wrong compiler pin')
if head(source/'deps/indium')!='541f353fa335373ee06f022826673053919260b1': raise RuntimeError('wrong Indium pin')
lines=subprocess.check_output(['ninja','-C',str(build),'-t','commands','Metal'],text=True).splitlines()
def tokens(line):
    args=shlex.split(line)
    if '&&' in args: args=args[args.index('&&')+1:]
    if '&&' in args: args=args[:args.index('&&')]
    if not args or pathlib.Path(args[0]).name not in ['clang','clang++']: return []
    return args

def validate_arch(args):
    if '-arch' in args and args[args.index('-arch')+1]!='arm64': raise RuntimeError('wrong architecture')
    if '-target' in args and not args[args.index('-target')+1].startswith('aarch64-apple-darwin'): raise RuntimeError('wrong target')

def mapped(arg):
    for part in ['src/Metal','include','private-include','deps/mslc']:
        arg=arg.replace(str(donor/part),str(source/part))
    return arg
objects={}; mslc_template=None; basenames=set(); counts={'Metal':0,'mslc':0}
for line in lines:
    args=tokens(line)
    if '-c' not in args: continue
    original=args[args.index('-c')+1]
    if not original.startswith(str(donor/'src/Metal')) and not original.startswith(str(donor/'deps/mslc/src')): continue
    validate_arch(args)
    oldobj=args[args.index('-o')+1]
    base=pathlib.Path(oldobj).name
    if base in basenames: raise RuntimeError('duplicate object basename')
    basenames.add(base)
    counts['mslc' if '/deps/mslc/' in original else 'Metal']+=1
    if '/deps/mslc/' in original and original.endswith('/lexer.cpp'): mslc_template=args
    cleaned=[]; i=0
    while i<len(args):
        if args[i] in ['-o','-c','-MT','-MF']: i+=2; continue
        if args[i] in ['-MD','-MMD']: i+=1; continue
        cleaned.append(mapped(args[i])); i+=1
    obj=out/'objects'/pathlib.Path(oldobj).name
    subprocess.run(cleaned+['-c',mapped(original),'-o',str(obj)],cwd=build,check=True)
    objects[oldobj]=str(obj)
if counts != {'Metal':37,'mslc':6}: raise RuntimeError('unexpected donor source counts: '+str(counts))
if mslc_template is None: raise RuntimeError('missing donor mslc compile command')
cleaned=[]; i=0
while i<len(mslc_template):
    if mslc_template[i] in ['-o','-c','-MT','-MF']: i+=2; continue
    if mslc_template[i] in ['-MD','-MMD']: i+=1; continue
    cleaned.append(mapped(mslc_template[i])); i+=1
extra=out/'objects/preprocessor.cpp.o'
subprocess.run(cleaned+['-c',str(source/'deps/mslc/src/preprocessor.cpp'),'-o',str(extra)],cwd=build,check=True)
for name in ['libmslc.dylib','Metal']:
    line=next(l for l in lines if ' -o src/external/metal/'+name+' ' in l)
    args=tokens(line); result=[]; i=0
    if not args: raise RuntimeError('unsupported donor linker')
    validate_arch(args)
    while i<len(args):
        a=args[i]
        if a=='-o': result+=['-o',str(out/name)]; i+=2; continue
        if a in objects: a=objects[a]
        if name=='Metal':
            a=a.replace(str(build/'src/external/metal/libmslc.dylib'),str(out/'libmslc.dylib'))
            a=a.replace('src/external/metal/libmslc.dylib',str(out/'libmslc.dylib'))
        result.append(a); i+=1
    if name=='libmslc.dylib': result.append(str(extra))
    if name=='Metal' and str(out/'libmslc.dylib') not in result: raise RuntimeError('Metal does not link matching mslc')
    subprocess.run(result,cwd=build,check=True)
print(json.dumps({'metal_objects':counts['Metal'],'mslc_units':counts['mslc']+1,'metal_source':head(source),'compiler_source':head(source/'deps/mslc'),'output':str(out)}))
