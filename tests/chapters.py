"""The steps of the playthrough in story order (story.py runs them). Rooms, exits and objects as in docs/ROUTE.md and the scripts."""
from story import step
from play import Stuck
@step
def title(s):
    """power on, the opening film, the title, New Game, the name"""
    e=s.e
    for i in range(3):e.run(60);s.photo()
    e.tap('START',wait=60)
    for i in range(12):e.run(60);s.photo()
    e.tap('START',wait=120);s.photo();e.tap('A',wait=120);s.photo();e.tap('A',wait=150);s.photo();e.tap('START',wait=60);e.tap('START',wait=60);s.photo()
@step
def wake(s):
    """the balloons, Mother at the window, out of bed (story 03)"""
    for i in range(14):s.e.run(60);s.photo()
    s.enter();s.settle();s.need(3,room=2)
@step
def downstairs(s):
    """Mother in the kitchen, out of the house"""
    s.leave(0);s.settle();s.leave(0)
@step
def millennium(s):
    """over the map to the Millennial Fair"""
    s.photo();s.visit(26,14);s.settle();s.photo();s.leave(1);s.settle();s.photo()
@step
def marle(s):
    """the bump into Marle by the bell (06), her pendant, together over the fair (08)"""
    s.bump(3);s.need(6);s.talk(3);s.talk(15,until=lambda:s.flag(0x54,0x20));s.talk(3);s.need(8)
@step
def show(s):
    """round the stands with Marle until Lucca's show is ready, then to the machine (0A)"""
    s.leave(0);s.settle();s.talk(17);s.leave(1);s.settle()
    if s.until_scene(lambda p,i:i==1,'to the stairs'):s.e.run(2400);s.settle();s.photo();s.leave(1)      # Marle chooses candy: wait for her
    s.settle();s.photo()
    if s.story()<10:s.talk(13)
    s.need(0x0a,8)
@step
def telepod(s):
    """Crono tries the machine, Marle too, the gate swallows her (0C)"""
    s.bump(12);s.photo()
    if s.story()<12:s.talk(14)
    s.need(0x0c,8)
@step
def gate(s):
    """after her through the gate (0F: Guardia Forest, 600 A.D.)"""
    s.bump(11);s.photo()
@step
def canyon(s):
    """600 A.D.: the imps in Truce Canyon, down to the map and to the castle (0F)"""
    s.leave(0);s.settle();s.photo();s.leave(0);s.photo()
@step
def castle(s):
    """over the bridge way to Guardia Castle: the soldiers, the Queen (0F)"""
    s.visit(17,17);s.settle();s.leave(1);s.visit(17,12);s.settle();s.photo()
@step
def queen(s):
    """up the tower to the Queen, who is Marle, and vanishes (10); Lucca comes (12)"""
    s.settle();s.leave(3);s.leave(0);s.leave(1);s.leave(2);s.settle();s.photo()
    s.talk(9);s.walk(lambda p,i:(p[0]>>8,p[1]>>8)==(42,47),what='to the Queen');s.settle();s.talk(20,until=lambda:s.story()==0x10);s.settle();s.photo()
    s.need(0x10)
@step
def lucca(s):
    """down again: the Queen is gone, Lucca comes (12)"""
    s.settle();s.leave(0);s.leave(3);s.leave(4);s.leave(5);s.settle()
    s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(37,14),'down the stairs');s.photo();s.need(0x12)
@step
def cathedral(s):
    """west over the map to the cathedral, the hairpin, the nagas, Frog (15)"""
    s.leave(0);s.visit(17,15);s.leave(0);s.visit(12,17);s.settle();s.photo();s.talk(15,until=lambda:s.story()==0x15);s.photo();s.need(0x15,0x81)
@step
def organ(s):
    """the organ opens the hidden door; into the fiends' lair"""
    s.press(2,9,'UP');s.photo();s.leave(1);s.settle();s.photo()
@step
def lair(s):
    """through the lair to the chancellor's room"""
    s.leave(5);s.settle();s.photo()
@step
def lair2(s):
    """the second hall to the last door"""
    s.press(34,19,'UP',until=lambda:s.flag(0x1ff,2));s.settle();s.photo()          # a skull opens the way to the organ
    s.press(16,20,'UP',until=lambda:s.flag(0x1ff,4));s.settle();s.photo();s.leave(1);s.settle();s.photo()
@step
def yakra(s):
    """the hall before the chancellor's room, the false chancellor, Yakra, the Queen is free (1B)"""
    s.leave(1);s.settle();s.photo()
@step
def queen_free(s):
    """Yakra beaten, the real Queen and the chancellor (1B), thanks in the castle (1C)"""
    s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(7,13),'to the chancellor');s.talk(12,until=lambda:s.story()>=0x1b);s.photo();s.need(0x1c,0x78)
