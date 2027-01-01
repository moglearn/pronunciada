# Sample recordings: sources and licenses

The `.mp3` clips in this folder and in `clips/` are the only benchmark recordings in the repository.
Each of the nine below is an item of a **held-out test split** used in the benchmarks (results/SCOREBOARD.md), re-encoded to
MP3; the matching `.json` is Pronunciada's output for it plus the corpus labels. All three corpora
are licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), which permits
redistribution with attribution; these nine clips are unmodified apart from the re-encoding.

| file | corpus, split | prompt | corpus item |
|---|---|---|---|
| `en-clean.mp3` | speechocean762, test | It was good for me | `000240010` |
| `en-learner-1.mp3` | speechocean762, test | It was a beautiful day for a float | `014200206` |
| `en-learner-2.mp3` | speechocean762, test | Follow the link below to register | `021160249` |
| `de-native.mp3` | FLEURS `de_de`, test | Parisern sagt man nach, egozentrisch, unhöflich und arrogant zu sein. | test row id `12628233572987997427` |
| `es-native.mp3` | FLEURS `es_419`, test | Los luchadores compañeros de Luna también le rindieron homenaje. | one of the test recordings of this sentence |
| `fr-native.mp3` | FLEURS `fr_fr`, test | Les porcs sont porteurs de la maladie, qui est ensuite transmise à l'homme par les moustiques. | test row id `10991225759022624703` |
| `ja-native.mp3` | FLEURS `ja_jp`, test | そのため、単にラベルとして表記が追加されがちです。 | test row id `15637287613679762593` |
| `ko-native.mp3` | FLEURS `ko_kr`, test | 하지만 여전히 새에는 공룡처럼 보이게 하는 것들이 많습니다. | one of the test recordings of this sentence |
| `zh-learner-1.mp3` | OMPAL, test | 我家有四口人 | a French-L1 learner's test-split reading of this prompt |

Citations:

- **speechocean762**: Junbo Zhang, Zhiwen Zhang, Yongqing Wang, Zhiyong Yan, Qiong Song, Yukai
  Huang, Ke Li, Daniel Povey, Yujun Wang. "speechocean762: An Open-Source Non-native English
  Speech Corpus For Pronunciation Assessment." Interspeech 2021. https://www.openslr.org/101/
- **FLEURS**: Alexis Conneau, Min Ma, Simran Khanuja, Yu Zhang, Vera Axelrod, Siddharth Dalmia,
  Jason Riesa, Clara Rivera, Ankur Bapna. "FLEURS: Few-shot Learning Evaluation of Universal
  Representations of Speech." IEEE SLT 2022. https://huggingface.co/datasets/google/fleurs
- **OMPAL**: Hsieh et al. "OMPAL: Bridging Speech and Learning with an Open-Source Mandarin
  Pronunciation Assessment Corpus for Global Learners." Interspeech 2025,
  doi:10.21437/Interspeech.2025-983. https://github.com/phantomhsieh/OMPAL-corpus

Because these are test-split items, the benchmark numbers include them; they were chosen for
illustration after the benchmarks were run and nothing was tuned on them.

## The examples on the Samples page

`clips/` holds 50 recordings from the same test splits: 15 learners and one native speaker for each of 35 languages. They were
picked by hand as clear examples: in the learner recordings Pronunciada and the experts marked the same word, and in the native
recordings every word scored high. They do not show how often that happens; the benchmarks in results/ do.

The `.json` beside each clip is the whole result of Pronunciada 2.1.1 for the original recording, with four decimals. The
web copies are cut to the spoken part, brought to one loudness and re-encoded. `index.json` has the time cut from the front of each.

