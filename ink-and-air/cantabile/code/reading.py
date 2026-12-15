"""A set of interpretive markings for one grand piano, on the notes of Air.

Run python3 reading.py old-air-folder new-folder. The input files are the
performance JSONs, not the compact browser events. All addresses below are
in written quarters. Preserve the bends and written unisons, including in
the large fugues. In a piano rendering make a simultaneous unison on one
key a single hammer stroke and let the longest finger determine its release.
"""
from pathlib import Path
import bisect, collections, json, math, statistics, sys

# Each number group marks a destination: written onset / central touch /
# pace as a percentage of the local tempo. Last column in each row is a
# set of breaths: location and extra milliseconds borrowed before arrival.
# The curves are hand drawn for the measure lengths and events of each piece.
phrases = {
 # Keep the first glimpse of the cantus remote. Save its weight for the da capo.
 '01p': ('0/53/94 8/55/103 16/51/98 26/57/105 46/61/109 56/55/108 66/60/101 68/48/95 80/53/97 94/60/103 106/49/99 108/52/102 126/63/111 132/64/98 145/71/93 148/63/95 158/59/103 176/51/109 194/47/93 196/56/90 204/64/97 212/50/95 222/46/89 228/40/85','16/48 68/132 148/121 195/152 212/62'),
 '01f': ('0/55/99 3.5/57/100 7/65/108 13/53/103 21/60/106 28/54/102 42/63/109 46/55/101 54/64/107 61/63/108 69/66/104 71/52/97 78/55/100 83/50/96 92/60/105 103/61/106 111/56/101 121/63/105 126/61/108 136/68/111 143/64/104 148/73/106 152/61/95 157/59/99 165/65/103 175/66/106 180/69/98','3.5/36 27.5/52 70.5/85 83.5/76 143.5/50 152.5/94'),
 '02p': ('0/59/98 14/63/104 20/54/102 30/65/105 40/62/101 44/55/94 48/58/102 64/64/105 72/60/100 86/71/106 88/70/118 92/44/88 96/61/101 105/64/108 108/51/93 116/65/103 124/70/102 128/61/91','44/84 92/112 96/160 108/83'),
 '02f': ('0/61/103 7/58/107 12/57/102 22/63/109 27/66/104 36/57/108 42/60/101 48/56/103 54/54/101 58/64/96 68/68/100 73/57/107 80/52/99 88/54/103 99/59/108 108/72/108 111/66/96 112/49/89 116/54/91 120/61/101 131/66/109 138/71/104 144/63/96','24/41 56/73 80/60 112/179 120/70'),
 # Bells. Silence after the initial low stroke, then listen upward.
 '03p': ('0/47/90 6/53/96 15/56/99 23/50/94 30/54/101 39/58/99 47/44/89 48/49/94 59/51/101 73/60/106 83/64/100 91/57/92 96/45/87 103/48/93 115/56/97 120/52/91 132/47/86 144/38/94','24/85 48/195 72/64 96/243 120/134 138/190'),
 '03f': ('0/56/103 13/59/102 34/60/106 42/62/105 54/57/103 68/60/109 74/51/99 89/61/104 98/62/106 111/64/109 119/58/101 120/50/98 144/59/105 161/64/108 165/55/100 178/63/105 188/61/104 197/69/109 205/58/105 225/68/111 233/62/104 234/58/102 250/65/106 262/70/108 268.5/67/106','72/43 120/135 165/58 234/67'),
 '04p': ('0/55/104 12/61/111 22/62/104 24/50/98 33/57/105 40/49/101 49/60/110 54/63/104 66/68/110 76/59/103 78/60/109 95/69/111 99/53/101 105/56/96 114/44/89','24/80 54/67 78/81 99/76'),
 '04f': ('0/52/94 14/56/99 23/58/101 30/61/97 36/51/93 42/55/99 47/47/90 48/55/90 57/56/94 67/62/96 75/55/100 85/59/105 92/64/103 101/59/94 102/63/92 116/68/100 123/71/99 129/59/91 135/65/94 138/52/89 145/51/90 150/43/83','36/80 48/188 75/80 102/128 129/92 138/175 147/142'),
 '05p': ('0/62/102 13/66/106 22/60/104 24/54/99 42/61/105 57/63/107 74/68/108 80/51/101 91/56/104 105/62/106 115/60/103 120/65/104 139/69/108 144/64/100 156/71/100','24/51 80/83 120/62 144/92'),
 '05f': ('0/58/99 16/62/104 24/61/101 33/65/103 36/51/94 43/54/97 54/55/106 60/58/101 70/61/104 79/54/107 90/64/108 95/59/104 110/60/106 117/64/109 121/62/103 132/53/103 147/52/105 156/61/108 165/68/103 168/65/94 175/62/96 183/69/103 188/60/100 196/68/107 203/62/96 205/46/91 212/41/94','36/149 60/57 120/56 148/71 168/89 205/166'),
 # VI's recitatives interrupt rather than segue. Make the ground stop twice.
 '06p': ('0/67/91 6/63/97 12/71/95 18/62/99 23/57/92 24/55/103 41/60/110 54/57/108 64/64/111 68/69/97 72/47/92 78/51/93 84/61/98 89/52/87 90/55/105 109/62/108 121/56/105 132/65/107 138/57/98 148/64/102 155/51/88 156/65/107 163/69/102 168/66/96 174/55/92','6/63 12/115 18/81 24/132 72/136 90/94 138/149 156/77'),
 '06f': ('0/56/93 6/53/97 16/60/103 23/55/97 24/51/101 39/59/108 49/55/106 57/61/107 59/48/91 65/52/97 74/54/99 83/51/101 94/58/109 103/55/106 117/60/105 120/61/95 134/64/99 144/70/100 152/63/94 163/60/97 168/53/94 176/61/100 186/48/95 192/42/90','24/70 59/145 84/53 120/137 168/124'),
 '07p': ('0/57/101 8/61/106 15/50/93 16/53/95 28/58/97 36/51/98 45/61/102 56/52/98 61/49/94 69/57/99 80/56/106 85/52/96 96/60/101 103/53/102 113/64/104 118/60/93 125/64/96 130/53/97 142/59/103 149/62/102 160/65/97 165/60/91 173/53/94 184/44/88','16/113 38/75 62/108 86/87 102/74 118/127 130/92 140/65 148/42 166/124'),
 '07f': ('0/62/93 10/64/98 16/51/104 25/56/109 33/63/103 44/52/98 58/59/101 68/63/96 72/62/103 83/65/108 90/69/110 93/53/95 96/63/91 100/57/108 106/64/104 108/51/98 112/63/105 118/55/101 122/61/107 130/58/103 142/68/107 148/72/98 152/60/93 160/54/94 168/63/98 174/66/97 178/49/91 181/51/95 184/43/94','16/103 44/70 72/87 92/94 96/110 108/57 112/76 128/65 152/131 178/118 181/95'),
 # VIII. The melody is not the figure. Begin the turn quietly, let the top note arrive late.
 '08p': ('0/49/91 4/55/96 8/49/92 13/50/95 18/55/101 24/50/95 27/57/94 34/53/98 44/59/103 47/53/96 51/57/102 60/62/104 67/58/107 73/64/108 81/69/101 89/61/93 96/50/87 104/53/95 114/47/90 120/43/84 126/38/90','3/38 9/54 24/97 48/68 72/43 96/167 114/122 123/105'),
 '08f': ('0/53/94 6/58/99 13/59/103 18/59/97 26/63/100 36/52/95 44/59/103 50/56/108 62/63/109 70/53/96 78/58/100 85/65/101 97/71/98 100/60/93 104/64/95 111/62/96 118/67/100 124/71/96 129/58/87 130/41/90 136/45/95 144/50/92 151/57/95 158/50/92 172/42/89','18/72 36/85 50/42 70/146 130/182 144/132 158/95'),
 '09p': ('0/48/94 12/53/99 31/54/101 45/49/97 48/54/100 70/58/105 82/53/100 96/48/97 110/54/99 128/59/104 143/50/97 144/54/97 162/61/105 177/62/102 190/54/93 192/45/86 204/50/94 216/39/92','48/85 96/137 144/92 192/238'),
 '09f': ('0/54/99 14/56/101 28/60/102 42/59/96 55/65/103 64/56/94 74/49/96 80/48/96 93/53/101 112/61/105 126/50/99 128/55/102 144/58/103 161/55/106 174/60/107 186/64/111 188/63/96 200/68/100 212/53/94 224/51/95 232/42/87','42/92 64/116 128/71 188/138 212/90'),
 '10p': ('0/52/95 9/57/101 16/51/96 28/60/104 35/58/101 44/55/98 54/62/103 62/51/89 64/57/102 79/62/106 91/53/101 108/64/107 121/60/105 134/69/110 140/62/104','16/84 32/58 48/74 64/169 92/43'),
 '10f': ('0/52/99 14/58/104 24/55/99 38/61/105 42/53/92 57/58/96 65/52/98 76/56/100 89/50/95 91/54/106 103/60/109 108/55/95 122/60/100 132/56/96 147/61/101 162/59/97 169/55/106 178/61/111 180/58/96 201/62/98 216/61/100 231/63/96 239/53/94 251/50/91 252/59/93 272/68/101 282/57/90 294/41/85','24/63 42/172 66/94 90/79 108/122 132/114 180/103 216/68 252/183 282/128'),
 '11p': ('0/56/102 10/60/106 26/65/108 30/52/100 45/60/109 54/57/105 66/65/109 72/53/100 84/62/105 94/59/104 104/66/111 115/64/104 120/54/94 126/57/107','30/66 72/57 120/103'),
 '11f': ('0/60/100 12/55/106 27/63/109 32/67/105 40/54/100 53/59/107 57/56/103 67/66/106 80/54/100 90/62/105 98/55/103 119/62/109 128/48/99 141/56/104 148/60/107 160/61/110 167/64/104 169/69/96 172/46/92 176/57/101 185/62/108 199/58/104 207/64/109 215/69/106 221/62/103 226/60/99 227/51/92 230/48/95 232/48/100','32/56 40/53 80/45 128/115 168/96 176/91 216/61 227/102 229.5/140 231/98'),
 '12p': ('0/51/92 4/54/95 10/58/99 16/50/96 26/57/102 32/56/92 39/62/95 47/57/93 48/48/89 55/52/95 64/40/81','4/49 16/94 32/102 48/138 60/111'),
 '12f': ('0/50/96 10/54/100 23/56/102 33/62/104 46/53/97 49/52/100 67/59/106 80/62/104 97/58/100 102/50/94 115/55/99 130/58/101 141/63/105 158/61/103 164/57/95 177/63/100 188/66/98 196/50/90 201/57/92 214/62/97 226/65/100 236/72/103 244/64/95 250/48/89 263/43/84','10/47 49/123 102/163 164/132 196/140 200/78 224/68 250/187'),
 # XIII. The same ground carries two very different manners.
 '13p': ('0/49/90 4/55/96 8/52/102 12/56/100 14/48/90 16/51/94 20/58/101 24/51/93 28/55/101 35/63/103 39/60/99 41/53/94 44/56/96 48/46/90','6/70 15/140 24/123 42/126 45/79'),
 '13f': ('0/51/92 6/55/99 14/60/103 24/55/105 30/49/101 38/53/104 46/57/102 54/53/98 69/61/106 76/55/102 79/58/101 94/63/107 102/59/96 111/65/99 114/51/93 125/56/101 134/63/107 138/59/104 153/66/111 161/57/99 162/61/96 179/68/105 189/57/94','6/148 30/84 54/74 78/82 102/107 114/133 138/73 162/149 186/69'),
 '14p': ('0/47/97 13/54/102 20/49/103 28/56/98 34/59/89 39/52/96 47/59/101 57/55/104 62/50/99 68/45/91','16/49 34/240 54/80'),
 '14f': ('0/55/95 18/59/99 28/54/102 45/58/106 59/53/103 70/60/107 84/54/97 107/60/102 119/58/96 126/62/94 149/63/103 159/69/105 168/66/93 172/47/98 189/56/107 196/54/101 214/60/108 220/57/104 239/67/109 244/70/98 263/69/101 277/65/93 279/52/95 291/58/102 300/61/96 312/52/91','42/59 84/102 126/127 168/99 172/177 196/48 220/37 244/84 279/108 300/71'),
 '15p': ('0/53/98 7/57/102 16/50/104 24/56/97 33/60/103 41/54/101 48/48/94 58/54/102 64/57/105 73/53/101 81/62/106 88/58/100 96/49/96','24/87 48/121 72/75 90/91'),
 '15f': ('0/54/100 11/58/107 24/56/104 33/60/108 40/54/93 52/60/99 56/55/102 68/60/106 80/55/97 90/62/101 96/54/101 107/59/105 119/56/97 124/60/94 132/62/100 136/56/102 146/60/106 152/62/96 164/65/101 168/58/92 174/61/97 187/69/101 192/65/98 204/72/102 208/69/94','40/92 56/91 80/85 96/86 120/82 136/65 152/95 168/161 192/92'),
 '16p': ('0/58/90 5/50/95 11/58/107 16/55/91 24/63/105 30/52/97 32/59/94 42/65/107 47/59/99 50/64/107 55/68/96 60/57/91 64/49/95','5/55 16/167 32/151 48/93 56/171'),
 '16f': ('0/59/99 12/55/105 20/59/97 34/64/103 40/52/99 52/57/95 68/62/103 72/51/100 79/59/105 81/48/97 91/56/101 96/58/103 104/61/102 119/65/108 124/54/102 132/58/107 149/69/109 152/66/98 156/47/95 166/55/103 180/59/100 196/64/107 204/56/95 215/59/98 224/55/100 232/61/106 236/62/96 254/71/104 260/55/95 272/49/88','20/66 40/123 72/139 96/100 124/99 180/97 204/133 224/108 236/141 260/167'),
 # XVII. Resist satisfying every apparent cadence. Save the rallentando.
 '17p': ('0/41/94 8/47/100 12/45/96 19/51/102 27/47/98 36/49/100 44/54/105 52/46/101 60/45/93 71/55/103 77/52/102 84/47/92 95/53/101 103/49/96 108/43/89 114/37/95','12/104 30/75 60/128 84/92 108/152'),
 '17f': ('0/52/100 14/56/105 24/52/106 43/61/111 51/58/103 64/63/104 71/60/110 78/55/104 90/53/107 96/50/100 102/44/94 116/50/99 126/52/101 132/56/105 144/48/95 156/54/103 172/62/107 180/56/104 189/69/102 192/47/99 202/54/102 213/62/92 216/51/89 231/58/96 237/62/98 246/64/89 252/50/92 264/44/93','51/46 78/64 96/85 102/118 144/109 180/87 192/96 246/144 252/138'),
 '18p': ('0/50/97 10/57/102 20/52/97 24/55/101 33/60/106 40/50/95 49/55/99 56/53/97 63/62/103 67/63/96 72/49/92 80/44/87','16/93 40/153 56/110 72/126'),
 '18f': ('0/56/99 18/51/102 31/59/104 53/54/106 72/61/104 84/47/95 107/52/101 122/56/104 138/61/107 149/57/99 150/62/103 166/66/109 178/58/108 195/66/111 204/55/98 222/60/105 228/62/104 248/70/110 252/66/96 264/55/90 270/47/89 277/55/93 293/63/101 300/61/95 312/48/91','42/52 84/163 120/57 150/155 204/131 228/66 252/129 270/248 300/92'),
 '19p': ('0/56/100 9/61/105 16/55/101 27/63/110 32/54/99 44/60/105 49/49/91 54/52/94 63/57/96 71/53/95 72/60/106 82/67/110 88/65/105','16/72 32/88 48/171 60/79 72/123'),
 '19f': ('0/57/98 13/59/104 26/55/102 40/61/104 48/52/99 65/58/106 78/63/105 90/51/95 103/57/103 114/62/107 127/56/101 140/63/107 153/65/110 157.5/56/98 168/61/104 177/69/107 180/66/99','24/65 48/93 90/112 126/71 157.5/126'),
 # XX. A single strand must carry both ground and song.
 '20p': ('0/53/96 8/58/104 16/57/97 28/63/106 32/56/102 45/62/109 48/51/96 57/58/103 60/53/101 72/60/107 81/65/109 88/58/102 98/66/109 100/59/96 108/66/101 112/61/100 120/54/93','16/74 32/56 48/121 60/64 88/102 100/110 112/84'),
 '20f': ('0/55/98 9/61/106 21/54/104 32/60/107 40/53/97 48/56/96 56/59/102 72/55/105 85/61/107 92/56/104 109/60/109 124/55/105 140/60/111 154/57/98 168/62/104 177/66/108 180/69/92 184/49/94 197/53/100 211/62/106 220/56/102 228/51/97 232/48/91 242/54/99 254/58/103 268/44/90','20/53 40/74 48/144 92/65 154/106 180/105 184/177 220/50 228/80 232/154 256/79'),
 '21p': ('0/48/97 4/54/101 9/50/99 13/55/104 16/48/94 23/57/103 28/55/98 32/51/97 37/60/102 41/54/97 46/48/90 48/43/93','8/81 16/138 24/92 32/123 40/83 46/98'),
 '21f': ('0/57/100 14/62/107 27/58/105 32/52/98 47/59/105 52/48/96 64/53/102 77/56/104 84/49/99 96/56/105 113/61/108 116/57/96 124/60/103 136/55/98 140/49/93 144/53/96 152/56/97 164/62/102 176/65/108 182/57/100 193/61/105 198/51/93 208/54/98 216/49/101 228/47/111 243/43/123 250/42/147 252/55/99 264/45/95','32/81 52/140 84/99 116/111 140/89 152/130 182/76 198/170 216/92'),
 '22p': ('0/50/90 6/54/95 14/49/98 20/54/92 27/60/96 32/45/91 39/50/99 47/46/95 52/56/99 56/64/86 60/54/93 65/51/97 68/46/89 76/42/94 80/39/89','8/114 20/132 32/220 48/173 56/205 60/183 68/151'),
 '22f': ('0/49/95 18/53/100 32/56/103 45/59/101 48/51/96 56/56/98 72/54/102 80/57/101 96/61/105 104/52/91 116/58/97 128/64/99 134/68/93 136/61/90 148/60/94 164/56/100 176/53/104 184/58/101 192/52/100 200/55/96 213/60/100 224/54/93 236/52/96 246/48/93 256/44/90 266/47/93 272/39/84','16/51 48/86 80/94 104/190 128/105 136/244 168/149 200/108 224/120 256/202'),
 '23p': ('0/54/96 9/60/103 16/53/99 28/58/105 36/54/102 44/61/108 55/57/103 64/53/98 77/62/105 84/58/105 94/66/109 96/62/100 104/55/93','16/68 32/63 64/95 96/109'),
 '23f': ('0/56/102 19/60/107 32/53/98 47/59/104 56/58/100 78/63/107 80/55/100 98/61/108 110/55/103 128/58/107 140/62/111 152/56/100 169/62/104 176/52/98 193/58/104 200/56/103 222/62/108 236/57/104 244/61/109 262/67/111 272/57/93 286/62/102 296/64/107 307/68/110 312/70/97 328/65/101 336/54/95 348/59/98 356/49/91','32/114 80/67 152/91 176/111 272/177 296/84 312/114 336/121'),
 # XXIV. Keep the tritone and the remembrance of B-A-C-H audible. Then listen for a fifth.
 '24p': ('0/49/96 9/53/101 16/56/105 24/53/101 34/58/105 48/61/110 56/49/96 63/54/99 73/51/102 80/56/105 90/60/104 96/46/93 105/52/99 116/60/104 124/55/102 128/51/96 141/56/102 148/62/109 156/59/103 164/55/99 168/49/91 173/57/92 180/63/103 184/58/94 192/48/86','24/48 56/94 96/190 128/85 168/132 176/92 184/153'),
 '24f': ('0/52/96 14/58/101 26/55/104 37/60/104 40/48/94 48/55/99 59/59/104 68/50/96 80/56/102 88/60/106 100/54/98 112/58/103 124/62/105 134/54/98 144/58/94 155/62/99 164/67/101 168/51/90 176/54/95 184/50/97 191/56/100 200/59/103 208/65/94 211.5/52/90 219.5/56/99 227.5/60/105 234/64/104 236/57/96 241/65/92 244/63/86 248/52/87 252/41/84','12/63 40.5/108 48/73 68/90 100/74 134/109 144/93 168/173 184/91 208/78 211.5/188 236/138 244/190'),
 '25f': ('0/52/97 14/58/103 21/56/99 24/54/104 36/61/109 45/56/94 48/48/89 51/50/98 61/58/107 70/61/103 72/54/98 85/57/102 96/50/94','24/86 45/126 51/132 72/116'),
 '26f': ('0/55/100 23/50/100 43/55/100 48/52/100 72/57/100 90/52/100 96/56/100 128/59/100 144/56/100 172/61/100 192/69/100 198/64/100',''),
 '27f': ('0/56/101 20/60/107 36/54/104 61/62/108 72/58/102 88/62/109 104/55/103 120/63/108 132/59/105 140/49/96 156/54/103 168/57/106 180/55/101 198/62/109 212/53/102 224/58/106 240/62/110 248/56/107 267/65/111 272/58/98 286/65/106 296/68/100','36/51 72/63 104/49 140/135 180/65 212/76 248/52 272/124'),
 '28f': ('0/55/98 16/56/104 24/52/102 40/60/108 54/55/104 66/57/100 68/54/102 84/58/106 98/53/104 117/60/109 130/55/100 132/58/101 148/62/106 161/66/108 168/58/99 176/55/98','40/45 104/45 168/94'),
 '29f': ('0/52/95 3.5/48/96 10/55/104 15/51/101 22/58/107 29/55/104 36/60/108 39.5/50/97 46/56/103 47.5/60/97 53/64/100 55.5/54/92 61/47/96 63.5/43/89','3.5/115 15.5/50 39.5/98 47.5/82 55.5/137'),
}