@step
def marle_back(s):
    """up to the Queen's room, where Marle comes back (21)"""
    s.leave(3);s.leave(0);s.leave(1);s.leave(2);s.settle();s.photo()
    s.walk(lambda p,i:(p[0]>>8,p[1]>>8)==(42,47),what="to the Queen's room");s.settle();s.photo();s.need(0x21)
@step
def home(s):
    """out of the castle, up the canyon, through the gate to the fair of 1000 A.D. (27)"""
    s.leave(0);s.leave(3);s.leave(4);s.leave(5);s.settle();s.leave(0);s.visit(17,15);s.leave(0);s.visit(27,13);s.settle();s.leave(1);s.settle();s.photo()
@step
def trial(s):
    """Marle back to the castle of 1000 A.D., the arrest, the trial (2A, 2D)"""
    s.leave(0);s.settle();s.leave(0);s.settle();s.leave(0);s.photo();s.visit(17,17);s.settle();s.leave(2);s.visit(17,12);s.settle();s.photo()
@step
def jail(s):
    """into the cell"""
    s.settle();s.e.run(120);s.settle();s.photo()
@step
def execution(s):
    """he waits for the three days; the guillotine; Lucca comes to the rescue (2E)"""
    r=s.room()
    for i in range(80):
        s.e.run(180);s.settle()
        if s.story()!=0x2d or s.room()!=r:break
    s.photo();s.need(0x2e)
@step
def escape(s):
    """with Lucca over the prison to the warden's room"""
    s.leave(0);s.settle();s.photo();s.to(0x1d);s.settle();s.photo()
@step
def bridge(s):
    """the Dragon Tank on the bridge, down to the hall, Marle comes along (30)"""
    s.to(0x1c);s.settle();n=s.fights
    for x in (24,13,8):
        if s.fights==n:s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(x,9),'towards the Dragon Tank')
    s.photo();s.to(0x15);s.settle();s.photo()
    s.onto(31,53,0x30,'to the castle door')
    s.photo();s.need(0x30)
@step
def future(s):
    """through the forest, the soldiers behind them, into the gate: 2300 A.D."""
    s.to(0x14);s.settle();s.photo();s.talk(9,until=lambda:s.room()!=0x14);s.settle();s.photo()
@step
def arris(s):
    """out of Bangor Dome, over the map, through the ruined laboratory to Arris Dome (34)"""
    s.leave(0);s.photo();s.visit(16,23);s.settle();s.photo();s.to(0xd5);s.photo();s.to(0x1f2);s.photo();s.visit(28,22);s.settle();s.photo()
@step
def doan(s):
    """old Doan and his people (34); down into the storage (35)"""
    s.onto(55,9,0x34,'to Doan');s.photo();s.onto(48,14,0x35,'to the ladder');s.photo()
@step
def storage(s):
    """the Guardian, the spoiled food, the dead man's note (36)"""
    s.to(0xd8);s.settle();s.photo();s.to(0x158);s.settle();s.photo()
@step
def rat(s):
    """the note that names the rat; the rat on the catwalk tells how the doors open"""
    s.talk(8,until=lambda:s.flag(0xec,0x10));s.photo();s.to(0xdd);s.settle();s.photo()
    b=s.e.save()
    for t in range(12):                                                           # a player tries again and again, too: out of the room and in, he waits a little longer each time
        s.e.load(b);s.e.run(7*t)
        if s.chase(12,lambda:s.flag(0xec,0x40)):break
    s.photo();print('rat caught at try',t+1,s.flag(0xec,0x40))
    if not s.flag(0xec,0x40):s.stop('the rat gets away')
@step
def guardian(s):
    """the doors open with L, R and A"""
    s.to(0xd8);s.settle();s.lock(41,37,0xa4,0x40);s.photo()
@step
def lavos1999(s):
    """the information centre, the recording of 1999 (36)"""
    s.to(0xda);s.settle();s.onto(56,42,0x36,'to the big console');s.settle();s.photo()
@step
def seeds(s):
    """back to Doan with the seeds and the news (37), over the map to Site 32"""
    s.to(0xd6);s.settle();s.photo();s.onto(49,11,0x37,'to Doan');s.photo();s.to(0x1f2);s.photo();s.visit(31,17);s.settle();s.photo()
@step
def site32(s):
    """through Site 32, Johnny and his gang, to the other side and to Proto Dome"""
    s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(43,8),'to the jetbike');s.press(43,6,'UP');s.photo()
@step
def race(s):
    """the race against Johnny, on the other side to Proto Dome"""
    s.go(43,6);s.e.run(6,'UP');s.e.run(4,'A')
    for i in range(120):
        s.e.run(60)
        if i%6==5:s.photo()
        if i>10 and s.e.room()==0xdf:break
    s.settle();s.photo();s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(48,9),'to the highway');s.settle();s.photo();s.to(0xe1);s.settle();s.photo();s.to(0x1f2);s.photo();s.visit(56,25);s.settle();s.photo()