| file | corpus item | prompt |
|---|---|---|
| `en-float.mp3` | speechocean762 `014200206` | It was a beautiful day for a float. |
| `en-tuesday.mp3` | speechocean762 `011350027` | Starting on Tuesday it's back to work. |
| `en-have.mp3` | speechocean762 `096330009` | I would never have left. |
| `en-room.mp3` | speechocean762 `096290010` | I walked up to my room. |
| `en-put.mp3` | speechocean762 `096310015` | I put them back on and left. |
| `en-there.mp3` | speechocean762 `096100017` | There was nothing left for me. |
| `en-messed.mp3` | speechocean762 `096170006` | But now for the first time something had messed up. |
| `en-life.mp3` | speechocean762 `096180011` | This is the way of life. |
| `en-be.mp3` | speechocean762 `024510247` | Be the miracle you want to see in the world. |
| `en-without.mp3` | speechocean762 `096470008` | You can jump without me. |
| `zh-00200102.mp3` | OMPAL `00200102` | 我家有四口人 |
| `zh-00201515.mp3` | OMPAL `00201515` | 你看這是我們家 |
| `zh-00200413.mp3` | OMPAL `00200413` | 我的小狗叫黑黑 |
| `zh-00200711.mp3` | OMPAL `00200711` | 他的同學都叫他胖子 |
| `zh-00200801.mp3` | OMPAL `00200801` | 他們都很忙 |
| `ar-native.mp3` | FLEURS `561145265487455145` | يبدو هذا منطقياً، لأنك لا تشعر أن الأرض تتحرك، أليس كذلك؟ |
| `bg-native.mp3` | FLEURS `113374623158358895` | В архипелазите и езерата не е задължително да имаш яхта. |
| `ca-native.mp3` | FLEURS `10713141887559491421` | Al nord, la regió limita amb el Sahel, i al sud i oest amb l'Oceà Atlàntic. |
| `cs-native.mp3` | FLEURS `11071811541698964744` | V teplém klimatu Blízkého východu nebyl dům tolik důležitý. |
| `da-native.mp3` | FLEURS `16384910584977165412` | Det virker fornuftigt, for vi kan ikke mærke at jorden drejer rundt, vel? |
| `de-native.mp3` | FLEURS `15302963583449963904` | Doch viele Dinge an Vögeln sehen immer noch wie bei einem Dinosaurier aus. |
| `el-native.mp3` | FLEURS `16229135415844489517` | Στο θερμό κλίμα της Μέσης Ανατολής, η στέγη δεν ήταν τόσο σημαντική. |
| `en-native.mp3` | FLEURS `11665346626937246597` | Television reports show white smoke coming from the plant. |
| `es-native.mp3` | FLEURS `13418123362723585519` | Imagínese la pista de esquí como una ruta de senderismo. |
| `fi-native.mp3` | FLEURS `1287895697992732078` | Mutta linnuissa on paljon kaikenlaista, joka näyttää yhä hirmuliskoilta. |
| `fil-native.mp3` | FLEURS `10178204328744858069` | Tinatanggap ang mga pananaw ni Aristotle tungkol sa lahat ng usapin sa siyensya, kabilang ang sikolohiya. |
| `fr-native.mp3` | FLEURS `17596903299215091892` | Elle est plus fine au niveau des mers et plus épaisse sous les continents. |
| `he-native.mp3` | FLEURS `13067321935727059767` | כמובן שלמי שיודע שפה רומאנית יהיה קל יותר ללמוד פורטוגזית. |
| `hi-native.mp3` | FLEURS `11014623647783711221` | इंटरनेट, लोगों और अंतर-परस्पर संचार, दोनों के तत्वों को मिलाता है. |
| `hr-native.mp3` | FLEURS `14660686606651995354` | Prizori se prikazuju na piramidama, a razne piramide su osvijetljene. |
| `hu-native.mp3` | FLEURS `11289604497780294948` | A madarak még sok mindenben hasonlóan néznek ki, mint a dinoszauruszok. |
| `id-native.mp3` | FLEURS `14810443561289415318` | Di kepulauan dan danau, Anda tidak perlu kapal pesiar. |
| `it-native.mp3` | FLEURS `14437332586201340792` | Non serve per forza uno yacht per gli arcipelaghi e i laghi. |
| `ja-native.mp3` | FLEURS `12677001980660723842` | 群島や湖では、必ずしもヨットは必要ありません。 |
| `ko-native.mp3` | FLEURS `14960649607122274568` | 그래서 단순히 라벨로 표기했을 가능성이 높다. |
| `ms-native.mp3` | FLEURS `14012375659583288579` | Fikirkan laluan ski sebagai serupa dengan laluan mendaki. |
| `nb-native.mp3` | FLEURS `15033996914564511912` | Tenk på en skiløype som noe av det samme som en tursti. |
| `nl-native.mp3` | FLEURS `5424555050921986111` | Op televisiebeelden zie je witte rook van de plant af komen. |
| `pl-native.mp3` | FLEURS `10382354866123125555` | Tak więc kiedy pojawił się ołówek, stał się dobrym przyjacielem wielu osób. |
| `pt-native.mp3` | FLEURS `11844780464821256539` | O Aerosmith cancelou os shows restantes da sua turnê. |
| `ro-native.mp3` | FLEURS `16174387812778263498` | Aerosmith a anulat concertele rămase din turneu. |
| `ru-native.mp3` | FLEURS `15430310936563381460` | Важно различать глаголы и дополнения. |
| `sk-native.mp3` | FLEURS `12712793412380395654` | Lyžiarsku trasu považujte za podobnú turistickú trasu. |
| `sv-native.mp3` | FLEURS `13409990701296862188` | Det har gett oss tåget, bilen och många andra transportmedel. |
| `sw-native.mp3` | FLEURS `6470731234834672485` | Utambuzi huo pia unatoa ufahamu wa mageuko ya manyoya katika ndege. |
| `th-native.mp3` | FLEURS `16059936890257710077` | แต่นกมีอะไรหลายอย่างที่ยังคงดูเหมือนกับไดโนเสาร์ |
| `tr-native.mp3` | FLEURS `12479599340143078572` | Kayak rotasını, yürüyüş rotasının bir benzeri olarak düşünün. |
| `uk-native.mp3` | FLEURS `12162640166861921362` | Відкриття так само надає розуміння еволюції пір'я у птахів. |
| `vi-native.mp3` | FLEURS `10970996098314274277` | Tuy nhiên loài chim vẫn có rất nhiều điểm giống với khủng long. |
| `zh-native.mp3` | FLEURS `14171001004525376046` | 咖喱饭菜是一道以香草和香料为主的菜肴，并配以肉类或蔬菜。 |