# Contact as a percentage of nominal value, freedom of the melodic line
# (milliseconds), initial balance in velocity points, and handovers within
# the piece. For a handover use start/end/part/weight. Part numbers from 0.
# A strong handover also eases off the other fingers.
touch = {
 '01p': (98, 8, [], '16/26/38/2 195/228/38/8'),
 '01f': (88, 6, [0,1], '0/3.5/1/5 3.5/12/0/4 70.5/77/1/3 152.5/165/1/5'),
 '02p': (83, 8, [2,-1], '37/44/1/5 64/88/1/4 96/108/0/5 108/117/1/5'),
 '02f': (86, 7, [0,1,0], '56/76/1/6 82/112/1/7 120/128/2/4'),
 '03p': (100, 22, [4,-3,-4,0], '24/36/1/6 50/66/2/7 96/110/1/7 120/132/0/3'),
 '03f': (78, 5, [0,1,1,-1], '68/78/2/4 120/132/3/5 188/202/2/4 234/266/1/3 234/266/2/3'),
 '04p': (88, 8, [3,0,-1], '24/39/2/5 48/54/0/5 78/96/2/4'),
 '04f': (96, 13, [0,1,1,0,0], '48/60/2/7 102/126/4/7 129/135/1/3 138/150/0/6'),
 '05p': (79, 5, [1,0], '23/34/1/4 80/96/0/4 120/135/1/4'),
 '05f': (85, 7, [0,0,1,-1,4], '36/60/4/6 168/196/4/5 205/212/4/5'),
 '06p': (81, 12, [1,0,1,0], '0/20/3/4 72/90/0/7 138/156/3/7'),
 '06f': (95, 13, [0,1,1,0], '0/12/3/5 24/36/2/5 60/82/1/6 120/145/3/6 132/145/0/4'),
 '07p': (91, 14, [-2,4,-1], '16/62/1/4 62/169/1/6 169/184/0/4'),
 '07f': (81, 10, [-1,0,2,1], '108/112/1/7 112/119/2/6 152/161/3/4 181/184/1/7'),
 '08p': (98, 19, [6,-7,0], '24/35/2/5 53/65/2/4 77/92/0/2 96/108/2/4'),
 '08f': (96, 15, [0,1,1,1], '18/36/3/6 70/96/3/6 104/144/3/6 107/113/1/7 144/158/3/6 145/151/0/4'),
 '09p': (95, 15, [1,0,-3,-1,-8], '0/96/0/5 96/144/1/8 144/192/0/5 192/216/0/3'),
 '09f': (97, 12, [0,0,1,0], '16/34/2/4 42/61/0/5 80/112/3/4 128/154/1/5 188/212/2/5'),
 '10p': (96, 14, [2,-3,-1], '0/64/0/6 86/101/2/6 112/128/2/4'),
 '10f': (88, 13, [6,-2,0], '42/90/0/5 108/168/0/5 180/240/0/5 252/294/0/6'),
 '11p': (85, 6, [0,1], '30/44/1/4 71/88/0/4 101/120/1/4'),
 '11f': (78, 6, [0,1,1,0], '56/68/2/4 128/144/1/5 148/165/0/4 165/172/2/5 216/226/3/4 229.5/231/3/5'),
 '12p': (100, 15, [2,0,-2], '4/12/0/6 16/25/1/6 32/42/2/8 48/58/0/5'),
 '12f': (96, 12, [0,1,2,-1,1], '102/120/2/4 164/183/1/4 196/240/4/7 224/245/0/5'),
 '13p': (99, 22, [7,-3,-2], '16/24/1/7 32/42/2/5'),
 '13f': (90, 12, [1,1,1,-2], '30/51/1/3 78/94/2/5 102/114/3/8 138/153/1/4 162/182/3/4'),
 '14p': (99, 17, [0,1,-1], '0/34/1/8 34/68/0/9'),
 '14f': (95, 9, [0,1,1,2,-1], '84/120/2/5 126/165/3/7 168/184/4/4 235/260/3/6 279/300/1/6'),
 '15p': (90, 12, [2,0,-3], '0/24/0/4 24/48/1/5 48/70/0/6 75/91/1/4'),
 '15f': (93, 13, [0,0,1,0], '40/56/0/8 80/96/2/8 120/136/1/8 152/168/3/8'),
 '16p': (93, 17, [3,1,0,-2], '16/24/1/4 32/48/3/7 52/60/2/6'),
 '16f': (91, 11, [1,0,1,0,0], '20/40/3/5 52/72/4/5 104/121/3/5 132/152/4/4 156/174/3/4 204/220/4/5 236/260/3/5 236/260/4/5'),
 '17p': (100, 20, [3,1,-6,-3], '12/60/0/4 60/84/1/8 84/108/0/4'),
 '17f': (88, 11, [0,1,1,0,3], '102/128/1/5 144/156/2/4 192/208/0/5 216/246/4/7 252/264/0/4'),
 '18p': (97, 12, [4,-2,0,-1], '20/36/1/4 40/50/2/6 61/72/3/6'),
 '18f': (94, 11, [0,0,2,1,0], '84/116/3/5 150/177/0/6 204/222/1/6 252/267/4/5 270/306/2/8'),
 '19p': (86, 10, [1,0,0], '34/48/2/4 54/68/1/6 75/83/2/6'),
 '19f': (86, 9, [3,-2,0,1], '44/64/1/4 91/110/3/5 128/147/2/6'),
 '20p': (86, 8, [0], ''),
 '20f': (92, 10, [2,0,0,0,0,0,0,0,0,1,1], '40/48/0/4 48/58/14/7 52/61/9/5 56/62/1/5 154/180/19/8 180/184/0/5 232/268/0/3'),
 '21p': (98, 18, [4,2,-4,-3], '8/16/1/3 24/32/0/3 34/44/1/3'),
 '21f': (85, 8, [], '0/8/18/4 52/73/12/6 152/164/11/6 164/182/18/5 182/197/20/8 198/216/12/6'),
 '22p': (99, 20, [4,0,-1,0], '20/28/2/7 32/45/1/7 48/56/0/5 60/68/3/5'),
 '22f': (99, 14, [0,-1,1,1,0,3], '104/128/5/6 136/167/5/7 200/216/0/4 256/272/2/5'),
 '23p': (95, 12, [1,1,0], '0/24/2/6 24/52/1/6 52/72/2/5 76/96/0/4'),
 '23f': (87, 8, [0,1,5,1,-1], '32/152/2/5 152/270/2/6 270/336/2/8 336/356/2/4'),
 '24p': (92, 10, [1,1,-1], '56/64/1/4 96/104/0/6 128/136/1/5 168/176/2/9 184/192/2/6'),
 '24f': (94, 13, [], '144/164/21/7 168/204/24/6 169.5/173/0/6 171.5/181/4/7 184/191/3/8 191.5/200/0/7 193/200/9/6 211.5/219.5/23/8 213/221/15/8 219.5/227.5/16/8 221/229/14/8 227.5/236/6/8 229/236/0/8 236/244/7/8 236/244/10/8'),
 '25f': (91, 9, [0,0], '0/24/0/5 24/42/1/4 52/72/0/4 72/96/1/5'),
 '26f': (95, 0, [1,0,1,0], '48/72/2/5 96/114/1/5 144/154/0/5'),
 '27f': (86, 6, [0,1,1,0], '36/54/2/4 104/120/1/3 140/160/3/5 214/233/1/4 260/272/0/4'),
 '28f': (93, 10, [0,1,1,0], '0/20/1/3 68/88/0/3 132/163/3/4'),
 '29f': (95, 12, [1,0,5,-1], '0/4/2/6 23.5/31.5/3/7 39.5/48/2/8 55.5/63.5/1/5'),
}