@step
def robo(s):
    """Proto Dome: Lucca mends the robot, he gets his name (3C)"""
    s.talk(4,until=lambda:s.story()>=0x3c);s.photo();s.need(0x3c)
@step
def factory(s):
    """north to the factory with Robo and Lucca"""
    s.settle();s.leave(0);s.photo();s.visit(57,18);s.settle();s.photo()
@step
def lifts(s):
    """the scanner, the lift down, the lift further down to the generator"""
    s.talk(8,until=lambda:s.flag(0x58,4));s.settle();s.photo()
    s.press(4,6,'UP',until=lambda:s.room()!=0xe4);s.settle();s.photo()
@step
def generator(s):
    """two lifts down to the emergency generator, the alarm, the flight, Robo's brothers (40, 42), back to the dome (45)"""
    s.walk(lambda p,i:(p[0]>>8,p[1]>>8) in ((28,7),(29,7)),what='to the robots');s.settle();s.photo()
    s.talk(12,until=lambda:s.flag(0x5c,0x20));s.settle();s.photo();s.leave(0);s.settle();s.photo()                  # the hatch down to the middle hall
    s.talk(17,until=lambda:s.flag(0x58,1));s.settle();s.photo();s.leave(1);s.settle();s.photo()                      # Robo opens the doors there; down to the generator hall
@step
def power(s):
    """the password X A B Y, the emergency generator (story 3F in memory), the alarm, the flight, Robo's brothers"""
    s.go(44,21);s.e.run(8,'UP');s.e.run(4,'A')
    for i in range(400):                                                          # the panel asks for the password in a text; then one button after the other
        s.e.run(4)
        if s.w[0x126]:break
    s.look();s.e.tap('A',wait=40);s.photo()
    for k in ('X','A','B','Y'):s.e.run(6,k);s.e.run(34)
    s.e.run(60);s.photo()
    if not s.flag(0x1d0,1):s.stop('the password does not open')
    s.settle();s.press(51,9,'UP',until=lambda:s.story()==0x3f);s.settle();s.photo()
@step
def brothers(s):
    """the flight from the factory, Robo and his brothers (40, 42)"""
    n0=s.fights
    s.leave(0);s.settle();s.photo()
    for i in range(60):                                                           # his brothers strike back whoever comes near, until they turn on the party
        if s.story()>=0x40 or s.outside() or s.fights>n0:break
        try:s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(12,37),'to Robo')
        except Stuck:s.e.run(60)
    s.photo();s.settle();s.photo()
@step
def oldman(s):
    """the End of Time: Gaspar explains (49, 4A), Spekkio behind the door (4B-4D)"""
    s.settle();s.photo()
    for i in range(6):
        if s.story()>=0x49:break
        s.talk(28);s.photo()
    s.photo()
@step
def spekkio(s):
    """behind the door: Spekkio, three times round the room, magic (4C, 4D)"""
    for i in range(4):                                                            # they want to leave: the old man calls them back (4A)
        if s.story()>=0x4a:break
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(24,16),'to the gate')
    s.talk(28,until=lambda:s.story()>=0x4b);s.photo();s.leave(0);s.settle();s.photo()
    s.talk(10,until=lambda:s.story()>=0x4c);s.photo()
    for r in range(3):                                                            # along the walls, three times, starting at the door
        for x,y in ((5,13),(1,12),(5,3),(13,7),(9,15)):s.go(x,y)
        if r==2:s.go(5,13);break
        s.photo()
    s.pick=1;s.talk(10,until=lambda:s.story()>=0x4d);s.settle();s.pick=0;s.photo();s.need(0x4d)      # no test fight now: weapons do him nothing
@step
def medina(s):
    """back at the End of Time, into the light column to 1000 A.D.: the closet of the two imps in Medina (4E), out on the map"""
    s.leave(0);s.settle();s.photo();s.press(14,8,'LEFT');s.photo();s.need(0x4e,0x24)
    s.leave(0);s.photo()
@step
def melchior(s):
    """the old man's hut in the west, and on into the cave"""
    s.visit(43,31);s.settle();s.photo()
    s.pick=1
    for k in s.people():s.talk(k);s.photo()
    s.pick=0
    s.leave(0);s.visit(42,28);s.settle();s.photo()
@step
def heckran(s):
    """through the Heckran Cave to its master (51)"""
    s.leave(1)
    for k in (2,4,3,4):s.leave(k);s.settle();s.photo()                             # up and down between the two halves of the cave
    s.onto(52,31,0x51,'to the Heckran');s.photo()
