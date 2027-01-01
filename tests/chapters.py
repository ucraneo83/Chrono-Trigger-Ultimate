"""The steps of the playthrough in story order (story.py runs them). Rooms, exits and objects as in docs/ROUTE.md and the scripts."""
import os
from story import step,quest,KEEP
from play import Stuck,exits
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
    s.onto(41,46,0x21,"to the Queen's room");s.settle();s.photo();s.need(0x21)           # two marks on the steps, 40,46 and 41,46 (the DS's script, until build 10, began a step below)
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
    s.first='tech';s.until+=60000;s.onto(52,31,0x51,'to the Heckran');s.photo()                                # blows take 10 to 50 of his 2100, a tech over 500: how long it lasts is luck (up to 30000 pictures on either emulator)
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
    for _ in range(8):                                                             # the cook walks about; only his answer sets the food going
        if s.flag(0xa9,8):break
        try:s.talk(10,until=lambda:s.flag(0xa9,8))
        except Stuck as no:print(no);s.e.run(90)
    if not s.flag(0xa9,8):s.stop('the cook was not spoken to')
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
def outofburrow(s):
    """from Frog's burrow through the woods to the world map. He comes out beside the ladder: who touches it (cells 8 and 9 down to row 6, as in the original) goes down again, so it is walked around"""
    s.never[0x8c]={(x,y) for x in(8,9) for y in range(3,7)}
    try:
        for _ in range(8):
            if s.outside():return
            s.leave(0);s.settle()
    finally:del s.never[0x8c]
    if not s.outside():s.stop('no way out of the woods')
@step
def burrow(s):
    """Frog's burrow in the Cursed Woods; he does not want to come yet"""
    s.visit(15,47);s.settle();s.photo()
    bush(s)
    s.photo();s.everybody()
@step
def denadoro(s):
    """up the Denadoro Mountains to the two boys Masa and Mune (5D, 60)"""
    outofburrow(s);s.photo();s.visit(26,36);s.settle();s.photo();s.to(0x8f);s.settle();s.photo()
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
    outofburrow(s);s.photo();s.visit(27,13);s.settle();s.leave(1);s.settle();s.photo()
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
    s.stopif=lambda:s.room()==0x113 and s.w[0x12a]==0x79;s.settle();s.stopif=None;s.photo()      # Ayla snores (text 79, again and again) until somebody speaks to her
@step
def thieves(s):
    """Ayla comes along (78); after the footprints into the Forest Maze (7B)"""
    s.stopif=lambda:s.room()==0x113 and s.w[0x12a]==0x79                           # he can walk while she snores
    for i in range(20):
        if s.reach(6):break
        s.settle()
    s.stopif=None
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
    outofburrow(s);s.visit(33,42);s.settle();s.photo()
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
@step
def algetty(s):
    """back to 12,000 B.C. with the Epoch; the cave of the Earthbound Ones (B4)"""
    for i in range(4):s.e.tap('L',wait=90)                                        # 1999, 1000, 600, 12000 B.C.
    s.photo();s.e.tap('A',wait=60)
    for i in range(400):                                                          # the film of the first flight, what they say, then the map
        if s.outside():break
        if s.window():s.photo();s.e.tap('A',wait=20)
        else:s.e.run(30)
    s.e.run(200);s.photo();print(s.state(),s.spot(),s.places())
    s.visit(26,29);s.settle();s.photo();s.to(0x17c);s.settle();s.photo();s.everybody()
@step
def beasts(s):
    """from the village into the beasts' nest, the scene at the narrow place (B4)"""
    s.until+=30000
    s.to(0x184);s.settle();s.photo();s.onto(9,9,0xb4,"up through the nest");s.settle();s.photo();print(s.state())
@step
def chain(s):
    """up the great chain to the Mountain of Woe"""
    s.until+=60000
    s.leave(1);s.settle();s.photo();print(s.state())
@step
def woe(s):
    """over the floating rocks and chains to the summit"""
    s.until+=90000
    for r in (0x188,0x189,0x18b,0x18d):s.to(r);s.settle();s.photo();print(s.state())
@step
def gigagaia(s):
    """Giga Gaia on the summit; the mountain falls (BA), Schala is taken away (BB)"""
    s.until+=90000
    s.until_scene(lambda p,i:p[1]>>8==11,'up to the block of ice')
    for i in range(8):                                                            # touches it: the ice breaks, Giga Gaia rises
        if s.story()>=0xba:break
        if s.control():s.e.run(60,'UP');s.e.tap('A',wait=20)
        s.settle()
        if i<4:s.photo()
    s.settle();s.photo();print(s.state());s.need(0xba)
@step
def elder(s):
    """Algetty after the fall: Melchior, Schala and Dalton (BB)"""
    s.settle();s.photo()
    for k in s.people():
        if s.story()>=0xbb:break
        try:s.talk(k,tries=5);s.settle();s.photo()
        except Stuck as no:print('   ',no)
    if s.story()<0xbb:s.until_scene(lambda p,i:i==0,'out of the hut');s.settle();s.photo()
    print(s.state())
@step
def skyagain(s):
    """out of the caves, with the Epoch to the skyway, up to Zeal once more"""
    s.until+=30000
    s.to(0x1f4);s.photo();s.board();s.photo();s.fly(54,45);s.photo();print(s.state(),s.spot())
    s.visit(54,43);s.settle();s.photo();s.bump(8);s.settle();s.photo();print(s.state())
@step
def palace2(s):
    """over Enhasa, the second and the third skyway to the palace"""
    s.until+=60000
    if not s.outside():s.leave(0)
    s.photo();s.visit(58,37);s.settle();s.bump(8);s.settle();s.leave(0);s.photo()
    s.visit(62,12);s.settle();s.bump(8);s.settle();s.leave(0);s.photo()
    s.visit(45,31);s.settle();s.bump(11);s.settle();s.leave(1);s.photo()
    s.visit(51,28);s.settle();s.bump(9);s.settle();s.leave(2);s.photo();s.visit(50,25);s.settle();s.photo();print(s.state())
@step
def dalton(s):
    """the throne room again: Dalton (BD), after him by the way to the Ocean Palace"""
    s.never[0x191]={(x,y) for x in range(19,24) for y in (22,23,24)};s.until+=60000
    s.leave(2);s.settle();s.photo();s.go(8,10)
    for i in range(20):                                                           # up the stairs behind the door
        if s.room()!=0x149:s.enter_wait();break
        s.e.run(20,'UP')
    s.settle();s.photo();print(s.state(),s.people())
    s.onto(24,12,0xbd,'to the throne');s.settle();s.photo();print(s.state())
@step
def gate2sea(s):
    """through Dalton's gate down to the Ocean Palace"""
    s.until+=30000;r=s.room()
    for i in range(12):
        if s.room()!=r:break
        if s.control():s.e.run(30,'UP');s.e.tap('A',wait=20)
        s.settle()
    s.e.run(60);s.settle();s.photo();print(s.state(),s.people())
def inreach(s):
    """the cells he can walk to now, and the numbers of the exits among them"""
    f=s.floor();sn=f.search(s.pos())[0];can={(q[0][0]>>8,q[0][1]>>8) for q in sn.values()};E=exits(s.room());out=set()
    for i,e in enumerate(E):
        if any(s.floor((),h).way(s.pos(),lambda p,k,i=i:k==i) for h in (True,None)):out.add(i)
    return can,out
@step
def seahall(s):
    """the hall with the four switches of the Ocean Palace; each lets down a part of the bridge in the middle"""
    s.until+=120000
    s.leave(0);s.settle();s.photo();print(s.state())
    for k in (1,2,6,7,3,5):
        can,out=inreach(s)
        if 4 in out:break
        if k not in out:print('   exit',k,'is not in reach, only',sorted(out));continue
        s.leave(k);s.settle();s.photo()
        for q in [q for q in s.people() if s.stands(q) in inreach(s)[0]]:
            x,y=s.stands(q);s.go(x,y);s.settle();s.photo()                         # onto the switch
        E=exits(s.room());o=[i for i in sorted(inreach(s)[1]) if E[i][4]==0x195]
        print('   ',k,s.state(),'switches %02X'%s.w[0x10162],'out by',o)
        if not o:s.stop('no way back to the hall')
        s.leave(o[0]);s.settle();s.photo()
    s.leave(4);s.settle();s.photo();print(s.state())
@step
def longstairs(s):
    """down the long stairs to the lift"""
    s.until+=120000
    for r in (0x199,0x19a,0x19b):s.to(r);s.settle();s.photo();print(s.state())
@step
def sealift(s):
    """the lift; fights on the way down"""
    s.until+=60000;print(s.people())
    s.talk(10,until=lambda:s.room()!=0x19b);s.settle();s.photo();print(s.state())
@step
def bridge2sea(s):
    """the hall behind the lift with the bridge that two switches let down"""
    s.until+=90000
    s.to(0x19c);s.settle();s.photo();print(s.state(),'5A %02X'%s.w[0x1015a],s.people())
    for t in range(4):
        can,out=inreach(s);print('   reach',sorted(out),'5A %02X'%s.w[0x1015a])
        if 3 in out or s.w[0x10162]&0x30==0x30:break
        for k in (1,2):
            if k in out:
                s.leave(k);s.settle();s.photo()
                x=s.cell()[0]
                for n in range(6):                                                # the guards before the door, then the switch behind it
                    if s.w[0x10162]&(0x20 if k==1 else 0x10):break
                    try:s.until_scene(lambda p,i,n=n:p[1]>>8==(33 if n==0 else 30) and abs((p[0]>>8)-x)<2,'up to the switch')
                    except Stuck:pass
                    s.settle();s.e.run(30,'UP');s.e.tap('A',wait=20);s.settle();s.photo()
                E=exits(s.room());o=[i for i in sorted(inreach(s)[1]) if E[i][4]==0x19c];print('   ',k,s.state(),'62 %02X'%s.w[0x10162],'out by',o)
                if not o:s.stop('no way back')
                s.leave(o[0]);s.settle();s.photo()
    s.leave(3);s.settle();s.photo();print(s.state())
@step
def golems(s):
    """Dalton once more, with two golems (C9)"""
    s.until+=90000
    s.leave(1);s.settle();s.photo();print(s.state(),s.people())
    s.onto(8,8,0xc9,'on to the great door');s.settle();s.photo();print(s.state())
@step
def lavos(s):
    """the Mammon Machine, the Queen, Lavos; Crono (CB, CC)"""
    s.until+=120000
    s.leave(1);s.settle();s.photo();print(s.state(),s.people())
    s.shy=True;s.talk(24);s.settle();s.photo()                                     # the Nu on the walkway
    s.stopif=lambda:s.story()>=0xcd or s.outside();s.strong=False                  # nobody can win against Lavos here
    s.until_scene(lambda p,i:p[1]>>8==23,'to the machine');s.settle();s.photo();print(s.state(),s.people());s.stopif=None;s.strong=True;s.shy=False
@step
def crono(s):
    """up to the machine: the Queen, then Lavos, against whom nobody wins here, and what Crono does (CB, CC); the party wakes in a village (CD)"""
    s.until+=120000;s.strong=False;bag=bytes(s.w[0x2400:0x2600])
    s.until_scene(lambda p,i:p[1]>>8==14,'up to the Queen');s.settle(6000);s.photo();print(s.state());s.strong=True
    s.onto(8,9,0xcb,'Crono, up to Lavos');s.settle(6000);s.photo();print(s.state(),s.people())
    now=bytes(s.w[0x2400:0x2600]);lost=[(hex(i),bag[i],bag[i+256],now[i],now[i+256]) for i in range(256) if (bag[i],bag[i+256])!=(now[i],now[i+256]) and bag[i]!=0xe0]      # E0, the Ruby Knife, is used up there
    if lost:s.stop(f'the item bag is not what it was before the fall of Zeal: {len(lost)} places, {lost[:6]}')
@step
def lastvillage(s):
    """the Last Village; the elder; Dalton takes the party and the Epoch (CF)"""
    s.until+=60000
    if os.environ.get('PARTY'):s.w[0x2980:0x2983]=bytes(int(x) for x in os.environ['PARTY'].split(','))      # another party for this scene and the ones to come: 1 Marle, 2 Lucca, 3 Robo, 4 Frog, 5 Ayla
    (KEEP/'worn.bin').write_bytes(b''.join(s.worn()))                                # what they wear before it is taken from them
    s.leave(0);s.settle();s.photo();s.visit(70,23);s.settle();s.photo();print(s.state(),s.people())
    s.talk(8,until=lambda:s.story()>=0xcf or s.room()!=0x1a8);s.settle(4000);s.photo();print(s.state(),s.people())
@step
def ducts(s):
    """up the ladder: the Epoch gets wings; back in the cell somebody sees the opening in the wall (178)"""
    s.until+=60000
    s.e.run(1);s.go(25,11);s.e.run(50,'DOWN');s.settle();s.photo()                 # the guard behind the door
    for _ in range(4):
        if s.flag(0xaf,0x20):break
        s.leave(0);s.settle();s.photo();print(s.state(),s.people(),'AF %02X'%s.w[0x100af])
        if s.room()==0x16c:
            E=exits(0x16c);print(E);s.settle();o=[i for i in sorted(inreach(s)[1])];print('out by',o)
            for k in o:
                if E[k][4]==0x173:s.leave(k);s.settle();break
    s.photo();print(s.state(),'AF %02X B3 %02X'%(s.w[0x100af],s.w[0x100b3]))
    for _ in range(4):
        if s.flag(0xb3,0x40):break
        s.go(25,9);s.e.run(60,'UP');s.settle();s.photo()
    print('seen',s.flag(0xb3,0x40),s.state())
    s.talk(11,until=lambda:s.room()!=0x173);s.settle();s.photo();print(s.state(),s.people())
def through(s,room):
    """by a reachable exit of this room that leads to `room`"""
    E=exits(s.room());o=[i for i in sorted(inreach(s)[1]) if E[i][4]==room]
    if not o:s.stop(f'no way from {s.room():X} to {room:X}; in reach {[hex(E[i][4]) for i in sorted(inreach(s)[1])]}')
    s.leave(o[0]);s.settle();s.photo()
def ride(s,k,bit,to,on=True):
    """up a moving walkway to the row `to`: panel k below it turns it upwards where it runs down (its bit in 7F00D1 is `on` then). No A on the way: that would turn it back"""
    for _ in range(4):
        s.reach(k)
        if s.flag(0xd1,bit)==on:break
        s.e.run(3,s.towards(k,0x260));s.e.tap('A',wait=100)             # once: a second press would turn it back
    for i in range(150):
        s.e.run(6,'UP')
        if s.cell()[1]<=to and s.control():break
        if s.fight() or s.w[0x126]:s.settle()
        if i%25==24:s.e.run(6,'LEFT' if i%50==24 else 'RIGHT')
    else:s.stop(f'does not get up the walkway of panel {k}, row {s.cell()[1]}, D1 {s.w[0x100d1]:02X}')
    s.e.run(10);s.settle();s.photo();print('up',s.state(),'D1 %02X'%s.w[0x100d1])