def marks(value):
    return [tuple(map(float, group.split('/'))) for group in value.split()]


def clamp(x, low, high):
    return min(high, max(low, x))


def curve(points, q, column):
    """Monotone between landmarks. No overshoot into the next phrase."""
    i = bisect.bisect_right(points, (q, math.inf))
    if i == 0 or i == len(points):
        return points[0 if not i else -1][column]
    a, b = points[i-1], points[i]
    t = (q-a[0])/(b[0]-a[0])
    return a[column] + (b[column]-a[column]) * t*t*(3-2*t)


def clock_for(score, points, breaths):
    # De-emphasize the short periodic beat sway in Air. Exclude durations
    # across a tempo change from this smoothing, especially caesuras.
    source = score['clock']
    lengths = [b-a for a,b in zip(source, source[1:])]
    clock = [0.]
    for i, duration in enumerate(lengths):
        group = [(lengths[j], 6-abs(j-i))
                 for j in range(max(0, i-5), min(len(lengths), i+6))
                 if .91*duration < lengths[j] < 1.09*duration]
        steady = sum(t*w for t,w in group) / sum(w for _,w in group)
        rate = curve(points, (i+.5)/2, 2) / 100
        wait = sum(ms*[.55,.31,.14][int(2*q-i-1)]
                   for q,ms in breaths if 1 <= 2*q-i <= 3)
        clock.append(clock[-1] + steady / rate + wait / 1000)
    return [round(t, 6) for t in clock]


