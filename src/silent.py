"""Stand-ins for the texts of v0.36's own Vortex (three files with sentences of the DS version). Its rooms still take their places in the ROM, but no way leads
there (tests/t_doors.py); the DS's own rooms stand in their stead. So nobody reads these."""
class Texts(dict):
    def __missing__(s,k):return ['...']
scenes=lines=Texts()
questions=[[k,'?',['a','b','c','d'],0] for k in range(35)]