@step
def belongings(s):
    """through the ducts for what was taken from them: three bundles of arms, the money and the bag"""
    s.until+=120000;F=lambda:'AF %02X BA %02X D1 %02X'%(s.w[0x100af],s.w[0x100ba],s.w[0x100d1])
    for room,k,a,bit in ((0x175,9,0xaf,4),(0x1bc,6,0xaf,1)):
        through(s,room);print(s.state(),s.people());s.talk(k,until=lambda:s.flag(a,bit));s.settle();s.photo();print(s.state(),F());through(s,0x178)
    through(s,0x170);print(s.state(),s.people())
    for room,k,a,bit in ((0x1bb,6,0xaf,2),(0x172,6,0xba,4)):
        through(s,room);print(s.state(),s.people())
        if room==0x1bb:s.bump(7);s.settle();s.photo();s.press(55,21,'RIGHT',until=lambda:s.flag(a,bit))      # a machine stands guard on the ladder; the chest is opened from the side
        if not s.flag(a,bit):s.talk(k,until=lambda:s.flag(a,bit))
        s.settle();s.photo();print(s.state(),F());through(s,0x170)
    was,now=(KEEP/'worn.bin').read_bytes(),b''.join(s.worn());print('  party',list(s.w[0x2980:0x2983]),'wears',now.hex(' ',4))
    if was!=now:s.stop(f'not everybody has his own things back: before {was.hex(" ",4)}, now {now.hex(" ",4)}')
@step
def bag(s):
    """up the moving walkways for the bag, and back into the ducts"""
    s.until+=60000;F=lambda:'AF %02X BA %02X D1 %02X'%(s.w[0x100af],s.w[0x100ba],s.w[0x100d1])
    ride(s,18,2,15);ride(s,20,4,6,False);through(s,0x171);through(s,0x176);s.talk(9,until=lambda:s.flag(0xba,2));s.settle();s.photo();print(s.state(),F())
    through(s,0x171);print(s.state());through(s,0x178);s.talk(7,until=lambda:s.flag(0xd5,0x10));s.settle();s.photo();print(s.state(),F())      # what lies in the duct shows once the bag is back
@step
def wing(s):
    """a look out by the ladder of room 172; then the door in the room of the bag, out on the wing: the golem, Dalton and the Epoch with wings (D2)"""
    s.until+=90000
    through(s,0x170);through(s,0x172);through(s,0x16d);through(s,0x172);through(s,0x170)
    ride(s,18,2,15);ride(s,20,4,6,False);through(s,0x171);through(s,0x176);through(s,0x1de);print(s.state(),s.people());s.photo()
    through(s,0x16b);print(s.state(),s.people())
@step
def golemboss(s):
    s.until+=90000
    s.stopif=lambda:s.outside()
    for i in range(400):                                                           # the wind pushes him down all the time
        x,y=s.cell();s.e.run(8,*(('UP','LEFT') if y>8 else ('LEFT',)) if x>15 else ('RIGHT','DOWN') if x<13 else ('DOWN',))      # down at the tip they wait
        if i%40==0:s.photo()
        if s.story()>=0xd2 or s.room() not in(0x16b,0):break
        if s.fight() or s.w[0x126] or not s.control():s.settle(6000);print('scene',s.state(),flush=True)
        if s.stopif():break
    s.photo();print(s.state(),s.people())
@step
def takeoff(s):
    """the first flight with wings, back to the village (D2)"""
    s.until+=60000;s.stopif=None
    s.settle(6000);s.photo();print(s.state(),s.people())
@step
def cape(s):
    """North Cape: Magus tells his story and joins (the second answer: no fight); the Black Omen rises (D3, D4)"""
    s.until+=60000
    s.visit(66,16);s.settle();s.photo();print(s.state(),s.people());s.pick=1
    try:
        s.talk(16);s.settle(6000);print(s.state(),s.people())                      # the glow at the edge
    finally:s.pick=0
    s.photo();print(s.state(),s.people(),'party',s.w[0x2980:0x2989].hex() if hasattr(s.w[0x2980:0x2989],'hex') else bytes(s.w[0x2980:0x2989]).hex())
@step
def omen(s):
    """away from the cape: Magus comes along, the Black Omen rises (D4)"""
    s.until+=60000
    try:s.leave(0)
    except Stuck as x:print('leave:',x)
    s.settle(6000);s.photo();print(s.state(),'party',bytes(s.w[0x2980:0x2989]).hex())
    if s.outside():s.settle(3000);s.photo();print(s.state())
@step
def aboard(s):
    """into the Epoch: the Black Omen rises out of the sea (D4)"""
    s.until+=60000
    s.board();s.photo();print(s.state(),'11F %02X'%s.w[0x11f])
    for _ in range(3):
        if s.story()>=0xd4:break
        s.e.run(120);s.photo();s.settle(1500);print(s.state())
def era(s,n,shut=True):
    """in the flying Epoch: Y, the hand of the time gauge to era n (0 End of Time, 1 2300 A.D., 2 1999, 3 1000, 4 600, 5 12000 B.C., 6 65000000 B.C.), A"""
    r=s.room()
    if shut:s.e.tap('Y',wait=90)                                                   # the gauge is not open yet
    for _ in range(12):
        c=s.w[0xc52]
        if c==n:break
        s.e.tap('RIGHT' if c>n else 'LEFT',wait=50)
    s.photo();s.e.tap('A',wait=60)
    for _ in range(60):
        if s.room() not in(r,0):break
        s.e.run(20)
    s.settle(6000);s.photo();print('era',n,s.state())
@step
def gaspar(s):
    """the End of Time: the old man has an egg for them, the Chrono Trigger (D5)"""
    s.until+=60000
    s.pick=1                                                                       # Get off
    try:era(s,0)
    finally:s.pick=0
    s.settle();s.photo();print(s.state(),s.people(),'party',bytes(s.w[0x2980:0x2989]).hex())
@step
def egg(s):
    """what can bring Crono back: the old man, the Chrono Trigger (D5)"""
    s.until+=60000
    for k in (28,9,28):                                                            # he calls after them; back to him
        if s.story()>=0xd5:break
        if s.w[0x1100+2*k]&0x80:continue
        s.talk(k);s.settle();s.photo();print(k,s.state(),s.people())
    if s.story()<0xd5:
        s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(38,24),'back to the Epoch');s.settle(4000);s.photo();print(s.state())
def land(s,*cells):
    """down with the Epoch as near to the first of these places as it can stand"""
    for _ in range(150):                                                           # still on the way through time: the free places are read from the map, which must be there
        if s.outside():s.e.run(60);break
        s.e.run(20)
    for x,y in cells:
        for q in s.landable(x,y)[:12]:
            s.fly(x,y,q);s.e.run(60)
            if s.w[0x28f]==0:s.photo();print('landed near',(x,y),s.state(),s.spot(),flush=True);return
    s.stop(f'no place to land near {cells}')
def lift(s,n):
    """at the End of Time: into the Epoch, Take off, era n"""
    s.stopif=lambda:s.room()==0x1d9 and s.window()
    s.talk(36,until=lambda:s.room()==0x1d9);s.settle();s.stopif=None
    s.e.run(60);s.photo();s.e.tap('A',wait=150);s.photo();era(s,n,False)
@step
def fair(s):
    """with the Epoch to 1000 A.D., to the fair; the game with the double costs 80 silver points"""
    s.until+=120000;P=lambda:s.W(0x10052)
    lift(s,3);land(s,(25,15));s.visit(26,14);s.settle();s.photo();print(s.state(),'silver points',P())
    if P()<80:points(s);s.to(5);s.settle(9000)                                    # won in the games of the fair
    print(s.state(),'silver points',P(),flush=True)
@step
def bekkler(s):
    """Bekkler's tent: whoever does as the double does wins it (R, L, A or Y, 22 times)"""
    s.until+=60000;v=lambda n:s.w[0x10200+2*n]
    through(s,0x1b2);print(s.state(),s.people(),'silver points',s.W(0x10052))
    s.stopif=lambda:s.flag(0x5e,1) or v(0x11)==0x80 and v(8)>0;s.pick=2;s.talk(11);s.pick=0;old=None;n=0       # the third game, for 80 points
    for i in range(9000):
        if s.flag(0x5e,1) or s.room()!=0x1b2:break
        if s.window():s.e.tap('A',wait=10);continue
        if v(0x11)==0x80:
            s.e.run(4,'RLAY'[v(0x10)&3]);s.e.run(4);n+=1
            if n%6==1:s.photo()
        else:s.e.run(2)
    s.stopif=None;s.settle(4000);s.photo();print('presses',n,'the double is his',s.flag(0x5e,1),s.state())
    if not s.flag(0x5e,1):s.stop('the game is lost')
@step
def clone(s):
    """home: the double stands in Crono's room"""
    s.until+=60000
    if s.room()==0x1b2:through(s,5)
    s.leave(0);s.settle();s.photo();s.visit(27,17);s.settle();through(s,2);s.photo();s.photo()
    for _ in range(4):                                                             # first his mother has a word with them, then the doll itself
        if not s.flag(0x5e,1):break
        s.talk(19);s.settle();s.photo()
    print(s.state(),'the doll is still there' if s.flag(0x5e,1) else 'they have the doll')
    through(s,1);s.leave(0);s.settle()
@step
def dome(s):
    """2300 A.D., the Keeper's Dome: what the old Nu can do for them"""
    s.until+=90000
    s.board();era(s,1);land(s,(39,40),(38,40),(40,40),(37,39),(41,39),(39,42));s.visit(39,38);s.settle();s.photo();s.talk(13);s.settle();s.e.run(120);s.photo();through(s,0xf2);print(s.state(),s.people())
    for _ in range(4):
        if s.flag(0x7c,2):break
        s.go(3,5);s.e.run(20,'UP');s.e.tap('A',wait=30);s.settle(6000);s.photo();print(s.state(),'7C %02X 70 %02X'%(s.w[0x1007c],s.w[0x10070]),flush=True)      # the Nu before the last door
from walk import DIR
def dash(s,x,y=None,avoid=()):
    """to a cell, or by the exit to room x, by one plan, running (B): where every moment counts"""
    r=s.room();E=exits(r);way=s.floor(avoid).way(s.pos(),(lambda p,i:(p[0]>>8,p[1]>>8)==(x,y)) if y is not None else lambda p,i:i is not None and E[i][4]==x)
    if way is None:s.stop(f'no way to {(x,y)} from {s.cell()}')
    for d,(tx,ty,_) in way:
        dx,dy=DIR[d];goal=tx if dx else ty;sign=dx or dy
        still=0
        for _ in range(240):
            p=s.pos()[:2]
            if (goal-p[0 if dx else 1])*sign<=16 or s.room()!=r or still>12:break
            s.e.run(1,d,'B');still=still+1 if s.pos()[:2]==p else 0
    s.e.run(4)
def gusts(s,*stops):
    """the wind of Death Peak (F4): variable 0C is 1 while it blows, and it throws out who is not behind the doll (55,49-50) or the tree (56,32-33)"""
    v=lambda n:s.w[0x10200+2*n];r=s.room()
    for n,(x,y) in enumerate(stops):
        if n==0:
            for blows in (1,0) if v(0x0c) else ():
                while v(0x0c)!=blows and s.room()==r:s.e.run(1)
        t0=s.e.frame;dash(s,x,y);print('   behind',s.cell(),'wind',v(0x0c),'after',s.e.frame-t0,'frames',flush=True)
        for blows in (1,0):
            for _ in range(3000):
                if v(0x0c)==blows or s.room()!=r:break
                s.e.run(1,'UP')                                                    # the slope draws them down: they lean on it
        if s.room()!=r:s.stop(f'the wind has thrown them out at {(x,y)}')
@step
def deathpeak(s):
    """up Death Peak behind the dolls (F4 to 109)"""
    s.until+=150000
    through(s,0xf1);s.leave(0);s.settle();s.board();land(s,(42,38),(41,37),(43,38),(40,37),(44,37));s.visit(42,35);s.settle();s.photo();print(s.state(),s.people())
    gusts(s,(55,49),(56,32))
    s.until+=100000;dash(s,0xf5)
    for _ in range(40):
        if s.room()!=0xf4:break
        s.e.run(3,'UP','B')
    s.enter_wait();s.settle();s.photo();print(s.state(),s.people(),flush=True);s.need(0xd4,0xf5)
    for room in (0xf6,):through(s,room);print(s.state(),s.people(),flush=True)
SLIP={(x,y) for a,b,h in ((5,15,9),(9,12,8),(10,11,7),(16,16,10),(17,22,11),(23,23,10),(24,27,9)) for x in range(a,b+1) for y in range(h,17)}      # room 106, object 0: from here he slides down
@step
def ridge(s):
    """the caves behind the peak: the third doll opens an entrance (F6), then along the edge (106), where the lower cells are too steep"""
    s.until+=250000
    for i in (3,3,1,2):s.leave(i);s.settle()
    s.talk(8,until=lambda:s.flag(0x58,0x80));s.settle();s.photo();print('the entrance is open',s.flag(0x58,0x80),s.state(),flush=True)
    for i in (5,5,0,0):s.leave(i);s.settle();print('  ',s.state(),flush=True)
    s.leave(4);s.settle();s.leave(4);s.settle();s.leave(0);s.settle();s.photo();print(s.state(),flush=True);s.need(0xd4,0x106)
# the safe strip between the steep cells below (object 0) and the crest above (object 1): from this x on, this height
BAND=((27,8.2),(23.2,7.5),(22.3,8.4),(19,9.3),(15,7.7),(13,7.2),(12,6.3),(10,5.3),(9,5.7),(8,6.2),(5,7.3),(-9,7.6))
@step
def edge(s):
    """along the edge (106) and down the slope (104) to the upper ledge of F6"""
    s.until+=150000
    for n in range(6):                                                             # who slips off lands in F6 and goes round again
        dash(s,28,8,avoid=SLIP);far=99
        for _ in range(1500):                                                      # to the left between the steep cells and the crest
            if s.room()!=0x106 or not s.w[0x11f]&1:break
            x,y,_l=s.pos();far=x/256,y/256;aim=int(256*next(h for a,h in BAND if x/256>=a+.1))
            s.e.run(1,'B',*(['UP'] if y>aim+0x50 else ['LEFT','UP'] if y>aim-8 else ['LEFT'] if y>aim-0x50 else ['DOWN']))      # first up, then on: the slope takes away what a slanting step gains
        s.enter_wait();s.settle();print('   try',n+1,'came to',far,s.state(),flush=True)
        if s.room()==0x104:break
        for i in (4,4,0):s.leave(i);s.settle()
    s.photo();print(s.state(),flush=True);s.need(0xd4,0x104)
    s.leave(0);s.settle();s.photo();print(s.state(),flush=True)