def seconds(clock, q):
    i = int(q*2)
    if i >= len(clock) - 1:
        return clock[-1]
    return clock[i] + (q*2-i)*(clock[i+1]-clock[i])


def harmony(notes):
    """Find other sounding keys, including dissonances formed during a hold."""
    simultaneities = collections.defaultdict(list)
    result = {}
    for n in notes:
        simultaneities[round(n[10], 4)].append(n)
        result[id(n)] = set()
    active = []
    for q, attack in sorted(simultaneities.items()):
        active = [n for n in active if n[10]+n[12] > q+.0001]
        active.extend(attack)
        for n in active:
            for other in active:
                if other[9] != n[9]:
                    result[id(n)].add(other[2])
    return result


def inclination(line, sounds):
    """Mark semitones, suspensions and appoggiaturas, and their releases.

    A candidate has to move *into* a consonance with at least one of the
    same sounding keys. This test matters for chromatic runs. Set a maximum
    weight per note, even with many voices around it.
    """
    lean = [0.] * len(line)
    for i,n in enumerate(line[:-1]):
        r = line[i+1]
        if abs(n[10]+n[12]-r[10]) > .001 or not 1 <= abs(n[2]-r[2]) <= 2:
            continue
        if any((n[2]-k)%12 in (1,2,6,10,11) and (r[2]-k)%12 in (0,3,4,7,8,9)
               for k in sounds[id(n)] & sounds[id(r)]):
            force = .55 + .30*(n[2] > r[2]) + .15*(n[12] >= r[12])
            lean[i] += force
            lean[i+1] -= .72*force
    return lean


