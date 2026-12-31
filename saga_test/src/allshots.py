import shots; REG=dict(shots.REG)
for m in('shots2','shots3','shots4','shots5','shots6','shots7'):
    try: M=__import__(m); REG.update(M.REG)
    except ModuleNotFoundError as e:
        if m not in str(e): raise
