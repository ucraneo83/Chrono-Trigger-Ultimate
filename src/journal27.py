from core20 import text,Path
items=('Golden Sand','Golden Hammer','Prismastone','Saintstone','Reptmark','Waystone','Godwood','Steel Ingot','Sturdy Vines','Hearty Lunch','Rusted Blade','Lumicite Shard','Sweet Banana')
steps=[
 ('Golden Hammer','Find the Golden Sand.'),
 ('Golden Hammer','Feed the sapling.'),
 ('Golden Hammer','Defeat Goldhammer.'),
 ('Golden Hammer','Return the hammer.'),
 ('Mount Emerald','Defeat Nu Guardian.'),
 ('Mount Emerald','Defeat Jadewing.'),
 ('Mount Emerald','Defeat Hercules Beetle.'),
 ('Mount Emerald','Take the Prismastone.'),
 ('Mount Emerald','Visit the sick child.'),
 ('The sanctuary','Find the Reptmark.'),
 ('The sanctuary','Set the stone in place.'),
 ('The sanctuary','Recover it in 600 AD.'),
 ('The sanctuary','Unite the two stones.'),
 ('The sanctuary','Show the Saintstone.'),
 ('The lonely Nu','Gather Sturdy Vines.'),
 ('The lonely Nu','Hang the vines.'),
 ('The lonely Nu','Face Nu Master.'),
 ('The lonely Nu','Return for Nova Armor.'),
 ('Bridge repairs','Find a Steel Ingot.'),
 ('Bridge repairs','Gather Godwood.'),
 ('Bridge repairs','Hand in the materials.'),
 ('Bridge repairs','Collect the Haste Helm.'),
 ('Tower of the Ancients','Defeat the Bone Knight.'),
 ('Tower of the Ancients','Defeat the two guards.'),
 ('Tower of the Ancients','Get the Champion Badge.'),
 ('Restoring the blade','Defeat Wonder Rock.'),
 ('The Waystone','Charge the Saintstone.'),
 ('The Waystone','Return to the summit.'),
 ('The hungry Nu','Find a Sweet Banana.'),
 ('The hungry Nu','Give the Nu his meal.'),
 ('Primeval Fortress','Defeat the Twin Snake.'),
 ('Primeval Fortress','Collect Judgment.'),
 ('Primeval Fortress','Defeat the Chrysosaur.'),
 ('Primeval Fortress','Defeat the two guards.'),
 ('Primeval Fortress','Get the Valor Crest.'),
 ('Primeval Fortress','Get the Element Aegis.'),
 ('Lost Sanctum','All errands complete!'),
 ('Bridge repairs','Feed the builder.'),
 ('Restoring the blade','Exchange for Icewyrm.')]
from guards20 import guards
steps.extend([(steps[goal][0],'Defeat '+foe+'.') for (_,_,_,goal,_),foe in zip(guards,['3 Pterranyx','3 Exiles','3 Jackpots','tower patrol'])])
def held(k):
 if 39<=k<43:return held(guards[k-39][3])
 if k>=39:return []
 return [i for i,y in enumerate((
 k==1,k==3,k in (8,9,10,12),13<=k<=26 or k in (37,38),10<=k<=12,
 28<=k<=36,k==20,k in (19,20),k==15,k==37,k in (24,25,38),k==38,k==29)) if y]
def encode(rows):
 assert len(rows)<=10
 page=bytearray(256)
 for i,row in enumerate(rows):
  assert len(row)<=24,row
  page[24*i:24*i+len(row)]=text(row)
 return page
def build_pages():
 pages=bytearray();masks=bytearray()
 for k,(title,goal) in enumerate(steps):
  bag=held(k)
  itemsrows=[items[n].ljust(21)+'1' for n in bag] or ['None']
  page=[title,'',goal,'','Quest items','']+itemsrows
  pages+=encode(page)
  masks+=sum(1<<n for n in bag).to_bytes(2,'little')
 for k,goal in enumerate(['Defeat Kingfrog.','Defeat Dire Rat.','Defeat Black Bat.','Claim the Dragon Tear.','Travel to 600 AD.','Defeat Pink Imp.','Defeat Slate Imp.','Defeat Ogan Chief.','Claim the MegaElixir.']):
  pages+=encode(['Millennia Wood','',goal,'','Quest items','','None'])
 pages+=encode(['The Time Egg','','Visit Ioka after you','find the Time Egg.'])
 Path('journal27.bin').write_bytes(pages)
 Path('masks20.bin').write_bytes(masks)
if __name__=='__main__':build_pages()