def slurs(line, entries, breaths, lean, typical):
    """Group a line by where a singer could breathe.

    Take the best lift near the end of the available breath, preferring
    long arrivals, changes of direction, and silence. A real rest, a new
    subject, or a hand-marked caesura always takes priority. The high or
    exposed note within each slur acts as its point of gravity.
    """
    contours = []
    start = 0
    while start < len(line):
        candidates = []
        origin = line[start][10]
        for j in range(start+1,len(line)+1):
            previous = line[j-1]
            if j == len(line):
                break
            current = line[j]
            q = current[10]
            rest = q - previous[10] - previous[12]
            span = q - origin
            if (rest >= max(.4, typical*.65) or round(q,4) in entries
                    or any(previous[10] < b <= q for b in breaths)):
                break
            if span > 5 and j-start >= 4:
                distance = abs(current[2]-previous[2])
                stability = min(1.8,previous[12]/typical)
                turn = int((current[2]-previous[2])*(previous[2]-line[j-2][2]) < 0)
                cost = (stability + .21*min(distance,9) + .6*turn
                        + 2*rest - .8*abs(span - 8)/3 - lean[j-1])
                candidates.append((cost,j))
            if (span >= 12 or j-start >= 22) and candidates:
                j = max(candidates)[1]
                break
        slur = line[start:j]
        # The apex need not be the highest pitch. A suspension or lingering
        # note can shift it, as can a bass drop at a change of harmony.
        center = statistics.median(n[2] for n in slur)
        def gravity(k):
            n = slur[k]
            arc = min(.85, (k+1)/max(1,len(slur)-1))
            contour = (n[2]-center) * (-.23 if center<51 else .23)
            return (contour + .85*min(2,n[12]/typical)
                    + 1.4*lean[start+k] - 2*abs(arc-.63))
        apex = max(range(len(slur)),key=gravity)
        for k,n in enumerate(slur):
            # Lead more slowly into a turn than away from it.
            if k <= apex:
                rise = k/apex if apex else .72
            else:
                rise = (len(slur)-k-1)/(len(slur)-apex-1)
            shape = (rise-.5) * min(7.5,len(slur)*1.2)
            contours.append((shape, k==0, k==len(slur)-1 and len(slur)>1))
        start = j
    return contours


