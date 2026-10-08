import pathlib, shlex, subprocess
root=pathlib.Path('/home/cristi/tmp-opencode/metal-resume')
build=root/'build'; source=root/'metal-latest-mslc'; out=root/'latest-source-tools/reflection'
lines=subprocess.check_output(['ninja','-C',str(build),'-t','commands','Metal'],text=True).splitlines()
line=next(x for x in lines if ' -c ' in x and '/MTLMSLReflection.mm' in x)
args=shlex.split(line); clean=[]; i=0
while i<len(args):
 a=args[i]
 if a in ('-o','-c','-MT','-MF'): i+=2; continue
 if a in ('-MD','-MMD'): i+=1; continue
 a=a.replace(str(root/'darling/src/external/metal'),str(source))
 clean.append(a); i+=1
subprocess.run(clean+['-c',str(out.with_suffix('.mm')),'-o',str(out.with_suffix('.o'))],cwd=build,check=True)
link=next(x for x in lines if ' -o src/external/metal/Metal ' in x)
maps=[x for x in shlex.split(link) if '-dylib_file,' in x]
subprocess.run(['/usr/bin/clang','-target','aarch64-apple-darwin20','-nostdlib','-fuse-ld='+str(build/'host-tools-build/ld64/aarch64-apple-darwin20-ld'),'-Wl,-Z','-Wl,-sdk_version,11.0','-Wl,-platform_version,macos,11.0,11.0',*maps,'-o',str(out),str(out.with_suffix('.o')),str(root/'latest-source-build/Metal'),'src/external/foundation/Foundation','src/external/objc4/runtime/libobjc.A.dylib','src/external/libsystem/libSystem.B.dylib','src/external/libcxx/libc++.1.dylib'],cwd=build,check=True)
