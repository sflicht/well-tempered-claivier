from pathlib import Path
import json
R=Path(__file__).resolve().parent.parent
titles=[
 ['A stair without a landing','Two in pursuit'],['Losing the beat','The inverted room'],['Falling bells','Gigue in a mirror'],['Restless hands','The cross'],['Tattoo','A place for the guest'],['The withheld D','Three stations'],['Awake','Who stole the downbeat?'],['Night loom','The ground opens'],['The wandering comma','Singers in a ring'],['Aria, then flight','Two choirs and a chorale'],['An invention','The wrong trumpet'],['The cross in three lines','The fifth voice'],['The ornamented aria','Seven canons and a song'],['The hidden king','A royal ascent'],['The shepherds','From heaven above'],['A free fantasia','The two pedals'],['The unending lullaby','The father waits'],['The watchman','Four watches of the night'],['The dancing master','Four dances on one floor'],['A single bow','The dividing violin'],['The friends plead','La lontananza'],['Tombeau','My end is my beginning'],['Divisions on a ground','The wolf at the door'],['Twenty-four memories','The returning ladder'],['','At one table'],['','Four clocks, one hour'],['','Twenty-four orders'],['','The folding quartet'],['','La porta stretta']]
# Each address is in score quarters. The app follows the local performance tempo.
landmarks=[
 [[16,'Begin the climb'],[68,'Lament'],[108,'Stringendo']],[[0,'Four'],[20,'Three'],[92,'The rupture']],[[0,'The peal'],[48,'A gap in the clouds'],[96,'Return']],[[24,'E major'],[42,'Unrest']],[[24,'B minor'],[56,'Tattoo']],[[0,'Octaves'],[72,'First recitative'],[138,'Answer below']],[[16,'The chorale'],[164,'Last phrase']],[[0,'The thread'],[114,'Into the fugue']],[[0,'Pure intervals'],[144,'Fourth circuit'],[192,'Return to temperament']],[[0,'Aria'],[68,'Flight']],[[0,'Two players'],[108,'The last joke']],[[4,'B–A–C–H'],[32,'Second half']],[[0,'Aria'],[39,'Last turn']],[[0,'Hidden theme'],[34,'Turn']],[[0,'The drone'],[72,'Home']],[[0,'Fantasia'],[56,'The low register']],[[12,'First verse'],[36,'Second verse'],[108,'Still awake']],[[0,'The knock'],[72,'Last watch']],[[.75,'Allemande'],[35.667,'Gigue']],[[0,'One hand'],[16,'Ground'],[112,'Last sweep']],[[0,'The friends'],[44,'Farewell']],[[0,'Tombeau'],[20,'Lament'],[32,'Consolation']],[[0,'The ground'],[64,'Divisions']],[[0,'C'],[56,'E♭ minor'],[128,'A♭ major'],[184,'B minor']]]
fmarks=[
 [[3.5,'The leap'],[27.5,'First flight'],[143.5,'Catch him']],[[24,'Bass entry'],[80,'The mirror'],[122,'Return']],[[0,'Right side up'],[120,'The inversion'],[234,'Together']],[[0,'Five voices'],[48,'Bach’s cross'],[138,'The third']],[[36,'The guest'],[120,'New ground'],[192,'Return']],[[0,'D minor'],[24,'A minor'],[58,'F before the cadence'],[120,'Two speeds']],[[72,'Quarrel'],[96,'Pomp'],[107,'The theft'],[152,'Reconciliation']],[[18,'Slow voice'],[97,'The silence'],[106,'Follow the alto'],[129,'C♭'],[144,'Bach alone']],[[0,'The ring'],[42,'Guest'],[188,'Cantus']],[[0,'Choirs'],[42,'Chorale'],[245,'Together']],[[148,'Stuck on C'],[167,'Wrong entrance'],[172,'Correction'],[216,'Home']],[[49,'Second subject'],[102,'B–A–C–H'],[199,'The low voice'],[234,'Combination']],[[6,'Unison'],[78,'Adagio'],[162,'Quodlibet']],[[0,'The king'],[84,'Augmentation'],[172,'Climb']],[[40,'Line I'],[166,'All four'],[194,'Release']],[[20,'Pedal answer'],[170,'On two feet'],[240,'Summit']],[[51,'First escape'],[87,'Missing bass'],[144,'The guest'],[209,'Wait for him'],[246,'At last']],[[84,'Midnight'],[150,'Cockcrow'],[252,'Last knock'],[270,'Dawn']],[[48,'Fast pair'],[72,'Slow pair'],[120,'The ball'],[144,'F♯ minor'],[157,'Bourrée']],[[39,'G string'],[48,'The cello'],[165,'Last split'],[180,'Twenty-one'],[218,'Fold back']],[[84,'Cracked seventh'],[198,'Farewell'],[216,'Relay'],[243,'All twenty-two'],[251,'One steps out']],[[0,'First mark'],[128,'B–A–C–H'],[134,'The axis'],[243,'Almost gone']],[[32,'The scale'],[176,'Second staircase'],[241,'Anticipation'],[270,'Bare fifth'],[296,'Race home']],[[134,'Two visitors'],[168,'Convergence'],[207,'The arrival'],[211,'Fugue I'],[236,'Mirror wedge']],[[0,'Theme'],[24,'Double'],[45,'Hinge'],[72,'The bass']],[[0,'First clock'],[48,'Second'],[96,'Third'],[144,'Fourth']],[[0,'First order'],[72,'Seventh'],[144,'Thirteenth'],[216,'Nineteenth']],[[0,'The walk'],[64,'First fold'],[68,'Upside down'],[128,'Second fold'],[132,'Both ways']],[[0,'Posthorn'],[11.5,'C natural'],[23.5,'Bass answer'],[47.5,'Three octaves'],[55.5,'Two again']]]
def make():
 data={}
 for ed in ['ink','air']:
    tracks=[]
    for f in sorted((R/ed).glob('*.info')):
        n=int(f.stem); track=json.loads(f.read_text());track.update(no=n,ed=ed,m=[])
        for piece in ('pf' if n<=24 else 'f'):
            s=json.loads(f.with_name(f.stem+piece+'.json').read_text())
            events=[[round(t,4),round(end,4),k,round(vel*amp,1),i,q,d,sub,cents] for t,end,k,vel,cents,inst,amp,pan,shade,i,q,sub,d in s['notes']]
            pre=piece=='p'
            cues=[x[:] for x in (landmarks if pre else fmarks)[n-1] if x[0]<s['end']]
            if ed=='ink':
                for c in cues:
                    if c[1]=='Missing bass':c[1]='Evasions'
                    if c[1]=='Anticipation':c[1]='F♯'
                    if c[1]=='F before the cadence':c[1]='Third station'
            track['m'].append(dict(ed=ed,no=n,key=track['key'],roman=track['roman'],pre=pre,title=titles[n-1][not pre],bar=s['meter'],end=s['end'],duration=track['cut'] if pre else track['seconds']-track['cut'],b=s['clock'],e=events,voices=s['voices'],cues=cues))
        tracks.append(track)
    data[ed]=tracks
 (R/'stage'/'data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':make()