@step
def whirlpool(s):
    """into the whirlpool behind him, under the sea to Truce, to the gate at the fair"""
    s.bump(3);s.photo()
@step
def middleages(s):
    """the gate at the fair to the End of Time, the light column to 600 A.D. (54)"""
    s.visit(27,17);s.settle();s.photo();s.leave(0);s.photo();s.visit(26,14);s.settle();s.leave(1);s.settle();s.photo()
    s.to(8);s.settle();s.photo();s.talk(25);s.photo();s.need(0x51,0x1d0)
    s.press(12,7,'LEFT');s.photo();s.need(0x54,0x71)
@step
def zenan(s):
    """down from the canyon to the soldiers at Zenan Bridge"""
    s.settle();s.leave(0);s.settle();s.leave(0);s.photo();s.visit(15,28);s.settle();s.photo()
    for k in s.people():
        if s.stands(k)[0]>48:s.talk(k);s.photo()
@step
def kitchen(s):
    """to the castle's kitchen for the soldiers' rations"""
    s.leave(0);s.visit(17,17);s.settle();s.leave(1);s.visit(17,12);s.settle();s.photo();s.leave(4);s.settle();s.photo()
    s.everybody()
@step
def rations(s):
    """the cook runs after them; the food to the bridge, over the bridge to Zombor (57, 5A)"""
    s.leave(0);s.settle();s.photo();s.leave(0);s.settle();s.photo();s.visit(17,15);s.settle();s.leave(0);s.photo();s.visit(15,28);s.settle();s.photo()
    s.talk(13,until=lambda:s.story()>=0x57);s.settle();s.photo();s.need(0x57)              # the commander takes the food; Ozzie on the bridge
    s.everybody()
@step
def zombor(s):
    """over the bridge, Ozzie's men, Zombor (5A), on to the south"""
    s.onto(8,9,0x5a,'over the bridge');s.settle();s.photo();s.leave(1);s.photo()
def bush(s):
    """behind the bush at the upper end of the Cursed Woods is the ladder to Frog's burrow; fights on the way"""
    for i in range(8):
        if s.room()!=0x8c:return
        if not s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(9,6),'into the bush') and s.room()==0x8c:s.bump(10,tries=4)
        s.settle()
    s.stop('no way into the burrow')
@step
def burrow(s):
    """Frog's burrow in the Cursed Woods; he does not want to come yet"""
    s.visit(15,47);s.settle();s.photo()
    bush(s)
    s.photo();s.everybody()
@step
def denadoro(s):
    """up the Denadoro Mountains to the two boys Masa and Mune (5D, 60)"""
    s.leave(0);s.settle();s.leave(0);s.photo();s.visit(26,36);s.settle();s.photo();s.to(0x8f);s.settle();s.photo()
@step
def masamune(s):
    """round over the peak, down to the ledge, a jump, the cave of the two boys Masa and Mune (60)"""
    for k in (1,1,1,0,0,1):s.leave(k);s.settle();s.photo()
    s.leave(3);s.settle();s.photo()
@step
def boys(s):
    """Masa and Mune, one after the other, then both as one; the broken blade (60); the wind takes them down"""
    s.onto(8,7,0x60,'to the blade');s.settle();s.photo()
@step
def tata(s):
    """through the houses of Porre: Tata gives them the Hero's Badge"""
    s.pick=1
    for x,y in ((25,51),(26,52),(21,53),(27,54),(25,55)):
        if s.visit(x,y)!=0:s.settle();s.photo();s.everybody()
        if not s.outside():s.leave(0);s.photo()
    s.pick=0
@step
def frog(s):
    """to Frog with the broken blade and the badge (69)"""
    s.visit(15,47);s.settle();s.photo()
    bush(s)
    s.settle();s.photo()
    for k in (4,10):                                                              # Frog; then what glints beside his bed: the other half of the blade
        if s.story()<0x69:s.talk(k,until=lambda:s.story()>=0x69);s.photo()
    s.settle();s.photo();s.need(0x69)
@step
def smith(s):
    """back to 1000 A.D.: Melchior can mend the blade, but not without Dreamstone (6C)"""
    s.leave(0);s.settle();s.leave(0);s.photo();s.visit(27,13);s.settle();s.leave(1);s.settle();s.photo()
    s.talk(11);s.photo();s.need(0x69,0x1d0);s.press(14,8,'LEFT');s.settle();s.photo();s.leave(0);s.visit(43,31);s.settle()
    s.talk(8,until=lambda:s.story()>=0x6c);s.settle();s.photo();s.need(0x6c)
@step
def prehistory(s):
    """the closet in Medina, the light column to 65,000,000 B.C., Ayla (6F)"""
    s.leave(0);s.visit(57,23);s.settle();s.photo();s.talk(13);s.photo();s.need(0x6c,0x1d0);s.press(12,12,'LEFT');s.settle();s.photo()