def treatment(name, n, before, after, v, base, offset, gate):
    """Exceptions for particular parts. Offset is in milliseconds."""
    key, written, part, q, length = n[2], n[3], n[9], n[10], n[12]
    if name == '01p':
        # Air uses velocity as a crossfade between the octave bands.
        # A hard cutoff here leaves a seam in the Shepard illusion.
        if part != 38:
            # The middle bands already crescendo substantially in Air.
            v = (.69*written + 18 + .35*(base-53) + .21*(v-base)
                 - .22*max(0,written-60) - .18*max(0,key-79))
            if q >= 195 and key >= 72:
                v -= 4
            if written < 22:
                v -= (22-written)*.75
        else:
            v = base + (4 if q < 195 else 14) + (written-72)*.19
        gate = .996
    elif name == '02p' and 88 <= q < 92:
        gate = .69
    elif name == '03p':
        gate = .999 if part == 3 else 1.04
        if part == 0:
            offset += 7
    elif name == '05f' and part == 4:
        gate = 1.01
    elif name == '06p' and (72 <= q < 90 or 138 <= q < 156):
        gate = .987
        if length >= 1:
            offset += 10
    elif name == '07p' and part == 1:
        gate = 1.009
        offset += 4
    elif name == '07f' and part < 2:
        gate = .76 if length < .75 else .88
    elif name == '08p':
        if part == 0:
            gate = 1.025
            offset += 6
        if part == 1:
            gate = .95
    elif name == '09p' and part == 4:
        v = base - 18
        gate = 1
    elif name == '10p' and q >= 64:
        gate = .827 if part == 0 else .875
        offset *= .35
    elif name == '10f' and part == 0:
        gate = 1
    elif name == '11f' and part == 0 and q >= 148:
        # Keep the repeated C nimble and increasingly tentative.
        if 148 <= q < 172:
            v -= (q-148)*.3
            gate = .71
        if q >= 216:
            v -= 5
            gate = .65
    elif name == '13p' and part == 0:
        if length <= .25:
            v -= 3
            offset *= .45
        else:
            gate = 1.018
    elif name == '16p' and part == 0 and length <= .25:
        gate = .93
    elif name == '16f' and part >= 3:
        gate = .995
    elif name == '17p' and part == 2:
        offset *= .45
        gate = .977
    elif name == '17f' and part == 4:
        gate = .99
        offset = -4
    elif name == '18p' and part == 1:
        gate = .58 if length < 1 else .72
        offset = 0
    elif name == '19p' and 52 <= q < 71:
        gate = .99
    elif name == '19f' and q < 157.5:
        gate = [1.003,.91,.72,.84][part]
        if part == 0 and abs(q%3-1) < .01:
            v += 4
            offset += 11
    elif name == '20p':
        # Separate the two strands on the one staff. Hold the low G string
        # beneath the first two intervening sounds of the lament ground.
        if before is not None and after is not None:
            peak = key-max(before[2],after[2])
            low = min(before[2],after[2])-key
            anchor = before[2] == after[2]
            if key <= 60 and anchor and low >= 3:
                v += 8
                gate = 2.85
                offset -= 5
            elif peak >= 2:
                v += 4
                gate = 1.19
            elif anchor and abs(peak) >= 2 and key in (64,69,76):
                v -= 6
                gate = .74
            elif low >= 1 and key < 64:
                v += 3
                gate = 1.23
    elif name == '21f':
        if q >= 252:
            # A single player calls a final time. Nothing can sustain here
            # except the grand's own strings.
            v = {252:54, 253.5:47, 253.75:50, 254:57, 254.5:54, 255:51,
                 255.5:48, 256:49, 256.5:48, 257:46, 257.5:42, 257.75:43,
                 258:45}[q]
            gate = .81 if length <= .5 else .996
            offset = 0
        elif q >= 198 and length >= 10:
            v = 57 - .31*(q-198)
            gate = 1
        elif q >= 216:
            v = 53 - .38*(q-216) + {0:1, .5:3, .75:-4}[q%1]
            offset *= .4
            gate = .91
        elif 198 <= q < 216:
            gate = .988
    elif name == '22f' and part == 5:
        gate = 1
    elif name == '23f' and part == 2:
        gate = .998
    elif name == '24f' and q >= 244:
        # Twenty-five rising and resolving into two. Resist an over-bright
        # last arpeggio. Let the retreat through the chromatic third speak.
        if q < 249:
            v = 61 - 2.6*(q-244) + (3 if part in (7,10,24) else 0)
            if length == .5:
                v += 4
            if part == 0:
                v = 56
            gate = 1
        else:
            v = (54 if part == 7 else 51) - (q-249)*4
            gate = 1.012
            offset = 8 if part == 7 else -4
    elif name == '26f':
        offset = 0
    return v, gate, offset


