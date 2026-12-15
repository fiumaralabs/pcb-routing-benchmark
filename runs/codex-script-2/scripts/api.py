import pcbnew
print([x for x in dir(pcbnew) if any(s in x.lower() for s in ('specctra','dsn','ses'))])
print([x for x in dir(pcbnew.ZONE) if 'Layer' in x or 'Connect' in x or 'Therm' in x])