@step
def ioka(s):
    """down the Mystic Mountains to Ioka village, the feast at Ayla's tent (72)"""
    s.to(0x1f3);s.photo();s.visit(30,31);s.settle();s.photo();s.talk(6);s.photo()
@step
def feast(s):
    """the feast at Ioka: a drinking match with Ayla for the red stone (72); the thieves in the night (75)"""
    for r in range(8):
        if s.story()>=0x72 or s.room()!=0x118:break
        s.nudge=True
        for k in (3,5):s.talk(k);s.photo()                                        # Marle and Lucca first, every time
        s.nudge=False;s.reach(6);s.e.run(3,s.towards(6,0x260));s.e.tap('A',wait=5);n=free=0
        while free<12 and s.room()==0x118:                                        # who drinks faster: A again and again, until the controls are back
            if s.window():s.look();s.e.tap('A',wait=8);free=0
            else:
                s.e.run(2,*([] if s.control() else ['A']));s.e.run(2);n+=1;free=free+1 if s.control() else 0
                if n%200==0:s.photo()
                if n>6000:s.stop('the drinking match does not end')
    s.settle();s.photo()
@step
def thieves(s):
    """Ayla comes along (78); after the footprints into the Forest Maze (7B)"""
    for i in range(20):
        if s.reach(6):break
        s.settle()
    for i in range(200):                                                          # she snores without end: again and again, quickly
        if s.w[0x10210] or s.story()>=0x78:break
        s.e.run(4,'A',s.towards(6,0x260) or 'UP');s.e.run(4)
    for i in range(12):                                                           # her last snore, then she wakes
        if s.story()>=0x78 or not s.control() and not s.window():break
        s.settle();s.e.run(20)
    s.settle();s.photo();s.need(0x78);s.leave(0);s.photo();s.visit(33,45);s.settle();s.photo()
@step
def maze(s):
    """through the Forest Maze (7B) to the Reptite Lair"""
    s.leave(1);s.photo();s.need(0x7b);s.visit(33,52);s.settle();s.photo()
@step
def lairdoor(s):
    """into the Reptite Lair"""
    s.leave(1);s.settle();s.photo()
def down(s,holes):
    """down through the first of the holes that can be reached"""
    r=s.room()
    for k in holes:
        if s.stands(k)[0]>63:continue
        s.until+=4000
        for t in range(3):
            try:s.talk(k,tries=12,until=lambda:s.room()!=r)
            except Stuck as no:print('   ',no);break
            s.settle()
            if s.room()!=r:s.photo();return
    s.stop('no hole leads down')
@step
def holes(s):
    """down through the reptites' holes, three floors, to Azala and Nizbel (7C)"""
    down(s,(14,15,16,17,18));down(s,(20,21,22,23,24));down(s,(21,22,23,24))
    s.leave(0);s.settle();s.photo();s.leave(1);s.settle();s.photo()
@step
def nizbel(s):
    """Azala and Nizbel (7C), the Gate Key is back; Ayla gives them the Dreamstone at her tent (7D)"""
    s.onto(54,14,0x7c,'to Azala');s.settle();s.photo()
@step
def backhome(s):
    """up the Mystic Mountains to the gate (7E), to Medina"""
    s.leave(0);s.visit(24,44);s.settle();s.photo();s.to(0x110);s.settle();s.photo();s.bump(10);s.photo()
    for i in range(100):                                                          # the jump into the gate
        if s.room()!=0x110:break
        s.e.run(10)
    s.e.run(400);s.enter();s.settle();s.press(14,8,'LEFT');s.settle()
    s.photo();s.need(0x7e,0x24)
@step
def reforge(s):
    """Melchior forges the Masamune anew (81)"""
    s.leave(0);s.visit(43,31);s.settle();s.photo()
    if s.story()<0x81:s.talk(8,until=lambda:s.story()>=0x81)
    for i in range(5):                                                            # downstairs he works at the forge; then up again to him
        if s.story()>=0x81:break
        s.leave(1);s.settle();s.photo();s.everybody()
        if s.story()<0x81 and s.room()==0x29:s.leave(0);s.settle();s.photo()
        if s.story()<0x81 and s.stands(8)[0]<64 and not s.w[0x1110]&0x80:s.talk(8,until=lambda:s.story()>=0x81)
    s.settle();s.photo();s.need(0x81)
@step
def cyrus(s):
    """the Masamune to Frog; his memory of Cyrus and Magus (84)"""
    s.leave(0);s.visit(57,23);s.settle();s.talk(13);s.need(0x81,0x1d0);s.press(12,7,'LEFT');s.settle();s.photo()
    s.leave(0);s.settle();s.leave(0);s.visit(15,47);s.settle()
    bush(s)
    s.settle();s.photo()