def push(s,k,d,done,frames=1500):
    """pushes object k in direction d until done(cell): he stands behind it and walks against it"""
    dx,dy=DIR[d]
    for _ in range(12):
        x,y=s.stands(k)
        if done((x,y)):return
        s.go(x-dx,y-dy)
        for i in range(frames//12):
            s.e.run(4,d)
            if done(s.stands(k)):break
            q=s.cell();c=s.stands(k)
            if abs(q[0]-c[0])+abs(q[1]-c[1])>2:break
    if not done(s.stands(k)):s.stop(f'object {k} stays at {s.stands(k)}')
@step
def shell(s):
    """the last cliff (1EF): a Lavos spawn is beaten (4,20), its empty shell pushed under the ledge (16,15)"""
    s.until+=600000;win=s.win;s.win=lambda limit=6000:win(40000)                     # the party of the story has its first weapons: some 24 a blow of the head's 10000, or 9999 at once by Ayla's fist, 13 times in 100 (2026-12-31: none in 30 blows, 70000 pictures)
    if s.room()==0xf6:through(s,0x1ef)
    if not s.w[0x10064]&0x20:s.talk(8,until=lambda:s.w[0x10064]&0x20);s.settle();s.photo()
    s.win=win
    print(s.state(),'64 %02X'%s.w[0x10064],'shell',s.stands(9),flush=True)
    push(s,9,'DOWN',lambda c:c[1]>=15);print('   down',s.stands(9),flush=True);push(s,9,'RIGHT',lambda c:c[0]>=16);s.photo();print('   right',s.stands(9),flush=True)
@step
def summit(s):
    """up on the shell and over the ledge to the summit (109)"""
    s.until+=150000
    for _ in range(4):
        if s.cell()[1]<=12:break
        s.talk(9);s.settle();s.photo();print(s.state(),flush=True)
    through(s,0x109);print(s.state(),flush=True)
@step
def revive(s):
    """the moment before Crono's end: the double in his place; back with him (D5)"""
    s.until+=90000
    s.until_scene(lambda p,i:p[1]>>8<=16,'up to the summit')
    for _ in range(12):
        s.settle(6000);print(s.state(),'party',bytes(s.w[0x2980:0x2989]).hex(),flush=True)
        if s.story()>=0xd5 and s.control():break
        if s.control() and s.room()==0x1a7:s.everybody()                          # the moment that stands still: the double for him
        s.e.run(60)
    s.photo();print(s.state(),'party',bytes(s.w[0x2980:0x2989]).hex())
# ---- the Black Omen (not part of the story chain of the full test yet: NOT PLAYED)
OMEN=(41,28)                                                                      # here the sign with its name comes up
@step
def omenhull(s):
    """from the End of Time to 1000 A.D. and with the Epoch onto the Black Omen (1C1)"""
    s.until+=120000
    lift(s,3);x,y=OMEN;s.fly(x,y);s.settle(6000);s.photo();print(s.state(),s.people(),flush=True);s.need(0xd5,0x1c1)
def rooms(s,*way):
    for r in way:
        s.until+=60000;through(s,r);print('  ',s.state(),flush=True)
def platform(s):
    """the lift of the Black Omen: onto the middle of the platform (61), then by the shaft (62) to the hall with the console (63)"""
    s.until+=60000;s.until_scene(lambda p,i:p[1]>>8==6 and p[0]>>8 in(7,8),'onto the platform')
    for _ in range(100):                                                           # the light takes them up
        if s.room()==0x62 and s.control():break
        s.e.run(20)
    s.photo();print('   lift',s.state(),flush=True)
    through(s,0x63);print('  ',s.state(),s.people(),flush=True)
def away(s,k):
    """by a thing that leads to another room, pressed or only touched"""
    r=s.room()
    try:s.talk(k,until=lambda:s.room()!=r)
    except Stuck:
        if s.room()==r:raise
    s.settle()
def console(s,to):
    """the hall 63: a second lift (console 3 by room 64, 2 by room 65, with a fight on the way) turns the hall; then the door (object 1) leads on"""
    k=3 if s.w[0x101a7]&9 else 2;away(s,k)
    for _ in range(200):
        s.settle(6000)
        if s.room()==0x63 and s.control():break
        s.e.run(30)
    s.photo();print('   turned by',k,s.state(),'A7 %02X'%s.w[0x101a7],flush=True)
    gate(s,8,12,to)
@step
def mega(s):
    """the first third: guards at the door, the Mega Mutant (134), to the lift (61)"""
    s.until_scene(lambda p,i:p[1]>>8<=5,'up to the door');s.settle(6000);s.photo();print(s.state(),'A9 %02X'%s.w[0x101a9],flush=True)
    s.bump(8);s.settle();rooms(s,0x134,0x135,0x136,0x137,0x138,0x61);s.photo()
@step
def lift1(s):
    """the lifts to the second third"""
    platform(s);console(s,0x139)
def gate(s,x,y,to):
    """a door that opens when he walks against it from the cell x, y below it"""
    r=s.room();s.go(x,y)
    for _ in range(20):
        s.e.run(12,'UP');s.e.run(14,'A');s.e.run(30)                               # some open on touch, some to A
        if s.room()!=r:break
    s.enter_wait() if s.room()!=r else through(s,to);s.settle();s.photo();print('  ',s.state(),flush=True);s.need(s.story(),to)
@step
def half(s):
    """139, 13A and the hall in the middle (13B) with a merchant and a place to save"""
    rooms(s,0x13a,0x13b)
@step
def halls(s):
    """the halls around 13C, to the platform (140)"""
    gate(s,8,7,0x13c);rooms(s,0x13d,0x13e,0x13f,0x13c,0x140)
@step
def giga(s):
    """by the platform (140) to the Giga Mutant (143), back to the lift (61)"""
    s.until_scene(lambda p,i:p[1]>>8==38,'onto the platform')
    for _ in range(100):
        if s.room()==0x141 and s.control():break
        s.e.run(20)
    s.photo();print('  ',s.state(),flush=True);rooms(s,0x142,0x143,0x61)
@step
def lift2(s):
    """the lifts to the last third"""
    platform(s);console(s,0x144)
@step
def tera(s):
    """the last third: the Tera Mutant (145), the hall before the Queen (60, 1C2)"""
    s.until+=90000;s.leave(1);s.settle();print("  ",s.state(),flush=True);s.until+=90000;gate(s,8,5,0x146)
@step
def causeway(s):
    """over the long bridge (146) and the hall (60) to the last door (1C2)"""
    s.until+=90000;gate(s,7,6,0x60);s.aim=['RIGHT'];rooms(s,0x1c2);s.aim=None;s.photo()      # the big Lavos spawn: only its head, the shell strikes back with 2000
def scene(s,most=9000):
    """a scene that waits for a button now and then without a window; until a fight, another room or the controls"""
    r=s.room()
    for i in range(most//10):
        if s.fight() or s.room()!=r or s.control() and i>3:return
        s.e.run(10)
        if s.window():s.look()
        if s.window() or i%9==8:s.e.tap('A',wait=2)
@step
def immortal(s):
    """Zeal (1C3), the Mammon Machine (1A6), Zeal again (6B), down to Lavos (1B1)"""
    s.until+=250000
    if s.room()==0x1c2:gate(s,7,6,0x1c3)
    for n in range(60):
        r=s.room()
        if r not in(0x1c3,0x1a6,0x6b,0) or s.story()==0:break
        if s.control():
            f=s.floor();top=min(y for x,y in inreach(s)[0]);
            for _ in range(400):                                                   # by hand: the scene begins on the way
                if not s.control() or s.cell()[1]<=top:break
                s.e.run(4,'UP')
        scene(s)
        if s.fight():s.win()
        s.settle(3000) if s.control() or s.window() else None;s.photo();print('  ',s.state(),flush=True);s.e.run(60)
    if s.room() in(0x1c3,0x1a6,0x6b):s.stop('the Queen still stands')
    s.photo()
# ---- the side quests, each from the place after Crono's return (step revive) unless it says otherwise
CRONO,MARLE,LUCCA,ROBO,FROG,AYLA,MAGUS=range(7)
def tech(n,*to):
    """the keys for the technique n (0 the first) of whoever is ready"""
    return ['DOWN','A']+['DOWN']*n+['A',*to,'A','B','B']
BLOW=['A','A']
def party(s,*want):
    """Y: the screen to change the party; the wanted ones to the three places on the left (7E0F0D: where the hand stands, 7E2980 the nine places)"""
    P=lambda:[s.w[0x2980+i] for i in range(9)];w=s.w
    if set(P()[:3])==set(want):return                                            # the order does not matter
    s.e.tap('Y',wait=170);s.photo()
    def hand(t):
        for _ in range(14):
            c=w[0xf0d]
            if c==t:return
            s.e.tap('RIGHT' if c<3<=t else 'LEFT' if t<3<=c else 'DOWN' if c<t else 'UP',wait=8)
        s.stop(f'the hand does not get to place {t}, it is at {w[0xf0d]}')
    for who in want:
        if who in P()[:3]:continue
        i=next(i for i in range(3) if P()[i] not in want)                          # in place of somebody who is not wanted
        if who not in P():s.stop(f'{who} is not with them: {bytes(P()).hex()}')
        hand(i);s.e.tap('A',wait=10);hand(P().index(who));s.e.tap('A',wait=20)
    s.photo();s.e.tap('B',wait=90);print('   party',bytes(P()).hex(),s.state(),flush=True)
    if set(P()[:3])!=set(want):s.stop('the party was not changed')
MAPS=tuple(range(0x1f0,0x200))
def hop(s,n,x,y,*near):
    """from anywhere with the Epoch to era n and into the place x, y"""
    s.until+=60000
    if s.room()==0x1d0:lift(s,n)
    else:
        if not s.outside():s.to(*MAPS)
        s.settle();s.board()
        if n is not None:era(s,n)
    land(s,*(near or ((x,y+2),)));s.visit(x,y);s.settle();s.photo();print('  ',s.state(),s.people(),flush=True)
@quest('revive')
def warmaster(s):
    """Spekkio in all six forms (enemies E0-E5): he looks as strong as the strongest in the party. For each the levels are set, he is met anew, fought (Yes) and beaten; the marks of the wins are 7F00E1 04-80. His record makes every plain blow miss, in the original too: techs only"""
    s.until+=600000;s.strong=False;lv=[s.w[0x2612+0x50*k] for k in range(7)]      # strong: each room would make them level 99 again
    for n,(level,foe,mark) in enumerate(((5,0xe0,4),(15,0xe1,8),(25,0xe2,16),(35,0xe3,32),(60,0xe4,64),(99,0xe5,128))):
        for k in range(7):s.w[0x2612+0x50*k]=level
        if s.room()==0x1d1:s.leave(0);s.settle()
        s.to(0x1d1);s.settle();met=set();f0=s.fights;win=s.win
        def seen(limit=6000):                                                   # techs only, one after the other down the list
            s.fights+=1;s.e.run(90);s.book();met.update(f'{v:02X}' for q in range(8) if (v:=s.w[0xaf0d+q])!=0xff);print('    against',*met,s.foes()[0],'hit points',flush=True);s.photo()
            for i in range(limit):
                if not s.fight():s.e.run(30);return
                for q in range(3):
                    if 0<s.W(0x5e30+0x80*q)<=999:s.w[0x5e30+0x80*q:0x5e32+0x80*q]=(999).to_bytes(2,'little');s.w[0x5e34+0x80*q]=99
                if not s.hand(1):s.e.run(20);continue
                for k in ['A']+['DOWN']*(i%5)+['A','A']:s.e.tap(k,wait=8)
            raise Stuck(f'Spekkio not beaten, {s.foes()}')
        s.win=seen
        try:s.pick=0;s.talk(10,until=lambda:s.fights>f0);s.settle(9000)
        finally:s.win=win
        s.photo();print(f'  level {level}: fights {s.fights-f0}, enemies',met,s.state(),'E1 %02X'%s.w[0x100e1],flush=True)
        if f'{foe:02X}' not in met or not s.w[0x100e1]&mark:s.stop(f'Spekkio at level {level} is not marked as beaten')
    for k in range(7):s.w[0x2612+0x50*k]=lv[k]
    s.strong=True;s.leave(0);s.settle();s.photo()
@quest('takeoff')
def northcape(s):
    """the other answer at the North Cape: the fight with Magus (enemy FA), his end; without him on to the Black Omen's rise (D3, D4)"""
    s.until+=90000;s.visit(66,16);s.settle();s.photo();f0=s.fights;s.pick=0
    s.talk(16);s.settle(12000);s.photo();print('  after the fight',s.state(),'fights',s.fights-f0,s.people(),'party',bytes(s.w[0x2980:0x2989]).hex(),flush=True)
    if s.fights==f0:s.stop('no fight with Magus')
    if 6 in bytes(s.w[0x2980:0x2989]):s.stop('Magus came along all the same')
    s.need(0xd3)
    try:s.leave(0)
    except Stuck as x:print('leave:',x)
    s.settle(6000);s.photo()
    if not s.outside():s.stop('the cape does not let them go')
    s.board();s.photo()
    for _ in range(3):
        if s.story()>=0xd4:break
        s.settle(6000)
    s.photo();print('  the Omen',s.state(),flush=True);s.need(0xd4)
@quest('revive')
def fort(s):
    """600 A.D., the fort of Ozzie: Flea, Slash and he one by one, all three together, he alone"""
    s.until+=200000;done=lambda:s.flag(0x1a1,0x80)
    lift(s,4);land(s,(61,27));s.visit(61,25);s.settle();s.photo();print(s.state(),flush=True)
    rooms(s,0xb7,0xb2,0xb8,0xb3,0xb4,0xb5)
    for n in range(12):
        s.until+=30000;print('   ',n,s.state(),'9C %02X A0 %02X A1 %02X F4 %02X'%tuple(s.w[0x10000+a] for a in(0x19c,0x1a0,0x1a1,0x1f4)),flush=True)
        if done() and s.control():break
        if s.room()==0xb4:through(s,0xb5)
        else:s.until_scene(lambda p,i:p[1]>>8<=0x24,'up to Ozzie');s.settle(6000);s.photo()
    if not done():s.stop('Ozzie is still there')
    s.photo()
def answer(s,k,n,**a):
    """talks to somebody and gives the answer n (0 the first) to every question"""
    s.pick=n
    try:s.talk(k,**a);s.settle(6000)
    finally:s.pick=0
    s.photo()
@quest('revive')
def sapling(s):
    """12000 B.C., the last village: the woman is told to plant the sapling (7F00F7 bit 1); only then the desert has its whirl of sand"""
    party(s,MARLE,ROBO,LUCCA);hop(s,5,70,23)
    answer(s,25,1);print('   ',s.state(),'F7 %02X'%s.w[0x100f7],flush=True)
    if not s.flag(0xf7,2):s.stop('she does not plant it')
@step
def desert(s):
    """600 A.D.: Fiona and her husband, the whirl, the cave under the sand and Retinite"""
    s.until+=100000;hop(s,4,25,42);s.everybody();print('   ',s.state(),flush=True)
    party(s,MARLE,AYLA,FROG);s.to(*MAPS);s.settle();s.photo();s.visit(22,44);s.settle();s.photo();print('  ',s.state(),s.people(),flush=True)
    rooms(s,0xa0,0xa1)
    for _ in range(8):                                                            # the earthquake: once he crosses row 13
        if s.flag(0x1a3,4):break
        s.until_scene(lambda p,i:p[1]>>8==13,'to the middle of the cave');s.e.run(30);s.settle(9000)
    s.photo();print('   earthquake',s.state(),'1A3 %02X'%s.w[0x101a3],s.stands(16),flush=True)
    for t in range(120):                                                          # the bones come up at one of four places for a while: to them before they sink
        if s.flag(0x1a3,1):break
        x,y=s.stands(16)
        if x>63 or not s.w[0x1a81+32]&1:s.e.run(20);s.settle();continue
        try:s.walk(lambda p,i:abs((p[0]>>8)-x)<2 and abs((p[1]>>8)-y)<2,tries=6,what='to the bones')
        except Stuck:pass
        s.plan=[tech(2)]*3+[BLOW]*6                                               # Ice and Water soften his armour, then blows
        try:s.e.run(20);s.settle(9000)
        finally:s.plan=None
    s.photo()
    print('   ',s.state(),'1A3 %02X'%s.w[0x101a3],flush=True)
    if not s.flag(0x1a3,1):s.stop('Retinite is still there')
@step
def forest(s):
    """Robo stays for four hundred years and is fetched in 1000 A.D."""
    s.until+=100000;s.to(*MAPS);s.settle();party(s,MARLE,ROBO,LUCCA);s.visit(25,42);s.settle();s.photo();answer(s,8,0);print('   ',s.state(),'party',bytes(s.w[0x2980:0x2989]).hex(),flush=True)
    s.settle(6000);hop(s,3,22,42);print('   shrine',s.state(),s.people(),flush=True)
    s.talk(8);s.settle(9000);s.photo();print('   night',s.state(),s.people(),'party',bytes(s.w[0x2980:0x2989]).hex(),flush=True)
@step
def mother(s):
    """the night: Lucca through the red Gate to her childhood; her mother's name stops the machine (L, A, R, A); back to the fire"""
    s.until+=60000;F=lambda:'5A %02X 6A %02X 7C %02X'%(s.w[0x1005a],s.w[0x1006a],s.w[0x1007c])
    s.leave(0);s.settle(6000);s.photo();print('  ',s.state(),F(),flush=True)
    s.talk(4,until=lambda:s.room()!=0x53);s.settle(6000);s.photo();print('  ',s.state(),F(),flush=True)
    s.leave(0);s.settle(6000);print('  ',s.state(),[(i,hex(e[4])) for i,e in enumerate(exits(s.room()))],flush=True);through(s,4);s.settle(6000);s.photo();print('  ',s.state(),F(),flush=True)      # down the stairs, through the hall
    if not s.flag(0x7c,0x20):s.until_scene(lambda p,i:p[1]>>8>=14,'to the machine');s.settle(6000);s.photo();print('  ',s.state(),F(),flush=True)
    s.reach(12);s.e.run(3,s.towards(12,0x260));s.e.tap('A',wait=30);s.look();s.e.tap('A',wait=30)
    for k in 'LARA':s.e.run(6,k);s.e.run(30)                                   # the script rests a quarter of a second after every letter
    s.photo();s.settle(9000);s.photo();print('  ',s.state(),F(),flush=True)
    if not s.flag(0x7c,0x80):s.stop('the machine was not stopped')
    s.everybody()
    if s.room()==0xa:away(s,13)
    s.settle(9000);s.photo();print('  ',s.state(),F(),s.people(),flush=True)
    s.talk(2,until=lambda:s.outside());s.settle(9000)                              # Robo waits beside the Gate with the Green Dream; morning
    print('  ',s.state(),F(),'party',bytes(s.w[0x2980:0x2989]).hex(),flush=True)
    s.photo()
    if not s.outside():s.stop('no way out of the forest')
    for _ in range(12):                                                           # all seven are there again: the screen to choose three opens by itself
        if s.walks():break
        s.e.tap('B',wait=90)
    s.photo()
def shows(s,*a):
    """the state and the bytes 7F0100+a in one line"""
    print('  ',s.state(),' '.join('%X:%02X'%(x,s.w[0x10100+x]) for x in a),flush=True)
def want(s,a,bit,what):
    """the flag 7F0100+a that shows that it worked"""
    if not s.flag(0x100+a,bit):s.stop(what)
@step
def sunpalace(s):
    """2300 A.D.: the Son of the Sun; only one of his five flames is the right one to strike"""
    party(s,CRONO,AYLA,FROG);hop(s,1,30,55);s.until+=400000                         # a long fight: it ends when he has less than 10000 of his 12000 hit points (his rule 08 03 10 27), and only one flame in five counts
    s.plan=[['A']+['RIGHT']*n+['A'] for n in range(6)]
    try:away_or_fight(s,8);s.settle(9000)
    finally:s.plan=None
    s.photo();shows(s,0x3a);want(s,0x3a,1,'the Son of the Sun is still there')
    if not s.flag(0x13a,2):s.press(16,11,'UP',until=lambda:s.flag(0x13a,2) or not s.control());s.settle();s.photo();shows(s,0x3a)      # the stone answers from close by only (from row 11, not from row 12)
    want(s,0x3a,2,'no Moon Stone')
def away_or_fight(s,k):
    """up to something that is touched: a fight, a scene, another room"""
    n=s.fights
    try:s.talk(k,until=lambda:s.fight() or not s.control())
    except Stuck:
        if not s.fight() and s.control() and s.fights==n:raise
def sunplace(s):
    """to the round place in the middle of the sun keep; whoever steps on it begins the scene"""
    try:s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(8,11),'to the middle')
    except Stuck:s.bump(9)
    s.settle(6000);s.photo()
@step
def moonstone(s):
    """65000000 B.C.: the Moon Stone is laid into the sun; 1000 A.D.: it is gone"""
    hop(s,6,81,9);answer(s,8,0);shows(s,0x3a);want(s,0x3a,4,'the stone was not laid down')
    hop(s,3,78,9);sunplace(s);shows(s,0x3a,0x39);want(s,0x3a,8,'nobody misses the stone')
@step
def jerky(s):
    """Porre: jerky bought in 1000 A.D., given away in 600 A.D.: four hundred years later the mayor gives the stone back"""
    hop(s,None,27,54);answer(s,9,0);shows(s,0xd0);want(s,0xd0,0x10,'no jerky')
    hop(s,4,21,53);answer(s,11,1);shows(s,0xd2);want(s,0xd2,4,'the jerky was not given away')
    hop(s,3,21,53);s.talk(8);s.settle(6000);s.photo();shows(s,0x3a);want(s,0x3a,0x10,'the mayor does not give the stone back')
@step
def sunstone(s):
    """the stone back into the sun of 1000 A.D.; 2300 A.D.: the Sun Stone, and what Lucca makes of it"""
    hop(s,None,78,9);sunplace(s);shows(s,0x3a)
    if not s.flag(0x13a,0x20):away_or_fight(s,9);s.settle(6000);s.photo();shows(s,0x3a)
    want(s,0x3a,0x20,'the stone was not laid down again')
    party(s,CRONO,LUCCA,FROG);hop(s,1,78,8);s.talk(8,until=lambda:s.room()!=0xff);s.settle(9000);s.photo();shows(s,0x3a);want(s,0x3a,0x40,'no Sun Stone')
@step
def tools(s):
    """Choras: the carpenter's tools borrowed in 1000 A.D. for his forefather in 600 A.D."""
    hop(s,4,73,52);s.talk(15);s.settle();s.photo();shows(s,0x9e)                  # he would repair the ruins, but has no tools
    hop(s,3,73,52)
    for _ in range(3):
        if s.flag(0x19e,0x20):break
        s.talk(11);s.settle();s.photo()
    shows(s,0x9e,0xa2);s.to(*MAPS);s.settle();s.visit(71,53);s.settle();s.talk(8);s.settle();s.photo();shows(s,0x9e);want(s,0x9e,0x80,'no tools')
    hop(s,4,73,52)
    for _ in range(3):
        if s.flag(0x19e,0x40):break
        answer(s,15,0)
    shows(s,0x9e);want(s,0x9e,0x40,'he does not take the tools')
def carpenter(s):
    s.to(*MAPS) if not s.outside() else None;s.settle();s.visit(71,53);s.settle();answer(s,8,0);shows(s,0x9f)
def ruins(s):
    s.to(*MAPS) if not s.outside() else None;s.settle()
    if s.spot()[1]>>1>47:s.board();land(s,(77,45))                               # by air to the ruins
    s.visit(77,43);s.settle(6000);s.photo();shows(s,0x9f,0xa3,0xac)
def outruins(s):
    """out of the ruins: the way out of the first room is a scene, not an exit"""
    if s.room()!=0x41:s.to(0x41)
    s.settle()
    for _ in range(4):
        if s.outside():break
        s.until_scene(lambda p,i:15<=p[0]>>8<=16 and p[1]>>8>=12,'out of the ruins');s.settle()
    if not s.outside():s.stop('no way out of the ruins')
    s.settle()
@step
def repair(s):
    """600 A.D.: the ruins are repaired in three goes; before each one the monsters of the next floor have to go"""
    s.until+=200000;party(s,FROG,ROBO,LUCCA)
    for n,(bit,floor) in enumerate(((2,(0x42,)),(4,(0x43,0x44)),(8,()))):
        carpenter(s);want(s,0x9f,bit,f'repair {n+1} was not done')
        s.to(*MAPS);s.settle();s.board();land(s,(77,45));s.visit(77,43);s.settle(6000);s.photo();shows(s,0x9f,0xa3,0xac)
        for r in floor:through(s,r);s.settle();shows(s,0x9f)
        for _ in range(3):
            if s.flag(0x19f,(0x20,0x40,0)[n]) or not floor:break
            for x,y in ((6,27),(25,27),(15,27)) if n==0 else ((39,27),(56,27),(48,23)):
                try:s.until_scene(lambda p,i:p[0]>>8==x and abs((p[1]>>8)-y)<2,'to the monsters');s.e.run(20);s.settle();print('     ',(x,y),s.cell(),'fought',s.fights,'counters',[s.w[0x10200+2*v] for v in(11,12,13,14)],flush=True)
                except Stuck as no:print('   ',no,flush=True)
        shows(s,0x9f)
        outruins(s);s.board();land(s,(72,51))
@step
def grave(s):
    """with Frog at the grave of Cyrus"""
    s.until+=100000;s.board();land(s,(77,45));s.visit(77,43);s.settle(6000);s.photo();shows(s,0x9f,0xa3,0xac)
    rooms(s,0x42,0x49);s.photo();print('  ',s.people(),flush=True)
    for k in(8,9,10):
        if s.flag(0x1a3,0x40):break
        if s.w[0x1a81+2*k]&1:
            try:s.talk(k);s.settle(9000);s.photo()
            except Stuck as no:print('   ',no,flush=True)
    shows(s,0xa3,0xf4);want(s,0xa3,0x40,'Cyrus does not come')
@step
def toma(s):
    """600 A.D.: Toma's drink; 1000 A.D.: poured out over his grave"""
    outruins(s);s.board();land(s,(72,51));s.visit(73,52);s.settle();s.talk(13);s.settle();s.photo();shows(s,0xa0);want(s,0xa0,2,'no drink from Toma')
    hop(s,3,64,46);s.talk(8);s.settle(9000);s.photo();shows(s,0xa3,0xf6,0xf8,0xac)
@step
def claw(s):
    """600 A.D.: the cave below the claw, Rust Tyranno, the Rainbow Shell"""
    s.until+=200000;party(s,LUCCA,ROBO,FROG);hop(s,4,59,37);shows(s,0xd1,0xd2,0xaf)
    def on(*exits):
        for i in exits:s.until+=20000;s.leave(i);s.settle();print('    ',s.state(),flush=True)
    on(1,0,9)                                                                      # to the room with the switch in the floor (6E)
    s.until_scene(lambda p,i:(p[0]>>8,p[1]>>8)==(10,26),'onto the switch');s.settle();s.photo()
    for _ in range(6):                                                            # the floor falls in; down through the hole
        if s.cell()[0]>25:break
        s.until_scene(lambda p,i:p[0]>>8<=9 and 21<=p[1]>>8<=23,'into the hole');s.e.run(60);s.settle(6000)
    s.photo();print('     fallen',s.state(),'D1 %02X'%s.w[0x101d1],flush=True)
    on(1,3,0,2,7,5)                                                               # C4, up, 128, the hall with the skulls (6D), C3, the lever
    s.go(54,40);s.e.run(6,'UP');s.e.tap('A',wait=8);s.e.run(240);s.settle(6000);s.photo();print('     lever',s.state(),'D1 %02X'%s.w[0x101d1],flush=True)      # the floor under him gives way
    on(1)
    s.press(51,21,'UP',until=lambda:s.w[0x10218]==1);s.settle();s.photo();on(10);shows(s,0xd2)
    s.until_scene(lambda p,i:p[1]>>8<=40,'to Rust Tyranno');s.settle(9000);s.photo();shows(s,0xd2);want(s,0xd2,0x40,'Rust Tyranno is still there')
    s.talk(10,until=lambda:s.flag(0x1af,2));s.settle(9000);s.photo();shows(s,0xaf,0xd2);want(s,0xaf,2,'the shell is not looked at')      # too heavy to carry
    s.photo();print('   ',s.state(),'A9 %02X A1 %02X'%(s.w[0x100a9],s.w[0x100a1]),s.people() if not s.outside() else '',flush=True)
    for _ in range(4):                                                            # on the way out: Toma's guild and the soldiers, then the castle
        if s.flag(0xa1,0x40):break
        if s.room()==0xc5:s.until_scene(lambda p,i:p[1]>>8>=29,'back to the entrance')
        s.e.run(200);s.settle(9000);print('   ',s.state(),'A9 %02X A1 %02X'%(s.w[0x100a9],s.w[0x100a1]),flush=True)
    s.photo()
    if not s.flag(0xa1,0x40):s.stop('the shell does not come to the castle')
@step
def kingstrial(s):
    """1000 A.D.: the King before the court; the shell in the treasury clears him, the chancellor shows what he is"""
    s.until+=200000;party(s,MARLE,ROBO,FROG);hop(s,3,17,12);s.to(0x1b9);s.settle();s.photo()
    for n in range(14):
        s.until+=40000;r=s.room();done=s.flag(0x50,0x40)
        print('  ',n,s.state(),'50 %02X 69 %02X A1 %02X A2 %02X'%tuple(s.w[0x10000+a] for a in(0x50,0x69,0xa1,0xa2)),s.people() if not s.outside() else '',flush=True)
        if done or s.outside():break
        try:
            if r==0x1b9 and s.w[0x10069]==2 and not s.w[0x10050]&0x10:s.to(0x1a);s.settle(9000);s.to(0x1b8)      # nobody is let in: down to the treasury
            elif r==0x1b9:s.talk(8,until=lambda:s.room()!=r)
            elif r==0x1a:s.to(0x1b8)
            elif r==0x1b8 and s.flag(0xa2,0x80):s.to(0x1b9);s.settle();s.talk(8,until=lambda:s.room()!=0x1b9)      # with the shard before the court
            elif r==0x1b8:s.until_scene(lambda p,i:p[1]>>8<=12,'up to the shell');s.settle(9000);s.everybody()
            else:s.everybody();s.until_scene(lambda p,i:i is not None,'on')
        except Stuck as no:print('    ',no,flush=True)
        s.settle(9000);s.photo()
    if not s.flag(0x50,0x40):s.stop('the trial does not end')
@step
def prism(s):
    """what Marle's grandmother left: Melchior and the King at the shell in the treasury"""
    s.until+=60000
    if s.room()!=0x1b8:s.to(0x1b8)
    s.settle();s.until_scene(lambda p,i:p[1]>>8<=13,'up to the shell');s.settle(9000)
    for n in range(4):                                                            # first the choice (dress or helmets), then what the Sun Stone makes possible: the Rainbow and the glasses
        if not s.w[0x1006d]&0x10:break
        answer(s,23,0);print('  ',n,s.state(),'6D %02X'%s.w[0x1006d],flush=True)
    if s.w[0x1006d]&0x10:s.stop('Melchior does not finish his work')

# ---- the Lost Sanctum: two villages of the same Reptites, 65000000 B.C. (583) and 600 A.D. (585), with their woods, caves and the mountain
def marks(s):
    """the flags of the quests there: 7F0110-7F011F, 7F01B0, 7F01B1 (things carried), 7F0171"""
    return bytes(s.w[0x10110:0x10120])+bytes(s.w[0x101b0:0x101b2])+bytes([s.w[0x10171]])
def things(s):
    """everybody and everything that stands in the room and can be spoken to or taken, near ones first"""
    w=s.w;party={s.leader(),s.W(0x199),s.W(0x19b)};x,y=s.cell()
    return sorted((k for k in range(w[0x12000]) if 2*k not in party and w[0x1100+2*k] in(3,4) and w[0x1a81+2*k]&1 and s.stands(k)[0]<64),key=lambda k:abs(s.stands(k)[0]-x)+abs(s.stands(k)[1]-y))
def errands(s,way,rounds=3):
    """goes round these rooms and speaks to everybody (the first answer to every question) until a whole round brings nothing new"""
    for n in range(rounds):
        before=marks(s)
        for r in way:
            if s.room()!=r:
                s.until+=40000
                try:s.to(r)
                except Stuck as no:print('    way:',no,flush=True);continue
            s.settle(9000);f=marks(s)
            for k in things(s):
                if s.room()!=r:break
                s.until+=6000;s.patience=16;s.shy=True
                try:s.talk(k,tries=3);s.settle(9000)
                except Stuck:pass
                finally:s.patience=80;s.shy=False
            g=marks(s)
            if g!=f:s.photo()
            print('   ',n,s.state(),'new',[f'{0x110+i if i<16 else 0x1a0+i if i<18 else 0x171:X}.{b}'+('+' if g[i]>>b&1 else '-') for i in range(19) for b in range(8) if (f[i]^g[i])>>b&1],flush=True)
        if marks(s)==before:break
@quest('motherbrain')
def sanctum(s):
    """65000000 B.C.: into the hidden village, the first errands"""
    s.until+=200000;party(s,CRONO,AYLA,FROG);hop(s,6,66,13);s.settle(9000);s.photo();print('  ',s.state(),s.people(),flush=True)
    for _ in range(4):
        if s.room()>=512:break
        s.until_scene(lambda p,i:i is not None,'into the hidden place');s.settle(9000)
    s.photo();print('  ',s.state(),s.people(),flush=True)
    if s.room()!=583:s.to(583)
def waves(s,done,spots,rounds=3):
    """fights that begin at certain places of a room: goes to each spot (flag bit -> cells) whose bit is not set yet"""
    for _ in range(rounds):
        for bit,cells in spots.items():
            for c in cells:
                if done()>>bit&1:break
                s.until+=40000
                try:s.chase(c,lambda:s.fight() or done()>>bit&1) if type(c) is int else s.go(*c)      # a number: somebody who runs about
                except Stuck as no:print('    to',c,no,flush=True)
                s.settle(6000)
            print('    group',bit,'beaten' if done()>>bit&1 else 'still there',s.state(),'fights',s.fights,flush=True)
        if all(done()>>bit&1 for bit in spots):return True
    return False
@step
def reptites(s):
    """the monsters in the elders' wood (room 587): six groups, each at its place (its script, objects 8 and 13)"""
    s.until+=100000;s.to(587);s.settle(20000);s.photo()
    ok=waves(s,lambda:s.w[0x10117],{0:[(50,40),(50,38)],2:[(25,27),(26,24)],3:[(29,48),(30,50),22],4:[(12,56)],1:[(51,9),(51,7)],5:[(12,18),(14,20)]});s.settle(20000);s.photo();print('  ',ok,s.state(),marks(s).hex(' '),flush=True)      # 3 walks up and down (object 22) and attacks when touched; 5, their leader, comes when the others are beaten
    if not ok:s.stop(f'not all groups in the wood are beaten: {s.w[0x10117]:02X}')
def carries(s,n):
    """quest things carried and errands done, by flag number: 0x1b02 = 7F01B0 bit 2"""
    return s.w[0x10000+(n>>4)]>>(n&15)&1
def fetch(s,room,k,*flags):
    """into the room, to object k, until one of the flags is set"""
    s.until+=80000
    if s.room()!=room:s.to(room)
    s.settle(9000)
    for _ in range(4):
        if any(carries(s,f) for f in flags):break
        s.talk(k,until=lambda:any(carries(s,f) for f in flags));s.settle(20000)
    s.photo();print('  ','has' if any(carries(s,f) for f in flags) else 'NOT',[hex(f) for f in flags],s.state(),marks(s).hex(' '),flush=True)
    if not any(carries(s,f) for f in flags):s.stop(f'object {k} of room {room} does not give {[hex(f) for f in flags]}')
def chat(s,*who):
    """a word with each of these, as far as they can be reached"""
    for k in who:
        s.until+=9000
        try:s.talk(k,tries=2);s.settle(9000);s.photo()
        except Stuck as no:print('    ',no,'he at',s.cell(),flush=True)
        print('    spoke to',k,s.stands(k),marks(s).hex(' '),flush=True)
def across(s,cells,flag,tries=4):
    """over cells where a scene begins, until its flag is set"""
    for _ in range(tries):
        if carries(s,flag):break
        s.until+=40000
        try:s.until_scene(lambda p,i:i is None and cells(p[0]>>8,p[1]>>8),f'where {flag:X} begins')
        except Stuck as no:
            if not carries(s,flag):print('    ',no,flush=True)
        s.settle(20000)
    s.photo();print('  ',f'{flag:X}',carries(s,flag),s.state(),marks(s).hex(' '),flush=True)
    if not carries(s,flag):s.stop(f'the scene of {flag:X} does not begin')
@step
def reptites2(s):
    """who comes out now, and the elder in the village; all the errands they have"""
    for r in(587,583):
        s.until+=60000;s.to(r);s.settle(20000);s.photo();print('  ',s.state(),things(s),marks(s).hex(' '),flush=True)
    across(s,lambda x,y:x==32 and 16<=y<=31,0x1113)                               # the voice from the house: the scene begins in column 32
    chat(s,9,10,11,13,14,8,12)
@step
def goldsand(s):
    """golden sand from the meadow of the Great Southern Swamp, and onto the young tree in the elders' wood"""
    fetch(s,576,9,0x1b00);fetch(s,587,48,0x1124)
def ages_out(s):
    """out of the hidden place by its light"""
    s.until+=120000;s.to(653 if s.room() in(583,576,587,584,532,533,534,535,578,579,580) else 654);s.settle(9000)
    for _ in range(4):
        if s.outside():break
        s.bump(8);s.settle(9000)
    if not s.outside():s.stop('the light does not take them out')
def ages(s,n):
    """out of the hidden place by its light and with the Epoch to the same place in the other age: 6 = 65000000 B.C., 4 = 600 A.D."""
    s.until+=120000;s.to(653 if s.room() in(583,576,587,584,532,533,534,535,578,579,580) else 654);s.settle(9000)
    for _ in range(4):
        if s.outside():break
        s.bump(8);s.settle(9000)                                                 # the light asks when he touches it; the first answer is Yes
    if not s.outside():s.stop('the light does not take them out')
    hop(s,n,*((66,13) if n==6 else (57,13)));s.settle(9000)
    if s.room() in(653,654):s.to(583 if n==6 else 585);s.settle(9000)
    s.photo();print('  ',s.state(),marks(s).hex(' '),flush=True)
def stage(s):return s.w[0x10118]                                                   # 7F0118: how far they are with the village of 600 A.D.
def want_stage(s,n):
    s.photo();print('  ','stage',stage(s),s.state(),marks(s).hex(' '),flush=True)
    if stage(s)<n:s.stop(f'the village of 600 A.D. is at stage {stage(s)}, not {n}')
@step
def reptites600(s):
    """the village in 600 A.D.: the elder's contract"""
    ages(s,4);s.settle(20000);want_stage(s,1)
@step
def wood600(s):
    """the monsters in the wood there: five groups; the reward"""
    s.until+=100000;s.to(589);s.settle(9000)
    ok=waves(s,lambda:s.w[0x1011c],{0:[(56,40),(56,38)],2:[(25,27),(26,24)],3:[(11,56),(12,58)],4:[(12,20),(14,21)],1:[(53,10),13]});s.settle(20000);s.photo();print('  ',ok,s.state(),marks(s).hex(' '),flush=True)
    want_stage(s,2);s.to(585);s.settle(20000)
    if stage(s)<3:
        try:s.until_scene(lambda p,i:i is None and p[0]>>8<=55 and 13<=p[1]>>8<=18,'where they are awaited')
        except Stuck as no:print('    ',no,flush=True)
        s.settle(20000)
    want_stage(s,3)
@step
def goldhammer(s):
    """the golden tree is gone; after the ogan with the Golden Hammer"""
    s.until+=60000;s.to(589);s.settle(9000)
    across(s,lambda x,y:14<=x<=31 and 10<=y<=14,0x11b3);across(s,lambda x,y:18<=x<=34 and 47<=y<=51,0x1b01)
GOLD=lambda s:int.from_bytes(bytes(s.w[0x2c53:0x2c56]),'little')
@step
def hammer65(s):
    """back in 65000000 B.C.: the Golden Hammer for 100,000 G, the mother of the sick girl, the Nu who guards Mount Emerald"""
    g=GOLD(s);ages(s,6);fetch(s,583,9,0x1101);print('    gold',g,'->',GOLD(s),flush=True)
    if GOLD(s)-g!=100000:s.stop('the 100,000 G are not there')
    fetch(s,583,10,0x1102);fetch(s,532,9,0x11c7)
@step
def prismastone(s):
    """up to the peak for the Prismastone; the sick girl; the one who loves gems; into the sanctuary with it"""
    fetch(s,535,9,0x1b02);fetch(s,583,10,0x1103);fetch(s,583,14,0x1104);fetch(s,584,8,0x11f6)
@step
def errands600(s):
    """600 A.D.: the bridge builder, the lonely figure; the keeper lets nobody into the sanctuary without the Reptmark from the wood; the Prismastone taken out there"""
    ages(s,4);fetch(s,585,14,0x1190);fetch(s,585,9,0x1192);chat(s,12,10,11,13,8);want_stage(s,4)
    fetch(s,589,8,0x1b04);fetch(s,585,8,0x11a7);fetch(s,586,8,0x1b02)
@step
def vines(s):
    """the steel ingot from the thicket; the Nu makes way; the broken ladder; vines"""
    s.until+=60000;s.to(581);s.settle(9000);s.press(25,3,'UP',until=lambda:carries(s,0x1b07));s.settle(9000);s.photo();print('   steel',carries(s,0x1b07),marks(s).hex(' '),flush=True)
    if not carries(s,0x1b07):s.stop('no steel ingot in the box')
    fetch(s,536,18,0x11d0);across(s,lambda x,y:28<=x<=30 and 42<=y<=45,0x1156);fetch(s,577,8,0x1b10)
    s.until+=100000;s.to(536);s.settle(9000);across(s,lambda x,y:28<=x<=30 and 42<=y<=45,0x11e7)      # it cannot be hung from below: into another age
@step
def saintstone(s):
    """65000000 B.C.: the hammer borrowed again, godwood, the second Prismastone beside the first: the Saintstone; the gem lover; up to the peak with it, into the sun; the new ladder"""
    ages(s,6);fetch(s,583,9,0x1b01);fetch(s,587,49,0x1b06);fetch(s,584,9,0x1b03);fetch(s,583,14,0x1105);fetch(s,583,12,0x1710)
    s.until+=100000;s.to(535);s.settle(9000);across(s,lambda x,y:y<=11,0x1125)
    s.until+=60000;s.to(532);s.settle(9000);across(s,lambda x,y:x>=25 and 33<=y<=34,0x11b5)
@step
def builder(s):
    """600 A.D.: the three things for the bridge builder; up the new ladder to the Nu who has waited for so long; the stone shines after ages in the sun"""
    ages(s,4);fetch(s,585,14,0x11a3);s.until+=100000;s.to(538);s.settle(20000);across(s,lambda x,y:True,0x11a4);fetch(s,539,8,0x1b05)
def summit(s,room,done,rounds=6):
    """on foot to a room where a fight and a scene begin by themselves"""
    for _ in range(rounds):
        if done():return True
        s.until+=90000
        if s.room()!=room:s.to(room)
        s.settle(20000)
        if done():return True
        try:s.until_scene(lambda p,i:False,'where the fight begins')
        except Stuck as no:print('    ',no,flush=True)
        s.settle(20000)
    return done()
@step
def darkcave(s):
    """65000000 B.C.: with its light through the dark cave behind the swamp; the monsters there plan an attack; the elder"""
    ages(s,6);fetch(s,583,13,0x1106);s.until+=60000;s.to(578);s.settle(9000)
    across(s,lambda x,y:x<=4 and 2<=y<=9,0x1130);s.until+=60000;s.to(540);s.settle(9000)
    across(s,lambda x,y:5<=x<=11 and 15<=y<=16,0x1110)                            # the monsters' talk, the fight, and at once the elder in the village
@step
def army(s):
    """down through the lair to the leader of the monsters, and the thanks of the village"""
    s.until+=200000;s.to(578);s.settle(9000)
    for _ in range(8):                                                             # fights on the way
        if s.room()!=578:break
        try:s.until_scene(lambda p,i:i is None and p[0]>>8<=4 and 2<=p[1]>>8<=9,'into the cave')
        except Stuck as no:print('    ',no,flush=True)
        s.settle(9000)
    for r in(540,541,555):s.until+=100000;s.to(r);s.settle(9000);s.photo();print('  ',s.state(),flush=True)
    across(s,lambda x,y:y<=22,0x1111)
def holds(s,item):return any(s.w[0x2400+k]==item and s.w[0x2500+k] for k in range(256))
@step
def nubridge(s):
    """600 A.D.: thanks for the befriended Nu; the neighbour misses the bridge builder; the Nu knows where he is; he hangs on the rock; the Nu helps him and gets hungry"""
    ages(s,4);fetch(s,585,9,0x1193);fetch(s,585,12,0x1194);fetch(s,538,9,0x1161)
    s.until+=100000;s.to(556);s.settle(20000);across(s,lambda x,y:x<=27,0x11d1);fetch(s,538,9,0x1153)
@step
def lunch(s):
    """a hearty lunch from the one who had asked for him; and a wish: the sweet yellow food of long ago"""
    fetch(s,585,9,0x1b11);fetch(s,556,9,0x1152)
@step
def sweetfood(s):
    """65000000 B.C.: monsters in the meadow carry it; the bridge is finished, the village celebrates"""
    ages(s,6);s.until+=100000
    s.to(576);s.settle(9000)
    for _ in range(8):                                                             # there are other monsters on the way
        if holds(s,0xf6):break
        try:s.until_scene(lambda p,i:i is None and 41<=p[0]>>8<=47 and 6<=p[1]>>8<=9,'the monsters of the meadow')
        except Stuck as no:print('    ',no,flush=True)
        s.settle(20000)
    s.photo();print('   food F6',holds(s,0xf6),s.state(),flush=True)
    if not holds(s,0xf6):s.stop('no sweet yellow food')
    ages(s,4);fetch(s,556,8,0x11a6);s.settle(20000);across(s,lambda x,y:True,0x1195)
@step
def idoltower(s):
    """news of a tower beyond the bridge; up to its top, the guardians there, the Heavenly Idols; the village's champions"""
    s.until+=100000
    if not carries(s,0x1196):s.to(589);s.settle(9000);s.to(585);s.settle(20000);across(s,lambda x,y:x<=39 and 21<=y<=31,0x1196)
    for r in(556,560,565,570,575):s.until+=150000;s.to(r);s.settle(20000);s.photo();print('  ',s.state(),flush=True)
    across(s,lambda x,y:12<=x<=18 and 18<=y<=19,0x11f3);s.until+=60000;s.leave(1);s.settle(20000);across(s,lambda x,y:True,0x1197)      # the Idols, and home at once

@quest('prism')
def genodome(s):
    """2300 A.D., the dome of the machines, with Robo: past the guard, over the belts with their fights, to the hall of the switches (100)"""
    s.until+=200000;party(s,ROBO,LUCCA,AYLA);hop(s,1,72,46);s.talk(8);s.settle(6000);s.photo();shows(s,0x3b,0x3c,0xdf)
    s.leave(1);s.settle();print('  ',s.state(),flush=True)
    if s.room()==0xf9:                                                             # the room is left as soon as he stands in row 51 (its script: 12 07 33); row 50 is above what one can walk to
        s.until_scene(lambda p,i:p[1]>>8<=51,'up the belt')
        for _ in range(60):
            if s.room()!=0xf9:break
            s.e.run(10)
        s.settle(20000);s.photo();print('  ',s.state(),flush=True)
    if s.room()==0xfa:s.talk(1,until=lambda:s.w[0x1020c]==1);s.settle();s.leave(0);s.settle(9000)
    s.photo();shows(s,0x3b,0x3c,0x3d,0x3e,0x3f,0x4e);s.need(0xd5,0x100)
def domeflags(s):print('    ',s.state(),'3B-3F',' '.join('%02X'%s.w[0x1013b+i] for i in range(5)),'4E %02X'%s.w[0x1014e],flush=True)
def hurry(s,x,y,cut=False):
    """dashes to a cell; cut: diagonally round the corners, where every picture counts"""
    if not cut:
        s.haste=True
        try:return s.go(x,y)
        finally:s.haste=False
    if s.sprint(x,y)!='there':s.stop(f'something came between on the dash to {x},{y}')
def charged(s,k,bit,x,y,cut=False):
    """takes power at the pole (object 25) and dashes to a door of light (object k, its flag in 7F013E) before it is used up"""
    for _ in range(5):
        if s.flag(0x13e,bit):return
        s.until+=20000
        s.until_scene(lambda p,i:s.flag(0x13c,0x40) or (p[0]>>8,p[1]>>8)==(25,26),'to the pole')
        for _ in range(60):
            if s.flag(0x13c,0x40):break
            s.e.run(2,'UP')
        t=s.e.frame;print('      charged',s.flag(0x13c,0x40),s.state(),flush=True)
        try:hurry(s,x,y,cut)
        except Stuck as no:print('     ',no,flush=True);continue
        for _ in range(40):                                                       # right below the panel, then up into its alcove
            d=s.W(0x1800+2*k)-s.pos()[0]
            if abs(d)<=0x10:break
            s.e.run(1,'RIGHT' if d>0 else 'LEFT')
        for _ in range(40):
            if s.flag(0x13e,bit) or not s.control():break
            s.e.run(2,'UP')
        s.settle();print('      door',k,s.state(),'ran',s.e.frame-t,'frames, still charged',s.flag(0x13c,0x40),'open',s.flag(0x13e,bit),flush=True)
    if not s.flag(0x13e,bit):s.stop(f'the door of light {k} stays shut')
def dolift(s,x,y,e):
    """opens a lift (the button in front of it), into it, waits until it has arrived"""
    r=s.room();s.press(x,y,'UP',until=lambda:e in inreach(s)[1]);s.leave(e)
    for _ in range(30):
        if s.room() not in(r,0x7f) and s.control():break
        if s.room()==0x7f and s.control():                                        # the board in the lift
            try:s.talk(8,tries=3,until=lambda:s.room()!=0x7f or not s.control())
            except Stuck:pass
        s.e.run(30);s.settle(9000)
    s.photo();print('     lift',s.state(),flush=True)
def lead(s,k,done,*way):
    """goes on in short stretches and waits until somebody who follows (object k) is near again; at the end of the way until done(). He follows in a straight line and gets caught at walls: then back to him, and on from there one cell after the other. Begins at the place nearest to him"""
    off=lambda x,y:(lambda a,b:abs(a-x)+abs(b-y))(*s.stands(k));follows=lambda:s.w[0x10218]==1      # script variable 12: he comes along; after a fight he is at home again
    def near(n,ok):
        for _ in range(n):
            if ok() or done():return True
            s.e.run(6)
    way=way[min(range(len(way)),key=lambda i:off(*way[i])):]
    for i,(x,y) in enumerate(way):
        by=lambda:off(*s.cell())<=4;ok=(lambda:False) if i==len(way)-1 else by       # he stops about three cells behind
        s.go(x,y)
        for t in range(4):
            if near(90,ok) or not follows():break
            a,b=s.stands(k);print('      it does not come after',(x,y),(a,b),'back to it',flush=True)
            try:s.walk(lambda p,i:abs((p[0]>>8)-a)+abs((p[1]>>8)-b)<=2,what='back to it')
            except Stuck as no:print('      ',str(no)[:150],flush=True)
            f=s.floor();cells=[]
            for _,(tx,ty,_) in f.way(s.pos(),lambda p,i:(p[0]>>8,p[1]>>8)==(x,y)) or ():
                if (tx>>8,ty>>8) not in cells[-1:]:cells.append((tx>>8,ty>>8))
            for c in cells:
                s.go(*c)
                if not near(40,by) or not follows():break
            s.go(x,y)
        if done() or not follows():return
@step
def dolls(s):
    """the hall of the switches: three doors of light, the robot that makes way for its like, two dolls"""
    s.until+=300000
    s.shy=True                                                                     # no trying of doors here: some are lifts
    s.press(23,27,'UP',until=lambda:s.flag(0x13d,0x80));s.settle();domeflags(s)         # opens the way to the pole
    for x,y in((25,18),(9,15)):s.go(x,y);s.settle()                                # the enemies on the ways first
    s.press(26,18,'UP',until=lambda:s.flag(0x13d,2));s.settle();s.photo();domeflags(s)
    for x,bit in((11,0x10),(15,0x40)):s.press(x,6,'UP',until=lambda:s.flag(0x13d,bit));s.settle()      # of three buttons the left and the right one open the alcove
    s.photo();domeflags(s)
    charged(s,27,4,9,15);s.photo();domeflags(s)
    s.talk(23,until=lambda:s.flag(0x13c,4));s.settle();s.photo();domeflags(s);want(s,0x3c,4,'no first doll')
    dolift(s,39,42,3)                                                             # down, round by 80 and 10B, up with the other lift: there is the switch of the belt
    s.leave(2);s.settle(9000);print('    ',s.state(),flush=True);s.to(0x10b);s.settle(9000);s.photo();print('    ',s.state(),flush=True)
    dolift(s,55,32,next(i for i,e in enumerate(exits(0x10b)) if e[4]==0x7f));domeflags(s)
    s.press(32,10,'UP',until=lambda:s.flag(0x13d,4));s.settle();s.photo();domeflags(s)       # turns the belt upwards
    s.press(40,18,'UP',until=lambda:s.flag(0x13d,8));s.settle();domeflags(s)       # and the door back into the hall
    charged(s,28,2,25,18,True);s.photo();domeflags(s)
    for x,y in((43,43),(8,41)):s.go(x,y);s.settle()                               # the last fights on the way, before the robot comes along
    domeflags(s)
    for _ in range(3):                                                            # the robot follows him, but runs home when a fight begins on the way
        if s.flag(0x13c,0x80):break
        s.until+=40000;s.talk(8,until=lambda:s.w[0x10218]==1);s.settle();s.photo();domeflags(s)
        lead(s,8,lambda:s.flag(0x13c,0x80),(21,13),(21,19),(28,19),(33,19),(34,23),(34,27),(35,31),(40,33),(43,35),(43,40),(41,44),(35,44),(29,44),(23,44),(18,44),(12,45),(8,45),(8,41),(8,38),(8,36))
        s.settle();s.photo();domeflags(s)
    want(s,0x3c,0x80,'the robot does not make way')
    s.talk(22,until=lambda:s.flag(0x13c,2));s.settle();s.photo();domeflags(s);want(s,0x3c,2,'no second doll')
@step
def motherbrain(s):
    """Atropos, the two dolls in their places, Mother Brain"""
    s.until+=300000
    dolift(s,39,42,3);domeflags(s)
    s.need(0xd5,0x10c);s.photo();s.nudge=True                                      # Atropos: after "Tell them, Prometheus" the scene waits for one more press of A, as in the original
    for k,bit in((10,0x10),(11,0x20)):
        for _ in range(4):
            if s.flag(0x13c,bit):break
            try:s.talk(k,until=lambda:s.flag(0x13c,bit))
            except Stuck as no:print('    ',no,flush=True)
            s.settle(9000);s.photo();domeflags(s)
    s.nudge=False;want(s,0x3c,0x30,'the dolls do not stand in their places')
    for _ in range(6):
        if s.flag(0x13b,0x10) or s.outside():break
        s.until_scene(lambda p,i:p[1]>>8<=13,'up to Mother Brain');s.settle(20000);s.photo();domeflags(s)
    s.settle(9000);s.photo();print('  ',s.state(),flush=True);want(s,0x3b,0x10,'Mother Brain is still there')
# ---- the Dimensional Vortex: from three ages, each time five of eight rooms in one of eight orders (7F0120, one bit), a hub, a Shade
OUT={597:lambda x,y:x>56 and y==1,632:29,633:lambda x,y:y==121,634:27,635:14,636:26,637:lambda x,y:y<=51,638:lambda x,y:x<5 and y==3,660:9,
 639:lambda x,y:x<=10 and y==0,640:lambda x,y:x>=10 and y<=4,641:lambda x,y:x>=7 and y==3,642:14,643:lambda x,y:17<=x<=18 and y==2,644:lambda x,y:x==31 and y<=5,598:8,599:lambda x,y:x>=5 and y==5,
 596:lambda x,y:y==63,625:23,626:15,627:28,628:lambda x,y:y==47,629:lambda x,y:x==31 and y<=9,630:20,631:lambda x,y:y==3}      # where each room lets them out: a place, or somebody to touch (their scripts)
FIRST={627:((24,0x2c8,2),(46,0x2c8,8),(36,0x2c8,4))}                                 # what has to be done before: whom to speak to, and the bit in a script variable that shows it (the palace: two levers, then the one in the hall)
def outof(s,room,tries=10):
    """out of a room of the Vortex by its own way"""
    way=OUT.get(room)
    if room==632:s.never[632]={s.stands(k) for k in range(20,29)}                    # invisible, and they throw one back: round them
    for k,at,bit in FIRST.get(room,()):
        for _ in range(8):
            if s.room()!=room or s.w[0x10000+at]&bit:break
            s.until+=60000
            try:s.talk(k,tries=4,until=lambda:s.w[0x10000+at]&bit)
            except Stuck as no:print('      ',str(no)[:150],flush=True)
            s.settle(20000)
        print('       ',k,'done' if s.w[0x10000+at]&bit else 'NOT done',s.state(),flush=True)
    for _ in range(tries):
        if s.room()!=room:return True
        s.until+=60000
        try:
            if way is None:s.settle(9000);s.until_scene(lambda p,i:i is not None,'any way out')
            elif type(way) is int:s.bump(way)
            else:s.until_scene(lambda p,i:i is None and way(p[0]>>8,p[1]>>8),'the way out')
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    return s.room()!=room
VORTEX3=(75,23)                                                                     # 12000 B.C.
def quiz(s):
    """room 599: four keepers with a question each (one of eight, drawn anew); the answers are tried from the same moment, the first wrong one is suffered to its end"""
    for k in(8,9,10,11):
        for _ in range(3):
            if s.room()!=599:s.stop(f'not in the room of questions but in {s.room()}')
            s.until+=60000;n0=s.w[0x10128];b=s.e.save();right=None
            for n in range(4):
                s.e.load(b);s.e.run(1);answer(s,k,n)
                if s.room()==599 and s.w[0x10128]>n0:right=n;break
                if not getattr(s,'punished',False):
                    s.punished=True;print('    wrong answer: room',s.room(),s.state(),flush=True)
                    for _ in range(8):
                        if s.room()!=600:break
                        s.until+=60000
                        try:s.until_scene(lambda p,i:i is not None,'out of the Hall of Punishment')
                        except Stuck as no:print('     ',str(no)[:120],flush=True)
                        s.settle(20000);s.photo()
                    print('    after the punishment: room',s.room(),s.state(),flush=True)
            print('    keeper',k,'question',s.w[0x10129],'right answer',right,'progress',s.w[0x10128],flush=True)
            if right is not None:break
        else:s.stop(f'keeper {k} accepts no answer')
def through_vortex(s,hub,bit,end):
    """from the first room (595, 661, 662) by the order of this bit to the hub before the Shade"""
    if s.room()!=hub:s.stop(f'not in {hub} but in {s.room()}')
    s.w[0x10120]=1<<bit;print('  order',bit,flush=True)                              # the die is cast by the test
    if s.room()==hub:s.until_scene(lambda p,i:i is None and 11<=p[0]>>8<=12 and p[1]>>8==7,'into the Vortex');s.settle(20000)
    for _ in range(12):
        r=s.room();s.photo();print('   ',r,s.state(),'120 %02X'%s.w[0x10120],flush=True)
        if r==end:return
        if r==599:quiz(s)
        if not outof(s,r):s.stop(f'no way out of room {r}')
    s.stop(f'the Vortex does not end in {end}')
@quest('idoltower')
def vortex1(s):
    """1000 A.D.: the Vortex after an ending has been seen (7F01FB as the completion screen sets it), the first order"""
    s.until+=200000;s.w[0x101fb]|=0x45;ages_out(s);party(s,CRONO,MARLE,LUCCA);hop(s,3,30,16);s.settle(9000);s.photo();print('  ',s.state(),flush=True)
    through_vortex(s,595,1,601)
def back_out(s,x,y):
    """from the hub before the Shade by the light to the world map and into the Vortex once more"""
    s.until+=60000
    for _ in range(4):
        if s.outside():break
        s.talk(8);s.settle(9000)
    if not s.outside():s.stop('the light does not take them out')
    s.photo();s.visit(x,y);s.settle(9000)
@step
def vortex1b(s):
    """out again and by another order through the rooms still missing"""
    back_out(s,30,16);through_vortex(s,595,0,601)
@quest('vortex1b')
def vortex2(s):
    """2300 A.D.: two orders that together have all eight rooms there"""
    s.until+=200000;s.talk(8);s.settle(9000);hop(s,1,70,41);s.settle(9000);through_vortex(s,661,1,663);back_out(s,70,41);through_vortex(s,661,3,663)
@quest('vortex1b')
def vortex3(s):
    """12000 B.C.: the same there"""
    s.until+=200000;s.talk(8);s.settle(9000);hop(s,5,*VORTEX3);s.settle(9000);through_vortex(s,662,3,664);back_out(s,*VORTEX3);through_vortex(s,662,5,664)
def place(s,cells,what,to=None):
    """onto cells where the room's script takes over, through fights on the way, until he is in another room"""
    r=s.room()
    for _ in range(12):
        if s.room()!=r:break
        s.until+=60000
        try:s.until_scene(lambda p,i:i is None and cells(p[0]>>8,p[1]>>8),what)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    s.photo();print('   ',what,s.state(),'123 %02X 124 %02X 12A %02X 122 %02X'%(s.w[0x10123],s.w[0x10124],s.w[0x1012a],s.w[0x10122]),flush=True)
    if s.room()==r or to and s.room() not in (to if type(to) is tuple else (to,)):s.stop(f'{what}: in room {s.room()}')
def way_out(s,number,to):
    """by the map's own exit"""
    s.until+=90000;s.leave(number);s.photo();print('    exit',number,s.state(),flush=True)
    if s.room()!=to:s.stop(f'exit {number} led to {s.room()}, not {to}')
def treasure(s,k,flag):
    """a chest or find of the Vortex: object k, seen by its flag"""
    s.until+=60000
    for _ in range(4):
        if carries(s,flag):break
        try:s.talk(k,tries=6,until=lambda:carries(s,flag))
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    s.photo();print('    find',k,'taken' if carries(s,flag) else 'NOT taken',s.state(),flush=True)
def into(s,k,to):
    """into the gate k, through the fights before it"""
    for _ in range(12):
        if s.room()==to:break
        s.until+=60000
        try:s.bump(k)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    s.photo();print('    gate',k,s.state(),flush=True)
    if s.room()!=to:s.stop(f'gate {k} led to {s.room()}, not {to}')
def stand(s,most=1500):
    """a fight with blows no hit points hold out against (the Crimson Shade's fire below half her points: 1200 to 1500, by the DS's own numbers; a player wears Red Mail or Ruby Vests): AID, the party has 9000
    meanwhile, as in endings.py. Techs and blows in turn, the last tech in the list"""
    w=s.w;on=lambda:s.w[0x12000]!=s.count(s.room()) and any(0<s.W(0x5e30+0x80*q)<=9000 for q in range(3));H=lambda:[s.W(0x5fb0+0x80*q) for q in range(8) if w[0xaf0d+q]!=0xff];t0=s.e.frame;s.fights+=1;s.book();low=99999
    for n in range(most):
        if not on():break
        for q in range(3):
            if 0<s.W(0x5e30+0x80*q)<=9000:w[0x5e30+0x80*q:0x5e36+0x80*q]=(9000).to_bytes(2,'little')*2+(99).to_bytes(2,'little');w[0x5e4b+0x80*q]=0      # confused, blind, poisoned: cured, as with a Panacea (two confused ones hit each other for ever, 2026-12-31)
        low=min(low,min(s.W(0x5e30+0x80*q) for q in range(3)))
        tech=n%3<2 and len([x for x in H() if x>1])>1                               # the last one with blows only: the Eggsterminator takes in what the techs give
        if not s.hand(1 if tech else 0):s.e.run(20);continue
        for k in ['A']+(['DOWN']*7 if tech else [])+['A','A']:s.e.tap(k,wait=6)
        if n%60==59:print('      foes',H(),s.e.frame-t0,flush=True);s.photo()
    for q in range(7):
        if s.W(0x2603+0x50*q)>999:w[0x2603+0x50*q:0x2607+0x50*q]=(999).to_bytes(2,'little')*2
    s.e.run(30);print('      fight',s.room(),'over' if not on() else 'NOT over',s.e.frame-t0,'frames',flush=True)
def arm(s):
    """AID: weapons of the end of the game (Shiva Edge, Valkerye, Wonder Shot) for the three who still carry their first ones; the rest have theirs from the story's chests"""
    for q,v in ((0,0x0e),(1,0x19),(2,0x28)):
        if s.w[0x2629+0x50*q] in(0x01,0x11,0x1f):s.w[0x2629+0x50*q]=v
def chamber(s):
    """645, the castle: down from the landing, to the door in the middle, which opens for who stands before it, and in"""
    s.go(42,58);s.e.run(24,'UP');s.settle(9000);s.photo();s.until_scene(lambda p,i:i is None and p[1]>>8==51 and 35<=p[0]>>8<=46,'into the chamber')
def hall(s,boss,bit):
    """624, 665, 666: up the hall, one of the party is drawn on alone, and the fight with the Shade"""
    arm(s);win=s.win;s.win=lambda limit=6000:stand(s) if s.room()==647 else win(limit)
    place(s,lambda x,y:22<=x<=29 and y<=1,'up the hall')                       # the talk, the fight and the scene after it may all lie in this one call
    print('     boss room',boss,'now',s.state(),flush=True)
    for _ in range(6):
        if carries(s,0x1220+bit) and s.outside():break
        s.until+=90000;s.settle(20000)
        if s.room()==boss and s.control():                                       # he may have to walk up to the other one
            try:
                if boss==645:chamber(s)
                else:s.bump(8)
            except Stuck as no:print('      ',str(no)[:150],flush=True)
            s.settle(20000)
        s.photo();print('    ',s.state(),'122 %02X'%s.w[0x10122],flush=True)
    s.win=win
    if not carries(s,0x1220+bit):s.stop('the Shade is not beaten')
@quest('vortex1b')
def shade1(s):
    """1000 A.D., behind 601: the crater with its two switches, room 655 and the hall 624, the first Shade (646)"""
    s.until+=300000;s.settle(9000);s.bump(10);s.settle(9000);s.photo();print('  ',s.state(),flush=True)
    place(s,lambda x,y:x in(11,12) and y in(6,7),'up to the crater',(610,611))
    if s.room()==610:
        treasure(s,19,0x1232);way_out(s,1,614);way_out(s,1,615);treasure(s,18,0x1233)
        place(s,lambda x,y:x in(13,14) and y==2,'to the ledge with the switch',608)
        s.press(22,14,'UP');s.settle(20000);s.photo();print('    switch',s.state(),'123 %02X'%s.w[0x10123],flush=True)
        if s.room()!=609:s.stop('the first switch does not work')
        place(s,lambda x,y:x in(11,12) and y in(6,7),'up again',611)
    way_out(s,3,613);s.press(7,8,'UP');s.settle(20000);s.photo();print('    ladder switch',s.state(),'123 %02X'%s.w[0x10123],flush=True)
    if not carries(s,0x1231):s.stop('the second switch does not work')
    way_out(s,0,611);way_out(s,1,614);way_out(s,0,655);into(s,8,624);hall(s,646,2)
def mountain(s):
    """12000 B.C., behind 664: up the mountain, through the clouds (604: six holes in them, each to a place of its own), 605, 606, 607 and the hall 666, the Shade (645)"""
    s.until+=300000;s.settle(9000);s.bump(10);s.settle(9000);s.photo();print('  ',s.state(),flush=True)
    way_out(s,0,603);way_out(s,1,604);b=s.e.save()
    for x,y,to in((23,10,602),(33,23,605),(13,30,602),(27,42,605),(10,52,602),(7,14,605)):     # the last one is the way on
        s.e.load(b);s.e.run(1);brace=2 if x==7 else 36 if x==33 else None        # the slope carries him down: for the two outer holes along its upper edge first, up and to the side with a dash
        for _ in range(400):
            if brace is None or s.cell()[0]==brace or not s.control():break
            s.e.run(1,'UP','LEFT' if brace<s.cell()[0] else 'RIGHT','B')
        place(s,lambda u,v:(u,v)==(x,y),f'hole {x},{y}',to)
    treasure_flags=((28,0x1240),(29,0x1241),(30,0x1242));way_out(s,1,606)
    for k,f in treasure_flags:treasure(s,k,f)
    way_out(s,1,607);into(s,8,666);hall(s,645,0)
def behind(s,x,y,number,to):
    """a door that opens to a push or to A: from the cell x, y below it up, and through the exit behind it"""
    f=lambda:bytes(s.w[0x30c0:0x70c0])
    for _ in range(6):
        s.until+=60000;s.settle(9000)
        if s.room()==to:break
        try:s.go(x,y)
        except Stuck as no:print('      ',str(no)[:150],flush=True);continue
        a=f();s.shy=True
        for i in range(8):
            s.e.run(16,'UP')
            if f()==a and s.control():s.e.tap('A',wait=24)
            if f()!=a or not s.control():break
        s.settle(9000)
        try:s.leave(number)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        finally:s.shy=False
    s.settle(9000);s.photo();print('    door at',(x,y),s.state(),flush=True)
    if s.room()!=to:s.stop(f'the door at {x},{y} led to {s.room()}, not {to}')
def sneak(s,number,most=5000):
    """past guards who walk about, to an exit (number) or a cell (x, y): looks ahead in the emulator. From each moment five steps of ten frames (four ways and waiting); a step into a guard's arms is thrown away; first the moments nearest to the exit"""
    import heapq,zlib
    f=s.floor(hidden=False);r=s.room();cell=type(number) is tuple;goal=[number] if cell else [c for c,i in f.exit.items() if i==number];way=f.way(s.pos(),lambda p,i:i is None and (p[0]>>8,p[1]>>8)==number if cell else i==number)
    if way is None:print('      no way to',number,'even without guards',flush=True);return False
    line=[s.cell()]+[(q[0]>>8,q[1]>>8) for _,q in way];left={c:len(line)-i for i,c in enumerate(line)};known={}
    def far(c):
        """how far it is from this cell to the exit: along the way without guards"""
        if c not in known:known[c]=min(abs(c[0]-x)+abs(c[1]-y)+v/2 for (x,y),v in left.items())
        return known[c]
    e=s.e;n=0;t0=e.frame;todo=[(far(s.cell()),0,zlib.compress(bytes(e.save()),1),0)];seen=set();best=999
    while todo and n<most:
        d,_,z,t=heapq.heappop(todo);b=zlib.decompress(z)
        for k in(*DIR,None):
            e.load(b);n+=1;out=False
            for _ in range(10):
                e.run(1,*((k,'B') if k else ()))
                if s.room()!=r or not s.control():out=True;break
            if out:
                near=min(abs(s.cell()[0]-x)+abs(s.cell()[1]-y) for x,y in goal)
                if near>2:continue                                              # caught
                for _ in range(90):
                    if s.room() not in(r,0) and s.control():break
                    e.run(5)
                if s.room() not in(r,619):print('      past the guards after',n,'steps tried,',t+1,'taken',flush=True);return True
                continue
            c=s.cell();v=far(c)
            if cell and c==number:print('      past the guards after',n,'steps tried,',t+1,'taken',flush=True);return True
            key=(s.pos()[0]>>7,s.pos()[1]>>7,(t+1)//3)
            if key in seen:continue
            seen.add(key);best=min(best,v);heapq.heappush(todo,(v+(t+1)*.15,n,zlib.compress(bytes(e.save()),1),t+1))
    print('      no way past the guards, nearest',best,'steps tried',n,flush=True);e.load(zlib.decompress(todo[0][2]) if todo else b);return False
def past_lights(s,number,to):
    """618: along the corridor with the searchlights; who is seen has to fight in 619 and stands in the corridor again"""
    for _ in range(12):
        if s.room()==to:break
        s.until+=90000
        try:
            if s.room()==619:s.settle(20000);s.leave(0)
            elif not sneak(s,number):s.leave(number)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    s.photo();print('    past the lights',s.state(),flush=True)
    if s.room()!=to:s.stop(f'the corridor led to {s.room()}, not {to}')
def code(s,k,keys,flag):
    """a terminal that wants a code: yes, then the buttons one after the other"""
    for _ in range(4):
        if carries(s,flag):break
        s.until+=30000;s.settle(9000);s.reach(k);s.e.run(3,s.towards(k,0x260));s.e.tap('A',wait=10);seen=False
        for _ in range(12):                                                     # texts and the question, slowly: an A too many counts as the first button of the code
            s.e.run(60);s.e.tap('A',wait=40)
            if seen and not s.w[0x126]:break
            seen=seen or bool(s.w[0x126])
        s.e.run(20);s.photo()
        for q in keys:s.e.run(5,q);s.e.run(48)
        s.e.run(100)
        s.photo();s.settle(20000)
    s.photo();print('    code','accepted' if carries(s,flag) else 'REFUSED',s.state(),flush=True)
    if not carries(s,flag):s.stop('the code is refused')
def pad(s,k,x,y):
    """621: onto a pad that carries him to x, y, round all the others"""
    s.never[621]={(u+i,v+j) for q in range(8,23) if q!=k for u,v in [s.stands(q)] if u<64 for i in(-1,0) for j in(-1,0)}-{s.cell()}
    for _ in range(6):
        if abs(s.cell()[0]-x)+abs(s.cell()[1]-y)<5:break
        s.until+=60000
        try:s.bump(k)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        s.settle(20000)
    s.photo();print('    pad',k,s.state(),flush=True)
    if s.room()!=621 or abs(s.cell()[0]-x)+abs(s.cell()[1]-y)>7:s.stop(f'pad {k} led to {s.cell()}')
@quest('vortex3')
def shade3(s):
    """the third Shade, from the hub"""
    mountain(s)
def lab(s):
    """2300 A.D., behind 663: the laboratory. The code (a note says LLAB and "things that are round": B A L L) opens the lock and locks the party in; the other three go through the
    pads of 621 to the terminal in 622; then on to 623, the hall 665 and the Shade (647)"""
    s.until+=300000;s.settle(9000);s.bump(10);s.settle(9000);s.photo();print('  ',s.state(),flush=True)
    way_out(s,0,617);behind(s,6,6,2,618);past_lights(s,2,620);code(s,8,('B','A','L','L'),0x12A0);way_out(s,0,618)
    past_lights(s,0,617);print('    the others',s.state(),'12A %02X'%s.w[0x1012a],flush=True)
    behind(s,59,10,1,621);pad(s,8,16,23);pad(s,10,26,16);treasure(s,30,0x12E0);b=s.e.save()
    for k in range(17,23):
        if s.stands(k)[0]<64 and 25<=s.stands(k)[0]<=37 and 16<=s.stands(k)[1]<=22:pad(s,k,8,29)
    pad(s,8,16,23);pad(s,11,22,8);pad(s,12,57,16);pad(s,14,43,20);s.never.pop(621,None);behind(s,42,12,1,622)
    s.until+=90000;s.talk(8);s.settle(20000);s.photo();print('    the terminal',s.state(),'12A %02X'%s.w[0x1012a],flush=True)
    for _ in range(8):                                                          # the last door is at 3,25: to the place before it, past the drones
        s.until+=90000;s.settle(20000)
        if s.room()==619:s.leave(0);s.settle(9000)
        if s.room()==618 and sneak(s,(3,27),9000):break
    behind(s,3,26,1,623);into(s,17,665);hall(s,647,1)
@quest('vortex2')
def shade2(s):
    """the second Shade, from the hub"""
    lab(s)
@quest('shade1')
def shades(s):
    """all three in one game: after the first Shade the other two parts of the Vortex, each by one order"""
    s.until+=300000;hop(s,1,70,41);s.settle(9000);through_vortex(s,661,1,663);lab(s);print('  two Shades',s.state(),'1FA %02X 122 %02X'%(s.w[0x101fa],s.w[0x10122]),flush=True)
    s.until+=300000;hop(s,5,*VORTEX3);s.settle(9000);through_vortex(s,662,3,664);mountain(s);print('  three Shades',s.state(),'1FA %02X 122 %02X'%(s.w[0x101fa],s.w[0x10122]),flush=True)
def points(s,want=80):
    """silver points won in the games of the fair, starting in room 5: the bell (1), a race with a tip (20), the drinking contest (5), and Gato (15) until there are enough"""
    P=lambda:s.W(0x10052);say=lambda what,n:print('   ',what,'+%d'%(P()-n),'now',P(),s.state(),flush=True)
    s.until+=60000;n=P();s.doors=lambda:False                                      # somebody in the way here is a passer-by: wait, do not look for a door
    for _ in range(6):                                                         # the bell: he steps back and forth (script variable 14 counts the steps) until A is pressed; it rings from the farthest point only, 21 steps
        try:
            s.go(5,36);s.e.run(24,'UP');s.e.tap('A',wait=20)                       # from below, looking up (the script asks which way he looks)
            for _ in range(4000):
                if s.control():break
                if s.w[0x10228]>=0x15:s.e.run(3,'A');break
                s.e.run(1)
            s.settle(9000)
        except Stuck as no:print('      ',str(no)[:150],flush=True)
        if P()>n:break
    s.photo();say('bell',n);won=lambda:s.w[0x10232]&1
    for t in range(12):                                                        # one race in four is won
        s.until+=90000;n=P();s.talk(12);s.settle(9000);s.photo()
        for _ in range(400):
            s.e.run(20)
            if s.w[0x1021c]==0 and won():break
        s.talk(12);s.settle(9000);s.photo()
        if P()>n:break
    say(f'race, tip {t+1}',n);s.leave(1);s.settle(9000)
    if s.room()!=0x1b7:s.stop('not in the tent')
    for _ in range(3):
        s.until+=60000;n=P();s.reach(27);s.e.run(3,s.towards(27,0x260));s.e.tap('A',wait=6)
        for _ in range(900):                                                   # as fast as he can: A up and down
            s.e.run(1,'A');s.e.run(1)
            if s.control() and P()>n:break
        s.settle(9000);s.photo()
        if P()>n:break
    say('drinking contest',n)
    for t in range(9):
        if P()>=want and t:break
        s.until+=90000;n=P();s.leave(2);s.settle(9000);s.talk(8)
        for _ in range(100):                                                   # two seconds between his song and the fight
            if s.fight():break
            s.e.run(4)
        s.settle(20000);s.photo();s.e.run(60);say('Gato',n);s.leave(0);s.settle(9000)
    s.__dict__.pop('doors',None)
    if P()<want:s.stop(f'only {P()} silver points')
def box(s,room,k,a,bit,*things,leave=False):
    """a box shut by the pendant's force: object k, opened (or left alone: the second answer) when 7F0000+a has this bit; things: the DS's item numbers that must be in the bag then"""
    import foes
    if s.room()!=room:s.to(room)
    s.until+=90000;s.settle(9000);bag=lambda i:sum(s.w[0x2500+q] for q in range(256) if s.w[0x2400+q]==i);I=[foes.item(v) for v in things];n=[bag(i) for i in I]
    if s.flag(a,bit):s.stop(f'box {k} of room {room:X} is open before he came')
    s.pick=int(leave)
    try:
        for _ in range(4):
            if s.flag(a,bit):break
            s.talk(k,until=lambda:s.flag(a,bit));s.settle(9000);s.e.run(120);s.settle(9000)      # some give the thing a moment after the mark, while he can walk already
    finally:s.pick=0
    s.photo();m=[bag(i) for i in I];print(f'    box {k} of {room:X}','left alone' if leave else 'taken',s.flag(a,bit),'items',[f'{i:02X}: {x} to {y}' for i,x,y in zip(I,n,m)],s.state(),flush=True)
    if not s.flag(a,bit) or any(y<=x for x,y in zip(n,m)):s.stop(f'box {k} of room {room:X}')
def coffers(s):
    """every treasure chest of this room that is still shut"""
    import chests
    for k,(x,y,_,_) in chests.snes_chests(s.room()):
        done=lambda:s.w[0x10001+(k>>3)]>>(k&7)&1
        if done():continue
        s.until+=30000
        for dx,dy,d in((0,1,'UP'),(-1,0,'RIGHT'),(1,0,'LEFT'),(0,-1,'DOWN')):
            try:s.press(x+dx,y+dy,d,until=done)
            except Stuck as no:print('      ',str(no)[:120],flush=True)
            if done():break
        s.settle(9000);s.photo();print(f'    chest {k} at {x},{y}','opened' if done() else 'NOT opened',flush=True)
        if not done():s.stop(f'chest {k} at {x},{y} of room {s.room():X}')
def column(s,x,y,to):
    """End of Time: into the light column in the cell x, y, which asks where to"""
    s.go(x,y)
    for _ in range(40):
        if s.room()==to:break
        s.e.run(8,'A');s.e.run(20)
    if s.room()!=to:s.stop(f'the light column at {x},{y} does not lead to {to:X}')
    s.enter_wait();s.settle(9000);s.photo()
@quest('motherbrain')
def boxes(s):
    """what the pendant opens: the black boxes. 600 A.D.: the thing is left in; the two boxes without a question are opened"""
    s.until+=200000
    hop(s,4,25,19);box(s,0x75,12,0x14a,0x40,leave=True)
    hop(s,4,21,53);box(s,0x9a,13,0x1d2,1,leave=True);box(s,0x9a,14,0x1d2,2,leave=True)
    hop(s,4,77,43);box(s,0x44,16,0x1a6,8,leave=True);box(s,0x46,16,0x1a6,0x10,leave=True);box(s,0x46,17,0x1a6,0x20,leave=True);outruins(s)
    hop(s,4,17,17);box(s,0x77,62,0x1d2,0x80,0x4013)
    hop(s,4,44,33);box(s,0xa4,25,0x79,1,0x300a)
@step
def betterboxes(s):
    """1000 A.D.: the same boxes, the things in them have grown better"""
    s.until+=200000
    hop(s,3,25,19);box(s,0xc,17,0x14a,0x20,0x1019)
    hop(s,3,42,28);s.to(0x2f);s.settle(9000);s.leave(4);s.settle(9000);box(s,0x2f,12,0x1a0,4,0x300b,0x3007)
    hop(s,3,21,53);box(s,0x33,9,0x1d1,0x40,0x1017);box(s,0x33,10,0x1d1,0x80,0x1018)
    hop(s,3,77,43);box(s,0x44,16,0x1a9,0x20,0x1013);box(s,0x46,16,0x1a9,0x40,0x0e);box(s,0x46,17,0x1a9,0x80,0x19);outruins(s)
@step
def firstboxes(s):
    """600 A.D. again: now the first things too"""
    s.until+=200000
    hop(s,4,25,19);box(s,0x75,12,0x14a,0x80,0x101d)
    hop(s,4,21,53);box(s,0x9a,13,0x1d3,0x10,0x101b);box(s,0x9a,14,0x1d3,0x20,0x101c)
    hop(s,4,77,43);box(s,0x44,16,0x1a6,1,0x1011);box(s,0x46,16,0x1a6,2,0x0d);box(s,0x46,17,0x1a6,4,0x1a);outruins(s)
@step
def domes(s):
    """2300 A.D.: the sealed doors of three domes, the chests behind them, and the Gate to the glade of 1000 A.D. with its box"""
    s.until+=200000
    for place,room,k,behind in(((13,27),0xd0,8,0xd1),((11,34),0xd2,17,0xd3),((27,22),0xd9,9,0xdc)):
        hop(s,1,*place);s.until+=90000
        if s.room()!=room:s.to(room)
        s.settle(9000);x,y=s.stands(k)
        if room==0xd9 and not s.flag(0xa4,0x80):                                 # the console beside it (L and R held, A) moves a piece of floor before the door
            s.lock(22,6,0xa4,0x80);s.settle(9000);s.e.run(120);s.settle(9000);s.photo();print('    the floor before the door',s.flag(0xa4,0x80),flush=True)
        if room==0xd0:s.talk(k)
        else:s.go(x,y+2);s.e.run(40,'UP');s.e.tap('A',wait=8)                        # the crest hangs high above the floor
        s.settle(9000);s.photo();s.to(behind);s.settle(9000);s.photo();print(f'    behind the sealed door of {room:X}',s.state(),flush=True)
        if s.room()!=behind:s.stop(f'the sealed door of room {room:X} does not open')
        coffers(s);s.to(room);s.settle(9000)
        if room==0xd0:                                                           # the glade in Guardia Forest: from 2300 A.D. on a fallen trunk shuts it (as in the original), the Gate of this dome leads there
            s.talk(11,until=lambda:s.room()==0x1d0);s.settle(9000);s.photo();print('    through the Gate',s.state(),flush=True)
            column(s,16,9,0x14)
            print('    through the light column',s.state(),flush=True);box(s,0x14,18,0x1d1,0x20,0x3009)
            s.talk(9,until=lambda:s.room()==0x1d0);s.settle(9000);s.photo();print('    and back',s.state(),flush=True)
            if s.room()!=0x1d0:s.stop('the Gate of the glade does not lead back')
            column(s,10,11,0xd0);s.leave(0)                                          # the Epoch still stands in 2300 A.D.
def choose(s,k,down,until):
    """speaks to object k and takes the answer that many lines below the first"""
    for _ in range(6):
        if until():break
        s.until+=30000
        if not s.reach(k):s.settle(9000);continue
        s.e.run(3,s.towards(k,0x260));s.e.tap('A',wait=60)
        for _ in range(12):                                                     # texts before the question move no hand: down first, then A
            if until() or s.control():break
            s.e.run(150);s.photo()                                               # the hand comes when the text is out
            for _ in range(down):s.e.tap('DOWN',wait=10)
            s.e.tap('A',wait=60)
        for _ in range(60):
            if until() or s.control():break
            s.e.run(20)
    s.settle(20000)
@quest('shades')
def eclipse(s):
    """the three Shades beaten: the End of Time, the bucket now leads to Time's Eclipse (591) too, Magus, the last enemy (592) and the scenes up to the ending (593, 594); t_final.py has the rest up to the title"""
    s.until+=200000;s.settle(9000);s.board();s.pick=1                                    # Get off
    try:era(s,0)
    finally:s.pick=0
    s.settle(20000)
    s.photo();print('  ',s.state(),s.people(),flush=True)
    s.talk(28,until=lambda:s.w[0x1010a]>=2);s.settle(20000);s.photo();print('  the old man, who called',s.state(),'7F010A',s.w[0x1010a],flush=True)      # he tells of Time's Eclipse; before that the bucket knows only the Day of Lavos
    choose(s,9,1,lambda:s.room()==591);s.photo();print('  the bucket',s.state(),flush=True)
    if s.room()!=591:s.stop("the bucket does not lead to Time's Eclipse")
    s.strong=True;arm(s);seen=[];s.until+=900000;win=s.win;s.win=lambda limit=6000:stand(s,5000) if s.room()==592 else win(limit)
    def place():
        """notes every room and world map he comes through; True once the scenes after the last fight begin"""
        r=s.w[0x1016f]+512 if s.room()==0x1c0 else s.room()
        if not seen or seen[-1]!=r:seen.append(r);s.photo();print('    ',s.state(),'fights',s.fights,'ending %d'%(s.w[0x10182]&0x7f),flush=True)
        return 594 in seen
    s.stopif=place
    try:choose(s,16,0,lambda:place() or s.room()==592);s.settle(20000)
    finally:s.stopif=None;s.win=win;s.strong=False
    rolled=False;old=None                                                          # from room 594 on as in t_final.py: the scene, the staff roll, the maps, the completion screen (1F6)
    for i in range(3000):
        place()
        if seen[-1]==0x1f6:break
        if 594 in seen and not rolled and s.e.roll():s.photo();rolled=s.e.skip_roll();s.photo();print('     the staff roll',rolled,flush=True)
        else:
            if s.window():s.look()
            elif i%25==0:s.photo()
            s.e.tap('A',wait=16)
    for _ in range(4):s.e.run(60);s.photo()
    n=s.w[0x10182]&0x7f;print('  rooms',seen,'ending',n,'staff roll',rolled,flush=True)
    if seen[-1]!=0x1f6 or n!=13 or not rolled:s.stop('the last fight does not lead to ending 13 and its completion screen')
@quest('site32')
def racewon(s):
    """the race against Johnny once more, won: out of his line shortly before the finish, and he cannot hold us up any more (7E0052 our way, 7E0077 his, the finish is at 2048; B is the boost, he answers it)"""
    s.go(43,6);s.e.run(6,'UP');s.e.run(4,'A');n=0
    while s.w[0x9a]!=3 or s.W(0x52) or not s.W(0x46):
        s.e.run(10);n+=10
        if n>3000:s.stop('the race does not begin')
    n=0
    while s.e.room()!=0xdf and s.e.room()!=0xe1:
        near=1985<=s.W(0x52)<2048;s.e.run(5,*(['UP'] if near else []));n+=5
        if n%300==0 or near and n%40==0:s.photo()
        if n>6000:s.stop('the race does not end')
    for i in range(10):s.e.run(60);s.photo()
    if s.e.room()!=0xe1:s.stop('the race is lost')
    s.settle();s.photo();s.to(0x1f2);s.photo();s.visit(56,25);s.settle();s.photo()
