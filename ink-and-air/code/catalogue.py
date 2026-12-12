roman='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split()+['A','B','C','∞','Ω','G','V·V']
keys='C C C♯ C♯ D D E♭ E♭ E E F F F♯ F♯ G G A♭ G♯ A A B♭ B♭ B B'.split()
names=[k+(' major' if i%2==0 else ' minor') for i,k in enumerate(keys)]+['Table canon','Four clocks','Permutations','Möbius','La porta stretta','The Forking Garden','Five Windows']
# Gap measured from the end of the last scored note, not the audio file.
gaps=[.08,.81,.67,.44,.14,0,.57,0,1,.52,.34,.69,.94,.24,.59,.36,.13,.84,.31,0,.42,1.38,.24,.4]
gainsP=[-1.65,.29,-2.12,.6,.18,.1,-1.14,-1.96,-1.83,-.52,-.32,-2.22,-2.35,-1.52,-1.59,.05,-2.5,-2.74,-.74,-.18,-2.1,-2.4,-1,-.45]
gainsF=[.15,.2,.36,-.8,.1,-.92,.25,-.27,-1.26,-.31,.34,-.26,-.42,-.84,-.28,.45,-.62,-.52,.4,.24,-.51,-1.2,.18,.55,-1.3,-.9,-.48,-.77,-1.25,0,-.65]