@step
def glenn(s):
    """Frog and the Masamune: ten years ago, Cyrus and Magus (84)"""
    s.settle();s.photo()
    for i in range(3):
        if s.story()>=0x84:break
        s.talk(4,until=lambda:s.story()>=0x84);s.photo()
    s.settle();s.photo();s.need(0x84)
@step
def cave(s):
    """to the Magic Cave: Frog opens the rock (87)"""
    s.leave(0);s.settle();s.leave(0);s.visit(33,42);s.settle();s.photo()
@step
def magus(s):
    """through the Magic Cave to Magus's castle"""
    s.leave(0);s.photo();s.visit(42,29);s.settle();s.photo()
@step
def castledoor(s):
    """the bats before the castle (88), into the hall"""
    s.onto(8,31,0x88,'to the gate');s.settle();s.photo();s.leave(1);s.settle();s.photo()
@step
def slash(s):
    """the left wing: the children and their masters, Slash"""
    s.leave(1);s.settle();s.photo();s.to(0xa9);s.settle();s.photo()
    for i in range(6):
        if s.flag(0xa3,4):break
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(8,36),'to Slash');s.settle();s.photo()
    print('a3 %02X'%s.w[0x100a3])
@step
def flea(s):
    """the right wing: Flea"""
    s.to(0xa6);s.settle();s.photo();s.to(0xad);s.settle();s.photo();print('a3 %02X'%s.w[0x100a3])
@step
def ozzie(s):
    """back in the hall: Ozzie and his hundred monsters"""
    s.to(0xa6);s.settle();s.photo()
    for i in range(6):
        if s.flag(0xa3,2):break
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(11,9),'to the middle of the hall');s.settle();s.photo()
    print('a3 %02X'%s.w[0x100a3])
@step
def slash2(s):
    """the left wing again: the child in the middle, the masks fall; Slash"""
    s.leave(1);s.settle();s.photo();s.to(0xa9);s.settle();s.photo()
    for i in range(4):
        if s.flag(0xa3,4):break
        s.talk(9 if s.stands(9)[0]<64 and s.w[0x1a81+18]&1 else 11);s.settle();s.photo()
    print('a3 %02X'%s.w[0x100a3])
@step
def flea2(s):
    """the right wing again: Flea"""
    s.to(0xa6);s.settle();s.photo();s.leave(2);s.settle();s.to(0xad);s.settle();s.photo()
    for i in range(4):
        if s.flag(0xa3,8):break
        s.talk(11);s.settle();s.photo()
    print('a3 %02X'%s.w[0x100a3])
@step
def upstairs(s):
    """the light in the middle of the hall leads up into the castle"""
    s.to(0xa6);s.settle();s.photo()
    for i in range(6):
        if s.room()!=0xa6:break
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(11,9),'to the light');s.e.run(60)
        for j in range(60):
            if s.room()!=0xa6:s.enter_wait();break
            s.e.run(10)
    s.settle();s.photo()
@step
def stairs(s):
    """up the long carpet, a fight at every landing; Ozzie runs on"""
    for i in range(14):
        if s.flag(0xac,2):break
        if not s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(39,8),'up the carpet'):s.bump(10)
        s.settle()
    s.photo();s.leave(0);s.settle();s.photo()
@step
def belts(s):
    """Ozzie's belts under the swinging axes: he turns them on, turns them round, runs away"""
    s.leave(1);s.settle();s.photo()
@step
def ramparts(s):
    """outside along the wall, up through the towers to Ozzie's last hiding place"""
    s.until+=80000;s.never[0xa8]={(x+i,y+j) for x,y in ((0x32,10),(0x33,16),(0x39,15),(0x39,12),(0x3c,11),(0x3a,8)) for i in(0,1) for j in(0,1)}        # hidden trapdoors, two cells wide
    s.to(0xae);s.settle();s.photo()
@step
def ozzie3(s):
    """Ozzie behind his ice: the four chains (89)"""
    s.first='other';s.until+=80000;s.talk(10,until=lambda:s.story()>=0x89);s.settle();s.first='attack';s.photo();s.need(0x89)
@step
def descent(s):
    """the light on the left, the long stairs down to Magus"""
    for t in range(4):                                                            # the light on the stairs leads up again: whoever steps into it goes down once more
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(50,52),'to the light');s.e.run(60)
        for j in range(60):
            if s.room()!=0xae:s.enter_wait();break
            s.e.run(10)
        s.settle();s.photo()
        try:s.to(0xac);break
        except Stuck:
            if s.room()!=0xae or t==3:raise
            s.go(50,55)
    s.settle();s.photo()