def play(score):
    """Return a new performance and preserve all score-space coordinates."""
    name = score['p']
    points, breaths = map(marks,phrases[name])
    pulse = clock_for(score,points,breaths)
    contact, freedom, balance, transfers = touch[name]
    transfers = marks(transfers)
    cesura = {q for q,_ in breaths}
    entries = collections.defaultdict(set)
    for entry in score['entries']:
        entries[entry['voice']].add(round(entry['t'],4))
    notes = score['notes']
    lines = collections.defaultdict(list)
    chords = collections.Counter()
    for n in notes:
        lines[n[9]].append(n)
        chords[round(n[10],4)] += 1
    sounds = harmony(notes)
    middle = statistics.median(n[3] for n in notes)
    result = []
    for part, line in lines.items():
        line.sort(key=lambda n:n[10])
        typical = statistics.median(n[12] for n in line)
        local = statistics.median(n[3] for n in line)
        lean = inclination(line,sounds)
        groups = slurs(line,entries[part],cesura,lean,typical)
        attacks = []
        for i,n in enumerate(line):
            start, stop, key, written, bend, _, amp, _, _, _, q, theme, d = n
            before = line[i-1] if i else None
            after = line[i+1] if i+1 < len(line) else None
            prev = before[2] if before else key
            nxt = after[2] if after else key
            shape, entrance, lift = groups[i]
            arrival = round(q,4) in entries[part]
            motion = clamp(math.log2(d/typical), -1.5,1.5)
            rise = key - prev if not entrance else 0
            # Retain part of the original accents and old attack profile,
            # shedding level compensation for the old ensemble patches.
            color = clamp(.42*(written-local) + .23*(local-middle)
                          + 3*math.log2(amp), -8,8)
            focus = max([w for a,b,p,w in transfers if a <= q < b and p==part] or [0])
            attend = max([w for a,b,p,w in transfers if a <= q < b and p!=part] or [0])
            answer = 5.5*theme + 2.2*arrival
            line_weight = balance[part] if part < len(balance) else 0
            lead = max(answer,focus) + .3*min(answer,focus) + line_weight
            background = 0 if lead > 3 else -.48*attend
            # Space within the crowded works. Keep each subject above the
            # chord, even when ten or more new hammers would mask it.
            density = clamp(math.log2(chords[round(q,4)]/3),0,3)
            balance_cut = density * (2.7 if lead >= 4 else 5)
            if name in ('20f','21f','24f') and lead < 4:
                balance_cut += min(5, .65*max(0,len(sounds[id(n)])-5))
            stress = 3.6*lean[i] + 1.7*motion + .21*min(8,abs(rise))
            if lift and n[12]<1.4*typical:
                stress -= 1.6
            if key > 79:
                stress -= min(3,.18*(key-79))
            if key < 43 and lead < 4:
                stress -= min(4,.45*(43-key))
            base = curve(points,q,1)
            v = base + color + lead + background - balance_cut + shape + stress
            # Singers can lean behind the bass, repeated accompanimental
            # notes are kept steady. Save large hesitations that were
            # specifically written into VII and XI.
            offset = freedom * clamp(.10*lead + .075*shape + .37*lean[i]
                                     + .04*motion, -.55,1.25)
            if key <= 53 and lead < 4:
                offset -= freedom*.32
            if name in ('07f','11f'):
                old_offset = start - seconds(score['clock'],q)
                if abs(old_offset) > .012:
                    offset += old_offset * 680
            begin = seconds(pulse,q)
            duration = seconds(pulse,q+d) - begin
            old_time = seconds(score['clock'],q+d)-seconds(score['clock'],q)
            old_gate = clamp((stop-start)/old_time, .54,1.08)
            gate = .76*contact/100 + .24*old_gate
            if abs(key-nxt)<=2 and key != nxt:
                gate += .022
            if lead >= 4:
                gate = max(gate, .915 if contact < 90 else 1.006)
            if lead <= -2:
                gate -= .015
            if d > 2.5:
                gate = max(gate,.976)
            if lift:
                gate -= .055 if d>=1 else .09
            if not after and abs(q+d-score['end']) < .01:
                gate = 1
            v, gate, offset = treatment(name,n,before,after,v,base,offset,gate)
            # Limit high peaks gently, especially simultaneous stresses.
            if v > 79:
                v = 79 + 10*(1 - math.exp(-(v-79)/10))
            if v < 40 and name not in ('01p','09p'):
                v = 40 - 9*(1 - math.exp((v-40)/9))
            v = int(clamp(round(v), 14, 89))
            advance = min(.045, .18*duration)
            on = max(0,begin + clamp(offset/1000,-advance,advance))
            attacks.append((on, duration, gate, v))
        for i,n in enumerate(line):
            on, duration, gate, v = attacks[i]
            off = min(pulse[-1], on + duration*gate)
            if i+1<len(line):
                next_on = attacks[i+1][0]
                r = line[i+1]
                if n[2] == r[2]:
                    off = min(off,next_on - min(.044, .16*duration))
                elif gate > 1 and gate < 1.1 and abs(n[10]+n[12]-r[10]) < .001:
                    off = min(pulse[-1],next_on + min(.026, .11*duration))
                elif gate <= 1:
                    off = min(off,next_on+.010)
            assert on < off, (name,n)
            result.append([round(on,6),round(off,6),n[2],v,n[4],0,1,0,0,*n[9:]])
    # Simultaneous written unisons share an attack even if one line is
    # placed very slightly late against the chord. Keep separate durations.
    same_key = collections.defaultdict(list)
    for n in result:
        same_key[round(n[10],4),n[2],n[4]].append(n)
    for group in same_key.values():
        if len(group) > 1:
            onset = max(group,key=lambda n:n[3])[0]
            for n in group:
                n[0] = onset
    result.sort(key=lambda n:(n[0],n[9],n[2]))
    return dict(score, notes=result, clock=pulse, scoreTime=pulse[-1],
                seconds=round(pulse[-1]+score['seconds']-score['scoreTime'],6))


def validate(src, out):
    def material(score):
        return sorted((n[2],n[4],*n[9:]) for n in score['notes'])
    assert material(src)==material(out)
    assert all(a<b for a,b in zip(out['clock'],out['clock'][1:]))
    last = {}
    for n in out['notes']:
        assert len(n)==13 and 0<=n[0]<n[1]<=out['scoreTime']
        assert n[10] > last.get(n[9],-1)
        last[n[9]]=n[10]


def main(folder, target):
    target.mkdir(parents=True,exist_ok=True)
    assert phrases.keys()==touch.keys()
    for name in phrases:
        src = json.loads((folder/(name+'.json')).read_text())
        out = play(src)
        validate(src,out)
        (target/(name+'.json')).write_text(json.dumps(out,separators=(',',':'),
                                                       ensure_ascii=False)+'\n')
        velocities = sorted(n[3] for n in out['notes'])
        spread = [velocities[int(p*(len(velocities)-1))] for p in (0,.05,.50,.95,1)]
        print(name, len(velocities), round(src['scoreTime'],1), round(out['scoreTime'],1), *spread)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('python3 reading.py <air-dir> <takes-dir>')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
