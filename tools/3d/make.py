import sys,roster,subprocess
L=sys.argv[1:] or list(roster.R)
for n in L:roster.R[n]().save()
subprocess.run(['node','pack.mjs']+L)