@step
def darkmage(s):
    """the summoning of Lavos: Magus (8A)"""
    s.until+=90000
    for i in range(3):
        if not s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(7,14),'to Magus'):break
        s.settle();s.photo()
    s.talk(9,until=lambda:s.story()>=0x8a);s.settle();s.photo()
@step
def laruba(s):
    """the burnt village in the north; Ayla (8E)"""
    s.leave(0);s.photo();s.visit(26,20);s.settle();s.photo()
    s.everybody()
@step
def dactyls(s):
    """up to the Dactyls' nest; Ayla and Kino (90), the flight (93)"""
    s.leave(0);s.photo();s.visit(32,16);s.settle();s.to(0x127);s.settle();s.photo()
@step
def flight(s):
    """Ayla calls the Dactyls (90, 93); over the map"""
    for i in range(4):
        if s.outside() or s.story()>=0x93:break
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(6,10),'to Ayla');s.settle()
    s.photo()
@step
def tyranno(s):
    """on the Dactyls to the Tyranno Lair"""
    s.fly(53,36);s.photo()
    if s.outside():s.visit(53,35)
    s.settle();s.photo()
@step
def kino(s):
    """by the right jaw into the lair, to Kino's cell (96, 97)"""
    s.leave(1);s.settle();s.photo();s.to(0x12e);s.settle();s.photo()
    s.onto(54,22,0x96,'to the guards');s.settle();s.photo()
    for i in range(3):
        if s.story()>=0x97:break
        s.talk(9,until=lambda:s.story()>=0x97)
    s.settle();s.photo();s.need(0x97)
@step
def leftjaw(s):
    """back with Kino (98); he opens the left jaw"""
    s.leave(8);s.settle();s.photo();s.leave(0);s.settle();s.photo();s.leave(2);s.settle();s.photo()
@step
def skullright(s):
    """down through the lair to the hall of switches, its right half: the skull that opens the middle door"""
    s.until+=60000
    for k in (0,0,0,5,6):s.leave(k);s.settle()
    s.photo();s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(30,23),'onto the switch');s.settle();s.photo()
    s.press(29,7,'UP',until=lambda:s.flag(0xed,0x80));s.photo()
    if not s.flag(0xed,0x80):s.stop('the skull does not answer')
@step
def skullleft(s):
    """through the middle door to the left half: the skull that opens the last door"""
    s.until+=60000
    for k in (1,5,0,7,9):s.leave(k);s.settle()
    s.photo();s.press(11,19,'UP');s.photo();s.press(11,7,'UP',until=lambda:s.flag(0xed,0x40));s.photo()
    if not s.flag(0xed,0x40):s.stop('the skull does not answer')
@step
def lastdoor(s):
    """the last door, Nizbel's return, up to Azala's throne"""
    s.until+=60000
    for k in (0,8):s.leave(k);s.settle()
    s.photo();s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(49,16),'to the gate');s.settle();s.photo();s.leave(1);s.settle();s.photo()
@step
def azala(s):
    """Azala and the Black Tyranno (99), Lavos falls"""
    s.until+=90000;s.first='other'
    s.bump(17);s.settle();s.first='attack';s.settle();s.photo()
@step
def crater(s):
    """the crater where the Tyranno Lair stood, the gate in it (9F: 12,000 B.C.)"""
    s.visit(53,40);s.settle();s.photo();s.talk(9);s.settle();s.photo()
@step
def skyway(s):
    """out into the snow of 12,000 B.C., to the skyway"""
    s.bump(9);s.settle();s.photo()
    s.visit(54,43);s.settle();s.photo();s.bump(8);s.settle();s.photo()
@step
def enhasa(s):
    """Zeal: Enhasa, the city of dreams"""
    s.leave(0);s.photo();s.visit(57,41);s.settle();s.photo();s.pick=1;s.everybody();s.pick=0
@step
def skyway2(s):
    """down by the second skyway, over the snow, up by the third to Kajar and the palace"""
    if not s.outside():s.leave(0)
    s.photo();s.visit(58,37);s.settle();s.bump(8);s.settle();s.photo()
@step
def kajar(s):
    """over the snow to the third skyway, up to Kajar"""
    s.leave(0);s.photo();s.visit(62,12);s.settle();s.bump(8);s.settle();s.photo();s.leave(0);s.photo();s.visit(42,31);s.settle();s.photo()
    s.pick=1;s.everybody();s.pick=0
@step
def palace(s):
    """into the palace of Zeal"""
    if not s.outside():s.leave(0)
    s.visit(45,31);s.settle();s.photo()
    s.bump(11);s.settle();s.leave(1);s.photo()
    s.visit(51,28);s.settle();s.bump(9);s.settle();s.leave(2);s.photo();s.visit(50,25);s.settle();s.photo()
