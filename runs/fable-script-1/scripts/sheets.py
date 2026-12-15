import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1])
by = collections.defaultdict(list)
for fp in b.GetFootprints():
    extra = {}
    for f in fp.GetFields():
        n = f.GetName()
        if n not in ('Reference', 'Value', 'Footprint', 'Datasheet', 'MPN', 'Description') and f.GetText():
            extra[n] = f.GetText()[:80]
    by[fp.GetSheetname()].append((fp.GetReference(), fp.GetValue(), extra))
for s, l in by.items():
    print('==', s)
    for x in sorted(l): print('  ', x)