@step
def schala(s):
    """Schala and Janus in her room"""
    s.never[0x191]={(x,y) for x in range(19,24) for y in (22,23,24)}                    # three guards stand across the red carpet
    s.leave(3);s.settle();s.photo();s.leave(2);s.settle();s.photo();s.everybody()
    for i in range(3):
        if s.flag(0xf4,0x10):break
        s.talk(9)
    s.photo();print('f4 %02X'%s.w[0x100f4])
@step
def sealed(s):
    """she opens the sealed door before the throne (A2)"""
    s.never[0x191]={(x,y) for x in range(19,24) for y in (22,23,24)}
    s.leave(0);s.settle();s.leave(0);s.settle();s.leave(2);s.settle();s.photo()
    s.onto(8,14,0xa2,'to the door');s.settle();s.photo()
@step
def mammon(s):
    """the Mammon Machine charges the pendant (A5)"""
    s.never[0x191]={(x,y) for x in range(19,24) for y in (22,23,24)}
    s.leave(0);s.settle()
    for i in range(6):                                                            # the Nu before the door goes to the other side when spoken to
        try:s.talk(32,tries=5);s.settle();s.walk(lambda p,i:i==1,tries=6,what='past the Nu');break
        except Stuck:
            if i==5:raise
    if s.room()==0x191:
        for _ in range(60):
            if s.room()!=0x191:break
            s.e.run(5)
        s.enter_wait()
    s.settle();s.photo();s.bump(8);s.settle();s.photo();s.talk(16,until=lambda:s.story()>=0xa5);s.settle();s.photo();s.need(0xa5)
@step
def throne(s):
    """the pendant opens the door; the Queen, Dalton and the golem (A8), out of this time (AB)"""
    s.never[0x191]={(x,y) for x in range(19,24) for y in (22,23,24)};s.until+=60000
    s.leave(0);s.settle();s.leave(0);s.settle();s.leave(2);s.settle();s.photo()
    s.bump(13);s.settle();s.photo()
    s.go(8,10)
    for i in range(20):                                                           # up the stairs behind it
        if s.room()!=0x149:s.enter_wait();break
        s.e.run(20,'UP')
    s.settle();s.photo();s.onto(24,12,0xa8,'to the Queen');s.settle();s.photo();print(s.state())
@step
def future2(s):
    """by Dactyl to the Mystic Mountains, the End of Time, to 2300 A.D."""
    s.leave(0);s.photo();s.board();s.photo();s.fly(24,45);s.photo();s.visit(24,44);s.settle();s.to(0x110);s.settle();s.bump(10)
    for i in range(100):
        if s.room()!=0x110:break
        s.e.run(10)
    s.e.run(400);s.enter();s.settle();s.photo();s.press(13,10,'LEFT');s.settle();s.photo();s.need(0xab,0xe3)
@step
def highway(s):
    """from Proto Dome back over the highway to the west"""
    s.leave(0);s.settle();s.leave(0);s.photo();s.visit(40,15);s.settle();s.photo()
@step
def sewer(s):
    """through Site 32 and the sewers to the dome in the south"""
    s.leave(1);s.settle();s.photo();print(s.state())
    for i in range(6):
        if s.outside():break
        s.to(0x1f2) if s.room()!=0xe1 else s.leave(1)
        if not s.outside():s.settle()
    s.photo();print(s.state(),s.spot())
@step
def sewerin(s):
    """down into the sewers"""
    s.visit(34,23);s.settle();s.photo()
@step
def krawlie(s):
    """through the sewers (Sir Krawlie) to the other end, the dome of the Keeper"""
    s.until+=30000
    for k in (2,1):s.leave(k);s.settle();s.photo()
    s.talk(8,until=lambda:s.w[0x10216]);s.photo()                                  # the switch lets the bridge down
    s.leave(1);s.photo();print(s.state(),s.spot())
@step
def keeper(s):
    """the Keeper's Dome: the pendant opens the door"""
    s.visit(38,38);s.settle();s.photo();s.press(39,20,'UP');s.photo();s.leave(1);s.settle();s.photo()
    for k in (9,10,11,12,13):s.talk(k);s.photo()                                  # what the Guru of Reason left behind
    s.press(2,5,'UP');s.photo();s.leave(1);s.settle();s.photo()
@step
def epoch(s):
    """the time machine (AE)"""
    for x,y in ((8,17),(8,6)):
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(x,y),f'to {x},{y}');s.settle();s.photo();print(s.state())
    s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(8,25),'back to the door');s.settle();s.photo();print(s.state())
    s.stopif=lambda:s.story()>=0xae and s.outside()                               # aboard (AE), into the time stream
    for i in range(6):
        if s.stopif():break
        s.talk(15,until=s.stopif);s.photo()
    s.stopif=None;s.e.run(240);s.photo();print(s.state())
