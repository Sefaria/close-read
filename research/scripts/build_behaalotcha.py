"""Build data/behaalotcha.json from harvest + cleaned verses + handcrafted narration.

Structure: overview → root-fork → for each of 5 themes: intro section → theme-fork → leaves.
Each leaf renders one of Nechama's gilyonot (3–4 of her cruxes + her closing question).
Audit trail: research/parshiyot/behaalotcha.md  +  behaalotcha-harvest/<theme>/<year>.json
"""
import json, re, unicodedata
from pathlib import Path

OUT = Path('/Users/levisrael/sefaria/close_read/data/behaalotcha.json')
V = json.load(open(Path(__file__).with_name('beha_verses.json')))

def nfc(obj):
    """Recursively NFC-normalize every string so verse text and word-group
    phrases share identical combining-mark ordering (else highlights silently fail)."""
    if isinstance(obj, str):
        return unicodedata.normalize('NFC', obj)
    if isinstance(obj, dict):
        return {k: nfc(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [nfc(v) for v in obj]
    return obj

# ── helpers ──────────────────────────────────────────────────────────
def he_en(he, en):
    return {"he": he, "en": en}

def lbl(en, he=None):
    return {"he": he, "en": en} if he else {"en": en}

def _vnum(k):
    c, v = k.split(':'); return int(c), int(v)

def panel(ref, vkeys, words):
    """Build a primaryText: join chosen verses, inserting … across gaps."""
    he_parts, en_parts = [], []
    prev = None
    for k in vkeys:
        c, v = _vnum(k)
        if prev is not None and (c, v) != (prev[0], prev[1] + 1):
            he_parts.append('…'); en_parts.append('…')
        he_parts.append(V[k]['he']); en_parts.append(V[k]['en'])
        prev = (c, v)
    return {"ref": ref, "he": ' '.join(he_parts), "en": ' '.join(en_parts), "words": words}

def N(sid, n, text, highlight=None, effect=None):
    d = {"id": f"{sid}-{n}", "type": "narration", "text": {"en": text}}
    if highlight: d["highlight"] = highlight
    if effect: d["effect"] = effect
    return d

def C(sid, n, source, ref, label, he, en, highlight=None, annotation=None, effect=None):
    d = {"id": f"{sid}-{n}", "type": "commentary", "source": source, "ref": ref,
         "sourceLabel": label, "text": he_en(he, en)}
    if highlight: d["highlight"] = highlight
    if annotation: d["annotation"] = {"en": annotation}
    if effect: d["effect"] = effect
    return d

def Q(sid, n, text, highlight=None):
    d = {"id": f"{sid}-{n}", "type": "question", "text": {"en": text}, "effect": "pulse"}
    if highlight: d["highlight"] = highlight
    return d

# source-label shorthands
RASHI = lbl("Rashi", "רש״י")
RAMBAN = lbl("Ramban", "רמב״ן")
IBNEZRA = lbl("Ibn Ezra", "אבן עזרא")

sections = []

# ═════════════════════════════════════════════════════════════════════
# OVERVIEW
# ═════════════════════════════════════════════════════════════════════
sections.append({
    "id": "ov",
    "title": {"en": "Overview"},
    "primaryText": panel("Numbers 8:2", ["8:2"], {
        "behaalotcha": he_en("בְּהַעֲלֹתְךָ אֶת הַנֵּרֹת", "When you mount the lamps"),
        "menorah": he_en("פְּנֵי הַמְּנוֹרָה", "the lampstand"),
        "shivat": he_en("שִׁבְעַת הַנֵּרוֹת", "the seven lamps"),
    }),
    "steps": [
        N("ov", 1, "The parsha is named Beha'alotcha — “when you mount the lamps.”", ["behaalotcha"]),
        N("ov", 2, "It opens with Aaron kindling the seven lamps of the menorah.", ["menorah", "shivat"]),
        N("ov", 3, "Nechama Leibowitz returned to this parsha twenty-seven times between 1942 and 1971."),
        N("ov", 4, "Not once did she make the menorah the headline of a gilayon. In thirty years, the image the parsha is named for held nothing she chose to teach.", effect="glow"),
        N("ov", 5, "Every one of her sheets begins later — at the cloud, the trumpets, the craving for meat, the slander of Moses."),
        N("ov", 6, "The human crises of chapters 9 through 12 held almost everything."),
        N("ov", 7, "Her gilyonot cluster around five passages. Choose one, then choose her angle across the decades, and walk the sheet she actually wrote."),
    ]
})

# ═════════════════════════════════════════════════════════════════════
# ROOT FORK
# ═════════════════════════════════════════════════════════════════════
sections.append({
    "id": "root-fork", "type": "decision", "level": 0,
    "prompt": {"en": "Where would you like to begin?"},
    "branches": [
        {"id": "murmurers", "label": {"en": "The Murmurers"},
         "blurb": {"en": "Numbers 11 — the craving for meat, the contempt for the manna, Moses at the end of his strength. Her largest cluster: ten gilyonot, 1942–1963."},
         "target": "section-murmurers"},
        {"id": "miriam", "label": {"en": "Miriam & the Uniqueness of Moses"},
         "blurb": {"en": "Numbers 12 — the Cushite woman, the prophet like no other, and Aaron's plea for his sister. Seven gilyonot, 1943–1970."},
         "target": "section-miriam"},
        {"id": "ark", "label": {"en": "When the Ark Journeyed"},
         "blurb": {"en": "Numbers 10:35–36 — two verses bracketed by inverted letters, which the Sages called “a book unto itself.” Three gilyonot across thirty years."},
         "target": "section-ark"},
        {"id": "elders", "label": {"en": "The Elders & Eldad and Medad"},
         "blurb": {"en": "Numbers 11:16–29 — the spirit spreads to seventy, and to two who stayed behind. Joshua bristles; Moses does not. 1946 and 1957."},
         "target": "section-elders"},
        {"id": "cloud", "label": {"en": "The Cloud & the Trumpets"},
         "blurb": {"en": "Numbers 9:15–10:10 — how Israel knew to move and to camp, and the silver trumpets that called and remembered. 1967 and 1969."},
         "target": "section-cloud"},
    ]
})

# ═════════════════════════════════════════════════════════════════════
# THEME 1 — THE MURMURERS (Num 11)
# ═════════════════════════════════════════════════════════════════════
MURM_INTRO_WORDS = {
    "kemitonenim": he_en("כְּמִתְאֹנְנִים", "complaining bitterly"),
    "vayishma": he_en("וַיִּשְׁמַע יְהֹוָה וַיִּחַר אַפּוֹ", "The Lord heard and was incensed"),
    "miyaakhilenu": he_en("מִי יַאֲכִלֵנוּ בָּשָׂר", "If only we had meat to eat"),
    "chinam": he_en("בְּמִצְרַיִם חִנָּם", "free in Egypt"),
    "elhaman": he_en("אֶל הַמָּן עֵינֵינוּ", "this manna to look to"),
}
sections.append({
    "id": "section-murmurers",
    "title": {"en": "The Murmurers"},
    "primaryText": panel("Numbers 11:1, 4–6", ["11:1", "11:4", "11:5", "11:6"], MURM_INTRO_WORDS),
    "steps": [
        N("mi", 1, "Three days out from Sinai, the people begin to complain."),
        N("mi", 2, "The Torah does not even say what about. It only says they were “like complainers,” and that it was evil in the ears of the Lord.", ["kemitonenim", "vayishma"]),
        N("mi", 3, "Then the craving: if only we had meat. We remember the fish we ate free in Egypt.", ["miyaakhilenu", "chinam"]),
        N("mi", 4, "And the contempt for the gift that kept them alive: nothing at all — nothing but this manna.", ["elhaman"], effect="glow"),
        N("mi", 5, "Nechama wrote ten gilyonot on this chapter — more than on any passage in the parsha. Below: three of her angles, across two decades."),
    ]
})
sections.append({
    "id": "murmurers-fork", "type": "decision", "level": 1,
    "prompt": {"en": "Which of Nechama's angles on the murmurers?"},
    "branches": [
        {"id": "m-1942", "label": {"en": "1942 — What Was the Sin?"},
         "blurb": {"en": "Her first treatment. What is a complaint “like” a complaint? The manna the people scorned and the Torah defended — and Moses begging to die."},
         "target": "murmurers-1942"},
        {"id": "m-1951", "label": {"en": "1951 — The Quail"},
         "blurb": {"en": "How could Moses of all people doubt that God could provide? Rabbi Akiva and Rabbi Shimon split — and the fish that “need no slaughter.”"},
         "target": "murmurers-1951"},
        {"id": "m-1963", "label": {"en": "1963 — Taberah"},
         "blurb": {"en": "Why did God hear the first complaint, but Moses the second? A late, close reading of a single word — and the force of one letter, the kaf."},
         "target": "murmurers-1963"},
    ]
})

# ── Murmurers 1942 ──
sections.append({
    "id": "murmurers-1942",
    "title": {"en": "1942 · What Was the Sin?"},
    "primaryText": panel("Numbers 11:1, 6–7, 12, 15", ["11:1", "11:6", "11:7", "11:12", "11:15"], {
        "kemitonenim": he_en("כְּמִתְאֹנְנִים", "complaining bitterly"),
        "elhaman": he_en("אֶל הַמָּן עֵינֵינוּ", "this manna to look to"),
        "vehaman": he_en("וְהַמָּן כִּזְרַע גַּד", "the manna was like coriander seed"),
        "haritti": he_en("הֶאָנֹכִי הָרִיתִי", "Did I produce"),
        "kakha": he_en("וְאִם כָּכָה אַתְּ עֹשֶׂה לִּי", "If You would deal thus with me"),
        "beraati": he_en("וְאַל אֶרְאֶה בְּרָעָתִי", "see no more of my wretchedness"),
    }),
    "steps": [
        N("m42", 1, "Gilayon תש״ב / 1942. Nechama's first sheet on the parsha, and she opens at the very first word of the trouble."),
        N("m42", 2, "First crux: the Torah says the people were “like complainers.” Like? What was the sin?", ["kemitonenim"]),
        C("m42", 3, "Rashi", "Rashi on Numbers 11:1", RASHI,
          "אין מתאוננים אלא לשון עלילה — מבקשים עלילה האיך לפרוש מאחרי המקום, וכן הוא אומר בשמשון: ‏\"כִּי תֹאֲנָה הוּא מְבַקֵּשׁ\".",
          "“Mitonenim” means seeking a pretext: they were looking for a pretext to break away from following the Omnipresent — as it says of Samson, “he was seeking a pretext.”",
          ["kemitonenim"],
          "For Rashi the complaint is a cover story. They were not in pain; they wanted a reason to leave."),
        C("m42", 4, "Ramban", "Ramban on Numbers 11:1", RAMBAN,
          "כי כאשר נתרחקו מהר סיני ובאו בתוך המדבר הגדול והנורא, היו מצטערים בעצמם... \"כמתאוננים\" כי היו מדברים במר נפשם כאשר יעשו הכואבים. והיה רע בעיני ה', שהיה להם ללכת אחריו בשמחה ובטוב לבב מרוב כל טובה אשר נתן להם.",
          "When they left Sinai and came into the great and terrible wilderness, they grieved within themselves — “like complainers,” speaking from bitterness of soul as people in pain do. And this was evil in God's eyes, for they ought to have followed Him with joy and a glad heart, from all the good He had given them.",
          ["kemitonenim"],
          "Ramban reverses Rashi: the pain was real. The sin was not a lie — it was answering kindness with bitterness instead of joy.", effect="glow"),
        Q("m42", 5, "Two readings of one word: a pretext, or genuine pain? On Rashi's reading what is the offense — and on Ramban's, where exactly does it lie?", ["kemitonenim"]),

        N("m42", 6, "Second crux: the people scorn the manna — and one verse later the Torah praises it.", ["elhaman", "vehaman"]),
        C("m42", 7, "Rashi", "Rashi on Numbers 11:7", RASHI,
          "מי שאמר זו לא אמר זו. ישראל אומרים \"בִּלְתִּי אֶל הַמָּן עֵינֵינוּ\", והקדוש ברוך הוא הכתיב בתורה \"וְהַמָּן כִּזְרַע גַּד\"... כלומר: רְאו באי עולם על מה מתלוננים בני!",
          "The one who said this did not say that. Israel said, “nothing but this manna”; but the Holy One wrote in the Torah, “the manna was like coriander seed…” — as if to say: See, people of the world, what My children were complaining about!",
          ["vehaman"],
          "Rashi hears two speakers in two adjacent verses. The people's scorn, then God's rebuttal — printed back to back so the reader judges between them.", effect="glow"),
        C("m42", 8, "Rashbam", "Rashbam on Numbers 11:7", lbl("Rashbam", "רשב״ם"),
          "נראה קשה ויבש, ולכך היו אומרים \"ונפשנו יבשה\"... אבל לאחר טחינה היה טעמו כטעם לשד השמן. ולפיכך \"וישמע ה' ויחר אפו\" — שכשרוצים טוחנים אותו ונעשה כשמן, ואין מאכלם יבש.",
          "It looked hard and dry, so they said “our gullets are dried out.” But once ground, it tasted rich as cream. That is why “the Lord heard and was angry” — for if they wished, they ground it and it turned oily; their food was never dry at all.",
          ["vehaman"],
          "Rashbam (Rashi's grandson, 12th-c. France) answers the same puzzle differently: the manna only seemed dry. Their complaint was not wicked — it was simply false."),

        N("m42", 9, "Third crux: the manna defended, Moses breaks. He answers God as a mother who cannot carry the child she did not bear.", ["haritti"]),
        C("m42", 10, "Rashi", "Rashi on Numbers 11:15", RASHI,
          "\"וְאִם כָּכָה אַתְּ עֹשֶׂה לִּי\" — תשש כוחו של משה כנקבה, כשהראהו הקדוש ברוך הוא הפורענות שהוא עתיד להביא עליהם על זאת. אמר לפניו: אם כן, הרגני תחילה.",
          "“If You would deal thus with me” — the word ‘You’ is feminine: Moses' strength grew weak as a woman's, when the Holy One showed him the punishment He would bring upon them for this. He said: if so, kill me first.",
          ["kakha"],
          "Rashi reads a feminine pronoun where we expect a masculine one. The grammar itself carries Moses' collapse: the leader, shown what is coming, asks to die before he sees it."),
        C("m42", 11, "Rashi", "Rashi on Numbers 11:15", RASHI,
          "\"וְאַל אֶרְאֶה בְּרָעָתִי\" — בְּרָעָתָם היה לו לכתוב, אלא שכינה הכתוב. וזה אחד מתיקוני סופרים בתורה.",
          "“Let me see no more of my wretchedness” — it should have said “their wretchedness,” but Scripture softened it. This is one of the scribal emendations in the Torah.",
          ["beraati"],
          "Moses means the people's ruin, not his own. The verse euphemizes — turning their evil into his — to keep the harsh word off the nation."),
        Q("m42", 12, "Why does Scripture put the people's destruction into Moses' mouth as “my wretchedness” — and why does Rashi prefer the scribal-emendation reading over the plain sense?", ["beraati"]),
    ]
})

# ── Murmurers 1951 (the quail) ──
sections.append({
    "id": "murmurers-1951",
    "title": {"en": "1951 · The Quail"},
    "primaryText": panel("Numbers 11:4, 13, 21–22", ["11:4", "11:13", "11:21", "11:22"], {
        "miyaakhilenu": he_en("מִי יַאֲכִלֵנוּ בָּשָׂר", "If only we had meat to eat"),
        "tenalanu": he_en("תְּנָה לָּנוּ בָשָׂר", "Give us meat to eat"),
        "sheshmeot": he_en("שֵׁשׁ מֵאוֹת אֶלֶף רַגְלִי", "six hundred thousand foot soldiers"),
        "yishachet": he_en("הֲצֹאן וּבָקָר יִשָּׁחֵט", "flocks and herds be slaughtered"),
        "dgeihayam": he_en("כׇּל דְּגֵי הַיָּם יֵאָסֵף", "all the fish of the sea be gathered"),
    }),
    "steps": [
        N("m51", 1, "Gilayon תשי״א / 1951. The sheet she titles הַשְּׂלָו — the quail — and she begins with the words the people use, and the words they don't."),
        N("m51", 2, "First crux: the cry shifts. The people say “who will feed us meat”; Moses, repeating it to God, says “give us meat.”", ["miyaakhilenu", "tenalanu"]),
        N("m51", 3, "The same demand, but the grammar has hardened — from a wish into an order. Why does the cry change shape as it passes from the people, to Moses, to God?", ["miyaakhilenu", "tenalanu"]),
        Q("m51", 4, "Compare the three forms of the demand across the chapter. What does each change of wording reveal about who is speaking — and how they hear the complaint?", ["miyaakhilenu", "tenalanu"]),

        N("m51", 5, "Second crux — the one she returns to most. Moses doubts that God can supply meat for so many. Abarbanel asks the hard question:", ["sheshmeot"]),
        C("m51", 6, "Abarbanel", "Abarbanel on Numbers 11", lbl("Abarbanel", "אברבנאל"),
          "איך לא האמין אדון הנביאים בדבר האלוקים ויכולת בורא עולם — הן הכה צור ויזובו מים והוריד המן? ואיך יצא מפי קדוש ה' כפירה כזאת בחוק היכולת האלוקית?",
          "How could the master of the prophets not believe in God's word and the Creator's power — He who struck the rock and water gushed, who brought down the manna? How could such a denial of divine power leave the mouth of God's holy one?",
          ["sheshmeot"],
          "Abarbanel (15th-c. Spain) sharpens the scandal: the question is not whether Moses was forgiven, but how Moses could doubt at all."),
        C("m51", 7, "Talmud", "Sifrei / Rashi on Numbers 11:22", lbl("Rabbi Akiva & Rabbi Shimon", "ר׳ עקיבא ור׳ שמעון"),
          "רבי עקיבא אומר: הכל כמשמעו — מי יספיק להם? ואיזו קשה, זו או \"שמעו נא המורים\"? רבי שמעון אומר: חס ושלום, לא עלתה על דעתו של אותו צדיק כך... אלא: ואחר כך תהרוג אומה גדולה כזו? וכי שבחך הוא זה?",
          "Rabbi Akiva says: take it literally — could enough be found for them? And which is worse, this or “Hear now, you rebels”? Rabbi Shimon says: God forbid — such a thought never entered that righteous man's mind. Rather Moses meant: and then You will kill so great a nation? Is that to Your praise?",
          ["yishachet"],
          "A real mahloket. Rabbi Akiva reads a genuine lapse of faith — worse, he says, than Moses' sin at the rock. Rabbi Shimon refuses: Moses never doubted; he was protesting the punishment to come.", effect="glow"),
        Q("m51", 8, "Whose Moses is yours — Rabbi Akiva's, who falters, or Rabbi Shimon's, who never doubts? What does each pay for its reading?", ["sheshmeot", "yishachet"]),

        N("m51", 9, "Third crux: a single odd word. Of cattle the verse says “slaughtered”; of fish, “gathered.” The Talmud reads law out of the difference.", ["yishachet", "dgeihayam"]),
        C("m51", 10, "Talmud", "Chullin 27b", lbl("Chullin 27b", "חולין כ״ז."),
          "דגים — מנלן דלאו בני שחיטה נינהו? משום דכתיב \"הַצֹּאן וּבָקָר יִשָּׁחֵט... אִם אֶת כָּל דְּגֵי הַיָּם יֵאָסֵף\" — באסיפה בעלמא סגי להו.",
          "From where do we know that fish require no ritual slaughter? Because it is written, “flocks and herds be slaughtered… or all the fish of the sea be gathered” — mere gathering suffices for them.",
          ["dgeihayam"],
          "The Gemara hears halakhah inside Moses' rhetorical despair: he says “gathered” of the fish, not “slaughtered,” because fish are not subject to slaughter at all."),
        Q("m51", 11, "But quail are birds, and birds do require slaughter — so why does the next passage also say the people “gathered” the quail? Resolve the Talmud's own difficulty.", ["dgeihayam"]),
    ]
})

# ── Murmurers 1963 (Taberah) ──
sections.append({
    "id": "murmurers-1963",
    "title": {"en": "1963 · Taberah"},
    "primaryText": panel("Numbers 11:1, 10", ["11:1", "11:10"], {
        "vayehihaam": he_en("וַיְהִי הָעָם", "The people took"),
        "kemitonenim": he_en("כְּמִתְאֹנְנִים", "complaining bitterly"),
        "vayishmahashem": he_en("וַיִּשְׁמַע יְהֹוָה וַיִּחַר אַפּוֹ", "The Lord heard and was incensed"),
        "vayishmamoshe": he_en("וַיִּשְׁמַע מֹשֶׁה אֶת הָעָם בֹּכֶה", "Moses heard the people weeping"),
    }),
    "steps": [
        N("m63", 1, "Gilayon תשכ״ג / 1963. Twenty-one years after her first sheet, she returns to the same chapter — and reads it slower than ever."),
        N("m63", 2, "First crux: of the first complaint the Torah says the Lord heard it. Of the second, that Moses heard it. Why the change of listener?", ["vayishmahashem", "vayishmamoshe"]),
        Q("m63", 3, "Why, at the murmuring, does it say “the Lord heard,” but at the weeping for meat, “Moses heard”? What shifts between the two scenes?", ["vayishmahashem", "vayishmamoshe"]),

        N("m63", 4, "Second crux: that elusive word again — “like complainers.” The Sifrei records the Tannaim splitting over its root.", ["kemitonenim"]),
        C("m63", 5, "Talmud", "Sifrei Bamidbar 85", lbl("Sifrei (the Tannaim)", "ספרי"),
          "ר' אליעזר אומר: אין \"כמתאוננים\" אלא כמתלהמים, וכן הוא אומר \"דברי נרגן כמתלהמים\". ר' יהודה אומר: כמדוים את עצמם. רבי אומר: \"כמתאוננים רע\" — אין רע אלא עבודה זרה.",
          "Rabbi Eliezer says: “mitonenim” means grumblers, as in “the words of a grumbler.” Rabbi Yehuda says: those who make themselves sick. Rabbi says: “complaining evil” — and “evil” means idolatry.",
          ["kemitonenim"],
          "Three Tannaim, three roots: grumbling, self-affliction, idolatry. The whole later debate — Rashi, Ramban, Ibn Ezra — grows from choosing among them."),
        C("m63", 6, "Ramban", "Ramban on Numbers 11:1", RAMBAN,
          "אמר ר' אברהם: מגזרת אָוֶן, שדברו דברי אָוֶן. ואינו נכון, כי למה יכסה הכתוב על חטאם ולא יגידנו כאשר עשה בכל המקומות?",
          "Ibn Ezra said: from the root “aven” (iniquity) — they spoke iniquitous words. But this is not correct: why would Scripture conceal their sin instead of telling it openly, as it does everywhere else?",
          ["kemitonenim"],
          "Ramban will not accept Ibn Ezra's reading precisely because it makes the verse coy. His own answer — pain, not pretext — is built to explain why the Torah is vague here and nowhere else."),

        N("m63", 7, "Third crux: she narrows all the way down to one letter — the kaf of כְּמִתְאֹנְנִים, “like complainers.” What is it doing?", ["kemitonenim"]),
        C("m63", 8, "Abarbanel", "Shadal on Numbers 11:1", lbl("Shadal", "שד״ל"),
          "ה\"כף\" עניינה תיכף ומיד שהיה זה היה גם זה. כמו \"וַיְהִי כְּמֵשִׁיב יָדוֹ וְהִנֵּה יָצָא אָחִיו\" — תכף שהשיב ידו יצא אחיו. אף כאן: תיכף שהתאוננו, מיד היו דבריהם רעים באזני ה'.",
          "The kaf means: the moment one thing happened, so did the other — as in “as he drew back his hand, out came his brother.” So here: the instant they complained, at once their words were evil in the ears of the Lord.",
          ["vayehihaam", "vayishmahashem"],
          "Shadal (19th-c. Italy) hears not “like” but “as soon as.” The kaf is not approximation — it is immediacy. No sooner did the murmur form than God heard it."),
        Q("m63", 9, "If the kaf means “as soon as,” the sin needs no softening — it was instantly heard. How does that reading differ from Ramban's, who needed the kaf to blur the offense?", ["kemitonenim"]),
    ]
})

# ═════════════════════════════════════════════════════════════════════
# THEME 2 — MIRIAM & THE UNIQUENESS OF MOSES (Num 12)
# ═════════════════════════════════════════════════════════════════════
MIRIAM_INTRO_WORDS = {
    "vatedaber": he_en("וַתְּדַבֵּר מִרְיָם וְאַהֲרֹן", "Miriam and Aaron spoke against Moses"),
    "hakushit": he_en("הָאִשָּׁה הַכֻּשִׁית", "the Cushite woman"),
    "harak": he_en("הֲרַק אַךְ בְּמֹשֶׁה", "only through Moses"),
    "anav": he_en("וְהָאִישׁ מֹשֶׁה עָנָו מְאֹד", "Moses himself was very humble"),
}
sections.append({
    "id": "section-miriam",
    "title": {"en": "Miriam & the Uniqueness of Moses"},
    "primaryText": panel("Numbers 12:1–3", ["12:1", "12:2", "12:3"], MIRIAM_INTRO_WORDS),
    "steps": [
        N("mr", 1, "Miriam and Aaron speak against Moses — because of a Cushite woman.", ["vatedaber", "hakushit"]),
        N("mr", 2, "And then the real grievance: has the Lord spoken only through Moses? Has He not spoken through us as well?", ["harak"]),
        N("mr", 3, "Between the slander and God's answer, the Torah pauses to say one thing about Moses: he was the humblest man on earth.", ["anav"], effect="glow"),
        N("mr", 4, "Nechama wrote seven gilyonot on this chapter. Three of her angles follow — on the sin, on the prophet, and on the brother who begged for mercy."),
    ]
})
sections.append({
    "id": "miriam-fork", "type": "decision", "level": 1,
    "prompt": {"en": "Which of Nechama's angles on Miriam and Moses?"},
    "branches": [
        {"id": "mr-1943", "label": {"en": "1943 — The Cushite Woman"},
         "blurb": {"en": "Who was she — Zipporah, or a queen of Cush? The psychology of Miriam's sin, and why the Torah calls Moses humble in the same breath."},
         "target": "miriam-1943"},
        {"id": "mr-1962", "label": {"en": "1962 — Why Were You Not Afraid?"},
         "blurb": {"en": "God's rebuke, and the prophet like no other. Rashi turns the verse inside out; the Gemara counts Moses' three rewards; the Netziv hears mercy inside the anger."},
         "target": "miriam-1962"},
        {"id": "mr-1966", "label": {"en": "1966 — Aaron's Plea"},
         "blurb": {"en": "The most human leaf. Aaron, who cannot heal his sister, turns to the brother he wronged: let her not be as one dead. Half our own flesh."},
         "target": "miriam-1966"},
    ]
})

# ── Miriam 1943 ──
sections.append({
    "id": "miriam-1943",
    "title": {"en": "1943 · The Cushite Woman"},
    "primaryText": panel("Numbers 12:1–3, 6, 8", ["12:1", "12:2", "12:3", "12:6", "12:8"], {
        "hakushit": he_en("הָאִשָּׁה הַכֻּשִׁית", "the Cushite woman"),
        "vatedaber": he_en("וַתְּדַבֵּר מִרְיָם וְאַהֲרֹן", "Miriam and Aaron spoke against Moses"),
        "anav": he_en("וְהָאִישׁ מֹשֶׁה עָנָו מְאֹד", "Moses himself was very humble"),
        "bamareh": he_en("בַּמַּרְאָה אֵלָיו אֶתְוַדָּע", "I make Myself known to them in a vision"),
        "pehelpeh": he_en("פֶּה אֶל פֶּה אֲדַבֶּר בּוֹ", "I speak mouth to mouth"),
        "temunat": he_en("וּתְמֻנַת יְהֹוָה יַבִּיט", "he beholds the Lord’s likeness"),
    }),
    "steps": [
        N("mr43", 1, "Gilayon תש״ג / 1943. Her first sheet on the chapter, and she opens with the question the commentators cannot agree on: who was the Cushite woman?", ["hakushit"]),
        C("mr43", 2, "Rashi", "Rashi on Numbers 12:1", RASHI,
          "\"האשה הכשית\" — מגיד שהכל מודים ביופייה כשם שהכל מודים בשחרותו של כושי. \"על אודות האשה\" — על אודות גירושיה. מה שכולן נאות במעשיהן, וזאת נאה בכל.",
          "“The Cushite woman” — this tells us that all acknowledged her beauty, just as all acknowledge the blackness of a Cushite. “Because of the woman” — because of her being divorced. This woman was lovely in every respect.",
          ["hakushit"],
          "For Rashi (following the Sifrei) the Cushite is Zipporah, called “Cushite” for her beauty, and the grievance is that Moses had separated from her."),
        C("mr43", 3, "Rashbam", "Rashbam on Numbers 12:1", lbl("Rashbam", "רשב״ם"),
          "כדכתיב בדברי הימים דמשה: רבנו מלך היה מארץ כוש ארבעים שנה ולקח מלכה אחת ולא שכב עמה. והם לא ידעו כשדיברו בו שלא נזקק לה. שאם בשביל צפורה דיברו, מה צורך לפרש \"כי אשה כושית לקח\"?",
          "As told in the Chronicle of Moses: he reigned over the land of Cush forty years and took a queen but never lay with her. Miriam and Aaron did not know he had kept apart from her. For if they spoke about Zipporah, why would the verse need to say “he had married a Cushite woman”?",
          ["hakushit"],
          "Rashbam breaks with his grandfather Rashi: the Cushite is a literal Cushite — an African queen Moses married and never touched — and the plain sense, he argues, demands it.", effect="glow"),
        Q("mr43", 4, "What exactly did Miriam accuse Moses of — neglecting Zipporah, or marrying a foreigner? And how does each reading account for the verse repeating “he had married a Cushite woman”?", ["hakushit", "vatedaber"]),

        N("mr43", 5, "Second crux: not what Miriam said, but why she said it. Nechama reaches for a moralist of the soul.", ["vatedaber"]),
        C("mr43", 6, "Abarbanel", "Chovot HaLevavot, Yichud HaMaaseh 5", lbl("Chovot HaLevavot", "חובות הלבבות"),
          "אם יהיה בחבריך מי שיש לו יתרון עליך בעבודת האל ומעשהו טוב ממעשיך, יסיתך היצר בו ויאמר לך: ...השיא עליו וקנא בו, וחקור על מומיו, ואם תוכל להוציא עליו דיבת שקר כדי להפחית שמו — עשה! ...וכבר ידעת מה שאירע את מרים.",
          "If among your companions there is one who surpasses you in the service of God, the evil impulse will incite you against him: envy him, hunt for his faults, and if you can spread a false rumor to diminish his name — do it! And you already know what happened to Miriam.",
          ["vatedaber"],
          "Bachya ibn Pakuda (11th-c. Spain) names the mechanism: slander is envy of the one who stands closer to God. Miriam's sin is the soul's reflex against a holier sibling."),

        N("mr43", 7, "Third crux: why, of all moments, does the Torah call Moses humble here?", ["anav"]),
        C("mr43", 8, "Ramban", "Ramban on Numbers 12:3", RAMBAN,
          "להגיד כי השם קינא לו בעבור ענוותנותו, כי הוא לא יענה על ריב לעולם אף אם ידע... אלא שכבש משה על הדבר, יזכיר ענוותנותו שסבל ולא ענם, והשם קינא לו.",
          "To tell us that God grew jealous on his behalf because of his humility — for Moses would never answer a quarrel, even when he knew of it. He suppressed the matter; the verse records the humility with which he bore it and did not answer them, and so God took up his cause.",
          ["anav"],
          "The note on Moses' humility is not a digression. It explains why God Himself had to defend him: Moses was too humble to defend himself.", effect="glow"),

        N("mr43", 9, "And God's defense names the difference between Moses and every other prophet — in a vision, in a dream, but with Moses, mouth to mouth.", ["bamareh", "pehelpeh"]),
        C("mr43", 10, "Ramban", "Mishneh Torah, Yesodei HaTorah 7:6", lbl("Rambam", "רמב״ם"),
          "כל הנביאים אין רואין מראה הנבואה אלא בחלום בחזיון לילה... אבל משה רבנו — \"פה אל פה אדבר בו\", בלא חידה ובלא משל, אלא רואה הדבר על בוריו.",
          "All the prophets see their vision only in a dream, in a night-vision… but of Moses our teacher it says, “mouth to mouth I speak with him,” without riddle and without parable — he beholds the matter in its clarity.",
          ["pehelpeh", "temunat"],
          "Maimonides (12th c.) makes the grammatical contrast a doctrine: every other prophecy is mediated, dimmed, dreamlike. Moses alone receives it waking and direct. That is what Miriam failed to grasp."),
        Q("mr43", 11, "What is the difference between “in a vision” and “mouth to mouth” — and why does Miriam's mistake about it cost her so much?", ["bamareh", "pehelpeh", "temunat"]),
    ]
})

# ── Miriam 1962 ──
sections.append({
    "id": "miriam-1962",
    "title": {"en": "1962 · Why Were You Not Afraid?"},
    "primaryText": panel("Numbers 12:6, 8–9", ["12:6", "12:8", "12:9"], {
        "bamareh": he_en("בַּמַּרְאָה אֵלָיו אֶתְוַדָּע", "I make Myself known to them in a vision"),
        "temunat": he_en("וּתְמֻנַת יְהֹוָה יַבִּיט", "he beholds the Lord’s likeness"),
        "madua": he_en("וּמַדּוּעַ לֹא יְרֵאתֶם", "How then did you not shrink"),
        "vayichar": he_en("וַיִּחַר אַף יְהֹוָה בָּם וַיֵּלַךְ", "Still incensed with them, the Lord departed"),
    }),
    "steps": [
        N("mr62", 1, "Gilayon תשכ״ב / 1962. She names this sheet after God's rebuke: “and why were you not afraid to speak against My servant, against Moses?”", ["madua"]),
        N("mr62", 2, "First crux: Rashi will not let the verse stay in the first person. God says “I make Myself known to him in a vision” — Rashi rewrites it.", ["bamareh"]),
        C("mr62", 3, "Rashi", "Rashi on Numbers 12:6", RASHI,
          "\"ה' במראה אליו אתודע\" — שכינת שמי אינה נגלית עליו באספקלריא המאירה, אלא בחלום וחזיון.",
          "“The Lord — in a vision I make Myself known to him”: the Presence of My Name is not revealed to him in the clear glass, but only in a dream and a vision.",
          ["bamareh"],
          "Rashi turns the verse's positive, first-person statement into a negative, third-person one: not “I reveal Myself,” but “My Presence does not appear except dimly.” The grade of ordinary prophecy is defined by what it lacks."),
        Q("mr62", 4, "Why does Rashi recast God's plain “I make Myself known to him” as “My Presence is not revealed except in a dream”? What does the negative form add?", ["bamareh"]),

        N("mr62", 5, "Second crux: and Moses' reward — that he beholds the Lord's likeness. The Gemara hears in it a measure-for-measure.", ["temunat"]),
        C("mr62", 6, "Talmud", "Berakhot 7a", lbl("Berakhot 7a", "ברכות ז."),
          "אמר ר' שמואל בר נחמני אמר ר' יונתן: בשכר שלושה זכה לשלושה. בשכר \"וַיַּסְתֵּר מֹשֶׁה פָּנָיו\" זכה לקלסתר פנים; בשכר \"כִּי יָרֵא\" זכה ל\"וַיִּרְאוּ מִגֶּשֶׁת אֵלָיו\"; בשכר \"מֵהַבִּיט\" זכה ל\"וּתְמֻנַת ה' יַבִּיט\".",
          "Rabbi Yonatan said: as a reward for three, he merited three. Because “Moses hid his face,” he merited the radiant face; because “he was afraid,” he merited that “they were afraid to approach him”; because he “would not gaze,” he merited “he beholds the likeness of the Lord.”",
          ["temunat"],
          "At the burning bush Moses looked away in awe. Here, decades later, that restraint is repaid: the one who would not gaze is the one permitted to behold.", effect="glow"),

        N("mr62", 7, "Third crux: God is angry — and then He leaves. The Netziv reads the order of the words.", ["vayichar"]),
        C("mr62", 8, "Ramban", "Haamek Davar on Numbers 12:9", lbl("Haamek Davar (Netziv)", "העמק דבר"),
          "\"וילך\" — חרון אף הלך כרגע, והיה העונש לאחר שהלך החרון. דאילו היה מעניש בחרון אף, לא היה משתייר חס ושלום שריד. אלא כבש חרונו, ואחַר שהלך, העניש את מרים.",
          "“And He departed” — the burning anger passed in a moment, and the punishment came only after the anger had gone. For had He punished in the heat of anger, no remnant would have survived. Rather He restrained His wrath, and only after it had passed did He punish Miriam.",
          ["vayichar"],
          "The Netziv (19th-c. Volozhin) hears mercy in the sequence. God lets the anger leave first; the punishment that follows is measured, not furious. Even the rebuke is restrained."),
        Q("mr62", 9, "Why does the verse say God's anger flared and then “He departed” — before any punishment? What does the Netziv read into that gap?", ["vayichar"]),
    ]
})

# ── Miriam 1966 (Aaron's plea) ──
sections.append({
    "id": "miriam-1966",
    "title": {"en": "1966 · Aaron's Plea"},
    "primaryText": panel("Numbers 12:10–12", ["12:10", "12:11", "12:12"], {
        "sarmeal": he_en("וְהֶעָנָן סָר מֵעַל הָאֹהֶל", "the cloud withdrew from the Tent"),
        "biadoni": he_en("בִּי אֲדֹנִי", "O my lord"),
        "noalnu": he_en("אֲשֶׁר נוֹאַלְנוּ וַאֲשֶׁר חָטָאנוּ", "the sin that we committed in our folly"),
        "kamet": he_en("אַל נָא תְהִי כַּמֵּת", "Let her not be like a stillbirth"),
        "chatzibesaro": he_en("וַיֵּאָכֵל חֲצִי בְשָׂרוֹ", "with half its flesh eaten away"),
    }),
    "steps": [
        N("mr66", 1, "Gilayon תשכ״ו / 1966. Her late sheet, and the most human. The cloud lifts; Miriam is leprous; and Aaron — who cannot heal her — turns to the brother they wronged.", ["sarmeal"]),
        N("mr66", 2, "First crux: Aaron's opening word. “Bi adoni” — literally, “in me, my lord.” The Alshekh refuses to smooth it over.", ["biadoni"]),
        C("mr66", 3, "Abarbanel", "Alshekh on Numbers 12:11", lbl("Alshekh", "אלשיך"),
          "הנה בבואי לבקש על אחותי ואני גם כן חטאתי, איך אבקש על חבוש להתירו טרם אתיר עצמי? לזה אמר: \"בי\" — בקרבי החטא; ואל נא תהי כמת, שהמצורע חשוב כמת, וזה על כבודך.",
          "When I come to plead for my sister, I too have sinned — how can I beg release for a prisoner before freeing myself? Therefore he said: “bi” — the fault is within me; and let her not be as one dead, for the leper is reckoned as dead, and this touches your own honor.",
          ["biadoni", "noalnu"],
          "The Alshekh (16th-c. Safed) hears Aaron confessing first. “In me” the sin lies too — he pleads for Miriam as a fellow offender, not a clean advocate."),

        N("mr66", 4, "Second crux: Aaron says the stillbirth comes “from its mother's womb” and eats “half its flesh.” Whose mother? Whose flesh? Rashi catches the evasion.", ["kamet", "chatzibesaro"]),
        C("mr66", 5, "Rashi", "Rashi on Numbers 12:12", RASHI,
          "\"מרחם אמו\" — אִמֵּנוּ היה לו לומר, אלא שכינה הכתוב. וכן \"חצי בשרו\" — בשרנו היה לו לומר, אלא שכינה הכתוב. מאחר שיצאה מרחם אמנו, הוא לנו כאילו נאכל חצי בשרנו.",
          "“From its mother's womb” — it should have said “our mother,” but Scripture softened it. So too “half its flesh” — it should have said “our flesh,” but Scripture softened it. Since she came from our mother's womb, it is to us as though half our own flesh were consumed.",
          ["chatzibesaro"],
          "Aaron means: she is our sister, half of us. But the words that would say so — “our mother,” “our flesh,” devoured — are too ominous to speak of Aaron and Moses, so the verse veils them in the third person.", effect="glow"),
        C("mr66", 6, "Ibn Ezra", "Ibn Ezra on Numbers 12:12", IBNEZRA,
          "אל נא תהי אחותנו כנֵפֶל המת — כאשר יצא מבטן אמו נאכל חצי בשרו, וכן בשר המצורע. ואין צורך לתיקון סופרים.",
          "Let our sister not be like a stillborn that has died — whose flesh is half consumed as it leaves the womb, like the flesh of the leper. And there is no need for any scribal emendation.",
          ["kamet"],
          "Ibn Ezra answers Rashi flatly: read it as a stillbirth and the verse needs no softening at all. The leprous flesh simply resembles the half-formed body of a nefel. No euphemism required."),
        Q("mr66", 7, "Does the verse veil “our mother” and “our flesh” out of dread — Rashi — or is it a plain image of a stillbirth needing no veil — Ibn Ezra? What is at stake in the choice?", ["kamet", "chatzibesaro"]),
    ]
})

# ═════════════════════════════════════════════════════════════════════
# THEME 3 — WHEN THE ARK JOURNEYED (Num 10:35–36)
# ═════════════════════════════════════════════════════════════════════
ARK_WORDS = {
    "binsoa": he_en("וַיְהִי בִּנְסֹעַ הָאָרֹן", "When the Ark set out"),
    "kuma": he_en("קוּמָה יְהֹוָה", "Arise, O Lord"),
    "oyveicha": he_en("וְיָפֻצוּ אֹיְבֶיךָ", "May Your enemies be scattered"),
    "mesaneicha": he_en("וְיָנֻסוּ מְשַׂנְאֶיךָ", "may Your foes flee"),
    "shuva": he_en("שׁוּבָה יְהֹוָה", "Return, O Lord"),
    "rivevot": he_en("רִבְבוֹת אַלְפֵי יִשְׂרָאֵל", "the myriads and thousands of Israel"),
}
def ark_panel():
    return panel("Numbers 10:35–36", ["10:35", "10:36"], dict(ARK_WORDS))

sections.append({
    "id": "section-ark",
    "title": {"en": "When the Ark Journeyed"},
    "primaryText": ark_panel(),
    "steps": [
        N("ar", 1, "Two verses. When the Ark set out, Moses said: Arise, O Lord, and let Your enemies scatter.", ["binsoa", "kuma", "oyveicha"]),
        N("ar", 2, "And when it rested: Return, O Lord, to the myriads and thousands of Israel.", ["shuva", "rivevot"]),
        N("ar", 3, "In the Torah scroll these two verses are bracketed by inverted letters — two reversed nuns. The Sages said they are a book unto themselves, set down out of place.", effect="glow"),
        N("ar", 4, "Nechama returned to these six words three times across thirty years, finding a different question in them each decade."),
    ]
})
sections.append({
    "id": "ark-fork", "type": "decision", "level": 1,
    "prompt": {"en": "Which of Nechama's angles on the Ark verses?"},
    "branches": [
        {"id": "ar-1945", "label": {"en": "1945 — Why Is It Here?"},
         "blurb": {"en": "The inverted nuns. Rashi: a marker that this passage is out of place. Ramban objects — and asks what Rashi cannot answer. And what does it mean for God to “arise”?"},
         "target": "ark-1945"},
        {"id": "ar-1956", "label": {"en": "1956 — The King and His Friend"},
         "blurb": {"en": "Who leads whom? Moses says “Arise” — yet they journeyed “by the word of the Lord.” A parable resolves it. And whose enemies are God's enemies?"},
         "target": "ark-1956"},
        {"id": "ar-1971", "label": {"en": "1971 — A Book unto Itself"},
         "blurb": {"en": "Her last word on the passage. Hirsch reads “the myriads of Israel” not as a number but as a promise — and the small book points to the end of days."},
         "target": "ark-1971"},
    ]
})

# ── Ark 1945 ──
sections.append({
    "id": "ark-1945",
    "title": {"en": "1945 · Why Is It Here?"},
    "primaryText": ark_panel(),
    "steps": [
        N("ar45", 1, "Gilayon תש״ה / 1945. She begins where the eye begins — with the two inverted nuns that fence these verses off from the text around them.", ["binsoa"]),
        C("ar45", 2, "Rashi", "Rashi on Numbers 10:35", RASHI,
          "עשה לו סימניות מלפניו ומלאחריו, לומר שאין זה מקומו. ולמה נכתב כאן? כדי להפסיק בין פורענות לפורענות.",
          "He made marks for it before and after, to say that this is not its place. And why was it written here? To make a break between one punishment and another.",
          ["binsoa"],
          "Rashi (from the Talmud, Shabbat 116a): the passage is deliberately out of order, inserted as a divider between two stories of punishment so they would not stand three in a row."),
        C("ar45", 3, "Ramban", "Ramban on Numbers 10:35", RAMBAN,
          "ולא פירש לנו הרב מה הפורענות הזו... אבל עניין המדרש: שנסעו מהר סיני בשמחה כתינוק הבורח מבית הספר, אמרו שמא ירבה ויתן לנו מצוות. וזהו \"וַיִּסְעוּ מֵהַר ה'\" — הפורענות הראשונה.",
          "But the master did not explain to us what this first punishment was… The true sense of the midrash: they journeyed from Sinai with joy, like a child fleeing school, saying, perhaps He will give us more commandments. That is “they journeyed from the mountain of the Lord” — the first punishment.",
          ["binsoa"],
          "Ramban presses Rashi: which punishment precedes our passage? His own answer — they fled Sinai gladly, as from a burden — turns a journey into the first sin, the one the divider conceals.", effect="glow"),
        Q("ar45", 4, "What are the two punishments this passage divides — and why does Ramban find Rashi's account of the first one wanting?", ["binsoa"]),

        N("ar45", 5, "Then the words themselves. “Arise, O Lord.” What can it mean for God to rise?", ["kuma"]),
        C("ar45", 6, "Ramban", "Moreh Nevukhim I:12", lbl("Rambam", "רמב״ם"),
          "המסכים לעשות דבר יתעורר לעשותו בקימה. נאמר לכל מי שיתעורר לאיזה עניין שהוא \"קם\"... והושאל זה לעבר גזרת האל על עם שהתחייבו העונש. לא שיש לו קימה או ישיבה — חלילה לו מהם!",
          "One who resolves to do a thing rouses himself to it by rising. So of anyone who stirs to some matter it is said that he “rose”… and this is borrowed to mean the carrying-out of God's decree against a people who deserve punishment. Not that He has any rising or sitting — far be it from Him!",
          ["kuma"],
          "Maimonides reads “Arise” as pure metaphor: not a body standing, but a resolve enacted. To say God “rises” is to say His judgment is now set in motion."),

        N("ar45", 7, "And the enemies. The Lord has no enemies — so whose flight is Moses praying for?", ["oyveicha", "mesaneicha"]),
        C("ar45", 8, "Abarbanel", "Sifrei Bamidbar 84", lbl("Sifrei", "ספרי"),
          "וכי יש שונאים לפני מי שאמר והיה העולם? אלא מגיד הכתוב, שכל מי שקם על ישראל כאילו קם על המקום.",
          "And are there enemies before the One who spoke and the world came to be? Rather Scripture teaches: whoever rises against Israel, it is as though he rose against the Omnipresent.",
          ["oyveicha", "mesaneicha"],
          "The Sifrei dissolves the problem and deepens it: God needs no protection. The “enemies” are Israel's — and to hate Israel is to hate the One who made the world."),
        Q("ar45", 9, "If God has no enemies, what is Moses asking when the Ark sets out? And what does it mean that Israel's foes are named as God's?", ["oyveicha", "mesaneicha"]),
    ]
})

# ── Ark 1956 ──
sections.append({
    "id": "ark-1956",
    "title": {"en": "1956 · The King and His Friend"},
    "primaryText": ark_panel(),
    "steps": [
        N("ar56", 1, "Gilayon תשט״ז / 1956. She sets two verses against each other: Moses says “Arise, O Lord” — yet elsewhere Israel journeys only “by the word of the Lord.” Who leads whom?", ["kuma"]),
        C("ar56", 2, "Abarbanel", "Sifrei Bamidbar (Beha'alotcha)", lbl("Sifrei", "ספרי"),
          "כתוב אחד אומר \"וַיֹּאמֶר מֹשֶׁה קוּמָה ה'\", וכתוב אחד אומר \"עַל פִּי ה' יִסְעוּ\" — כיצד? משל למלך שהיה מהלך בדרך ואוהבו עמו: כשהוא נוסע אומר, איני נוסע עד שיאמר אוהבי; וכשהוא חונה אומר, איני חונה עד שיבוא אוהבי.",
          "One verse says, “Moses said, Arise, O Lord,” and another says, “by the word of the Lord they journeyed.” How can both stand? A parable: a king traveling the road with his friend beside him. When he sets out he says, I will not set out until my friend says so; and when he camps he says, I will not camp until my friend arrives.",
          ["kuma", "binsoa"],
          "The Sifrei holds both at once. God moves the camp — and waits for Moses' word to do it. Sovereignty and love, leaning on each other; the king will not travel without his friend.", effect="glow"),
        Q("ar56", 3, "If Israel moves only at God's command, why does it wait for Moses to say “Arise”? What does the parable of the king and his friend resolve — and refuse to resolve?", ["kuma"]),

        N("ar56", 4, "Then she turns to the enemies again, and sets the Sifrei beside a midrash on a later war.", ["oyveicha", "mesaneicha"]),
        C("ar56", 5, "Abarbanel", "Bamidbar Rabbah 22:2", lbl("Bamidbar Rabbah", "במדבר רבה"),
          "הקדוש ברוך הוא אמר \"נְקֹם נִקְמַת בְּנֵי יִשְׂרָאֵל\", ומשה אמר \"לָתֵת נִקְמַת ה'\"?! אמר לו משה: ריבונו של עולם, אילו היינו ערלים או עובדי עבודה זרה לא היו שונאים אותנו; אין רודפים אותנו אלא בשביל תורה ומצוות שנתת לנו. הוי — הנקמה שלך.",
          "The Holy One said, “Avenge the Israelites,” yet Moses said, “to render the Lord's vengeance”? Moses said: Master of the world, were we uncircumcised or idolaters they would not hate us; they pursue us only for the Torah and the commandments You gave us. Therefore — the vengeance is Yours.",
          ["oyveicha", "mesaneicha"],
          "God calls it Israel's vengeance; Moses insists it is God's. The midrash and the Sifrei meet: Israel is hated for what it carries. To strike at the people is to strike at the One whose Torah they bear."),
        Q("ar56", 6, "God names the war “Israel's vengeance”; Moses names it “the Lord's.” Who is right — and how does the answer turn on why Israel is hated at all?", ["oyveicha", "mesaneicha"]),
    ]
})

# ── Ark 1971 ──
sections.append({
    "id": "ark-1971",
    "title": {"en": "1971 · A Book unto Itself"},
    "primaryText": ark_panel(),
    "steps": [
        N("ar71", 1, "Gilayon תשל״א / 1971. Her last sheet on these verses. She lingers, this final time, on the resting-cry — and on what “the myriads and thousands of Israel” might mean.", ["shuva", "rivevot"]),
        C("ar71", 2, "Abarbanel", "R. S. R. Hirsch on Numbers 10:36", lbl("R. Hirsch", "רש״ר הירש"),
          "אין \"רבבות אלפי ישראל\" רבבה כפול אלף, אלא הרבבות אשר יקומו ויצמחו מתוך אלפי ישראל או יסתפחו אליהם. שני פסוקים אלה כוללים בקשה לא לשעתה אלא לדורות, ויש בהם רמז לאחרית הימים.",
          "“The myriads and thousands of Israel” is not a myriad times a thousand. It is the myriads that will arise and grow out of the thousands of Israel, or be joined to them. These two verses hold a request not for the moment but for the generations — a hint of the end of days.",
          ["rivevot"],
          "Hirsch (19th-c. Germany) reads the number as a promise. Not a head-count of the camp, but the multitudes yet to come — those born of Israel and those who will attach themselves to it.", effect="glow"),
        N("ar71", 3, "Read this way, the little book of two verses is not about one journey through the wilderness.", ["shuva"]),
        C("ar71", 4, "Abarbanel", "Zechariah 2:15 (cited by Hirsch)", lbl("Zechariah 2:15", "זכריה ב׳"),
          "וְנִלְווּ גוֹיִם רַבִּים אֶל ה' בַּיּוֹם הַהוּא וְהָיוּ לִי לְעָם, וְשָׁכַנְתִּי בְתוֹכֵךְ.",
          "And many nations shall join themselves to the Lord on that day and become My people; and I will dwell in your midst.",
          ["rivevot"],
          "Hirsch hears Moses' resting-cry answered by a prophet — one of Moses' last students, Zechariah. “Return to the myriads of Israel” becomes a prayer for the day the nations stream in and God dwells among them."),
        Q("ar71", 5, "If the inverted nuns mark “a book unto itself,” what is this small book about — one moment in the desert, or the whole arc to the end of days?", ["shuva", "rivevot"]),
        N("ar71", 6, "Twenty-six years; three gilyonot; six words. Walk back up, and choose again."),
    ]
})

# ═════════════════════════════════════════════════════════════════════
# THEME 4 — THE ELDERS & ELDAD AND MEDAD (Num 11:16–29)
# ═════════════════════════════════════════════════════════════════════
ELDERS_WORDS = {
    "asfa": he_en("אֶסְפָה לִּי שִׁבְעִים אִישׁ", "Gather for Me seventy"),
    "veatzalti": he_en("וְאָצַלְתִּי מִן הָרוּחַ", "I will draw upon the spirit"),
    "eldad": he_en("שֵׁם הָאֶחָד אֶלְדָּד", "one named Eldad"),
    "vayitnabu": he_en("וַיִּתְנַבְּאוּ בַּמַּחֲנֶה", "they spoke in ecstasy in the camp"),
    "miyiten": he_en("וּמִי יִתֵּן כׇּל עַם יְהֹוָה נְבִיאִים", "Would that all the Lord’s people were prophets"),
}
def elders_panel():
    return panel("Numbers 11:16–17, 26, 29", ["11:16", "11:17", "11:26", "11:29"], dict(ELDERS_WORDS))

sections.append({
    "id": "section-elders",
    "title": {"en": "The Elders & Eldad and Medad"},
    "primaryText": elders_panel(),
    "steps": [
        N("el", 1, "God answers Moses' exhaustion: gather seventy elders, and I will draw upon the spirit that is on you and place it on them.", ["asfa", "veatzalti"]),
        N("el", 2, "The spirit rests on the seventy. But two men, Eldad and Medad, had stayed in the camp — and it rested on them too.", ["eldad", "vayitnabu"]),
        N("el", 3, "Joshua wants them silenced. Moses answers: would that all the Lord's people were prophets.", ["miyiten"], effect="glow"),
        N("el", 4, "Two of Nechama's gilyonot follow this spreading of the spirit — one on the seventy, one on the two who held back."),
    ]
})
sections.append({
    "id": "elders-fork", "type": "decision", "level": 1,
    "prompt": {"en": "Which of Nechama's angles on the elders?"},
    "branches": [
        {"id": "el-1946", "label": {"en": "1946 — The Seventy"},
         "blurb": {"en": "How do you choose seventy from a number that won't divide by twelve? The lottery of the slips, the two who drew back — and the candle that lights a hundred and loses nothing."},
         "target": "elders-1946"},
        {"id": "el-1957", "label": {"en": "1957 — Eldad and Medad"},
         "blurb": {"en": "A candle, or a vessel poured out? What did the two prophesy — and why is the humblest man on earth the one who will not be jealous for his own honor?"},
         "target": "elders-1957"},
    ]
})

# ── Elders 1946 ──
sections.append({
    "id": "elders-1946",
    "title": {"en": "1946 · The Seventy"},
    "primaryText": elders_panel(),
    "steps": [
        N("el46", 1, "Gilayon תש״ו / 1946. She opens on a problem of arithmetic that became a problem of fairness: seventy elders, twelve tribes.", ["asfa"]),
        C("el46", 2, "Talmud", "Sanhedrin 17a", lbl("Sanhedrin 17a", "סנהדרין י״ז."),
          "אמר משה: אברור שישה מכל שבט — נמצאו שניים יתרים; חמישה חמישה — נמצאו עשרה חסרים. הריני מטיל קנאה בין השבטים! מה עשה? נטל שבעים ושניים פתקין, על שבעים כתב \"זקן\" ושניים הניח חלק. מי שעלה בידו \"זקן\" — כבר קידשך שמים; מי שעלה בידו חלק — המקום לא חפץ בך.",
          "Moses said: if I pick six from each tribe, there are two too many; five from each, ten too few; six from some and five from others — I sow envy between the tribes! What did he do? He took seventy-two slips, wrote “elder” on seventy and left two blank. Whoever drew “elder” — Heaven has sanctified you; whoever drew a blank — the Omnipresent did not desire you.",
          ["asfa"],
          "The lottery is not about chance but about fairness: six from every tribe, and the surplus two resolved by Heaven rather than by Moses, so no tribe could resent another."),
        N("el46", 3, "And the two who drew blanks — or who never came. The Tannaim split over Eldad and Medad.", ["eldad"]),
        C("el46", 4, "Talmud", "Sanhedrin 17a", lbl("Rabbi Shimon", "ר׳ שמעון"),
          "אמרו אלדד ומידד: אין אנו ראויים לאותה גדולה. אמר הקדוש ברוך הוא: הואיל ומיעטתם עצמכם, הריני מוסיף גדולה על גדולתכם! ומה גדולה הוסיף? שהנביאים כולם נתנבאו ופסקו — והם נתנבאו ולא פסקו.",
          "Eldad and Medad said: we are not worthy of that greatness. The Holy One said: since you made yourselves small, I will add greatness to your greatness! And what did He add? That all the other prophets prophesied and stopped — but these prophesied and did not stop.",
          ["eldad"],
          "Rabbi Shimon's reading: the two stayed back out of humility, and were rewarded with the one thing the seventy lacked — prophecy that never ceased. The ones who shrank from honor outlasted it.", effect="glow"),

        N("el46", 5, "Third crux: Moses gives of his spirit to seventy others. Does he have less for it?", ["veatzalti"]),
        C("el46", 6, "Rashi", "Rashi on Numbers 11:17", RASHI,
          "למה משה דומה באותה שעה? לנר שמונח על גבי מנורה, והכל מדליקין הימנו, ואין אורו חסר כלום.",
          "What was Moses like at that moment? Like a lamp set upon the lampstand, from which all light their lamps — and its own light is in no way diminished.",
          ["veatzalti"],
          "The image answers the anxiety of shared authority. To kindle seventy other flames from your own costs the first flame nothing. Leadership given away is not leadership lost."),
        Q("el46", 7, "Eldad and Medad made themselves small and were raised; the seventy were chosen by lot to avoid envy. What does this whole episode teach about how the spirit is shared — and who is fit to carry it?", ["eldad", "veatzalti"]),
    ]
})

# ── Elders 1957 ──
sections.append({
    "id": "elders-1957",
    "title": {"en": "1957 · Eldad and Medad"},
    "primaryText": elders_panel(),
    "steps": [
        N("el57", 1, "Gilayon תשי״ז / 1957. She returns to the spreading spirit, and notices the Sages used two different images for it.", ["veatzalti"]),
        C("el57", 2, "Abarbanel", "Bamidbar Rabbah 15:19", lbl("Bamidbar Rabbah", "במדבר רבה"),
          "שמא חסר משה מנבואתו כלום? לאו! למה הדבר דומה? לנר שהיה דולק, והדליקו ממנו כמה נרות, ואור דליקתו לא חסר. אבל \"וְנָתַתָּה מֵהוֹדְךָ עָלָיו\" (ליהושע) — כמערֶה מכלי אל כלי.",
          "Did Moses lose anything of his prophecy? No! To what is it like? To a lamp from which many lamps are lit, and its own light is undiminished. But of Joshua — “you shall put of your splendor upon him” — it is like pouring from one vessel into another.",
          ["veatzalti"],
          "Two metaphors, two transmissions. To the seventy, Moses is a candle — he gives and keeps. To Joshua, his successor, he is a vessel poured out — what passes to the heir, the master himself relinquishes.", effect="glow"),
        N("el57", 3, "Second crux: what did the two actually prophesy? The Gemara offers three answers.", ["vayitnabu"]),
        C("el57", 4, "Talmud", "Sanhedrin 17a", lbl("Sanhedrin 17a", "סנהדרין י״ז."),
          "ומה נבואה נתנבאו? אמרו: משה מת, יהושע מכניס את ישראל לארץ. אבא חנין אומר: על עסקי שׂלָו. רב נחמן אמר: על עסקי גוג ומגוג היו מתנבאים.",
          "And what did they prophesy? They said: Moses will die, and Joshua will bring Israel into the land. Abba Ḥanin says: about the quail. Rav Naḥman says: they were prophesying about Gog and Magog.",
          ["vayitnabu"],
          "Three readings of two prophets: the succession of Joshua, the coming of the quail, or the war at the end of days. Rashi chose the first — the very prophecy that would explain Joshua's alarm."),

        N("el57", 5, "Third crux: Joshua, alarmed, says “restrain them.” Moses answers with a wish.", ["miyiten"]),
        C("el57", 6, "Abarbanel", "Akedat Yitzhak (R. Yitzhak Arama)", lbl("Akeidat Yitzhak", "עקדת יצחק"),
          "דבר גדול וענוה עצומה דיבר הנביא: אין צריך לומר שלא היה מקנא באלה שהם תלמידיו, אלא שהוא משתוקק שיהיו כל עם ה' נביאים. ואם הוא שהכל מתקנאים בו — הנה הוא לא יקנא בזה.",
          "A great thing, and a profound humility, the prophet spoke: not only was he not jealous of these, his own disciples — he yearned that all the Lord's people should be prophets. And though everyone is jealous of him, he is jealous of no one.",
          ["miyiten"],
          "Arama (15th-c. Spain) ties it back to the chapter's earlier note: the humblest man on earth. Only one with no stake in his own honor could wish his gift spread to everyone.", effect="glow"),
        Q("el57", 7, "Joshua is “jealous for Moses' sake”; Moses wishes the spirit on all. Why is the man the Torah calls humblest the one who least guards his own prophecy?", ["miyiten"]),
    ]
})

# ═════════════════════════════════════════════════════════════════════
# THEME 5 — THE CLOUD & THE TRUMPETS (Num 9:15–10:10)
# ═════════════════════════════════════════════════════════════════════
sections.append({
    "id": "section-cloud",
    "title": {"en": "The Cloud & the Trumpets"},
    "primaryText": panel("Numbers 9:15, 18, 23; 10:9", ["9:15", "9:18", "9:23", "10:9"], {
        "kisaanan": he_en("כִּסָּה הֶעָנָן אֶת הַמִּשְׁכָּן", "the cloud covered the Tabernacle"),
        "alpibroke": he_en("עַל פִּי יְהֹוָה יִסְעוּ", "At the Lord’s command the Israelites broke camp"),
        "beyadmoshe": he_en("עַל פִּי יְהֹוָה בְּיַד מֹשֶׁה", "at the Lord’s bidding through Moses"),
        "harueotem": he_en("וַהֲרֵעֹתֶם בַּחֲצֹצְרֹת", "you shall sound short blasts on the trumpets"),
        "nizkartem": he_en("וְנִזְכַּרְתֶּם לִפְנֵי יְהֹוָה", "remembered before the Lord"),
    }),
    "steps": [
        N("cl", 1, "The cloud covers the Tabernacle. When it lifts, Israel moves; where it settles, they camp.", ["kisaanan", "alpibroke"]),
        N("cl", 2, "By the cloud, and by the silver trumpets, the whole nation learns when to march and when to halt — all of it at the Lord's bidding through Moses.", ["beyadmoshe"]),
        N("cl", 3, "And the trumpets do more than signal: sounded in war, they make Israel remembered before God.", ["harueotem", "nizkartem"], effect="glow"),
        N("cl", 4, "Two late gilyonot follow the cloud and the trumpets — how Israel moved, and what the blast was for."),
    ]
})
sections.append({
    "id": "cloud-fork", "type": "decision", "level": 1,
    "prompt": {"en": "Which of Nechama's angles on the cloud and the trumpets?"},
    "branches": [
        {"id": "cl-1967", "label": {"en": "1967 — The Trumpets"},
         "blurb": {"en": "A long blast to gather, a broken blast to march. Why? And what does sounding the trumpet in war actually do — move God, or move the heart?"},
         "target": "cloud-1967"},
        {"id": "cl-1969", "label": {"en": "1969 — Motion by the Cloud"},
         "blurb": {"en": "Why does the Torah dwell so long on the cloud's comings and goings? A philosopher's answer — and the quarrel over whether the march ever burdened them."},
         "target": "cloud-1969"},
    ]
})

# ── Cloud 1967 (trumpets) ──
sections.append({
    "id": "cloud-1967",
    "title": {"en": "1967 · The Trumpets"},
    "primaryText": panel("Numbers 10:2, 7, 9–10", ["10:2", "10:7", "10:9", "10:10"], {
        "lemikra": he_en("לְמִקְרָא הָעֵדָה", "to summon the community"),
        "titkeu": he_en("תִּתְקְעוּ וְלֹא תָרִיעוּ", "you shall blow long blasts, not short ones"),
        "harueotem": he_en("וַהֲרֵעֹתֶם בַּחֲצֹצְרֹת", "you shall sound short blasts on the trumpets"),
        "nizkartem": he_en("וְנִזְכַּרְתֶּם לִפְנֵי יְהֹוָה", "remembered before the Lord"),
        "zikaron": he_en("וְהָיוּ לָכֶם לְזִכָּרוֹן", "a reminder of you"),
    }),
    "steps": [
        N("cl67", 1, "Gilayon תשכ״ז / 1967. The sheet she titles הַחֲצוֹצְרוֹת — the trumpets. She begins with two kinds of blast.", ["titkeu"]),
        N("cl67", 2, "To gather, a long steady tekiah. To set the camps marching, a broken teruah. Rashi sorts the signals; another reads the sounds themselves.", ["lemikra", "titkeu"]),
        C("cl67", 3, "Abarbanel", "HaKtav VeHaKabbalah on Numbers 10:7", lbl("HaKtav VeHaKabbalah", "הכתב והקבלה"),
          "שורש \"תקע\" כולל נעיצת דבר בדבר והתדבקו בו, וקול התקיעה קול נמשך מתדבק יחד; לכן למקרא העדה ולהתאחד במקום אחד — קול התקיעה. ושם \"תרועה\" משורש \"רוע\", הנענוּת והטלטול; וקול התרועה קול שבור ומתנועע — לכן בא למסע המחנות.",
          "The root “taka” means fixing one thing into another, joining; and the tekiah is a sustained, unified sound — so for gathering the community and uniting in one place, the tekiah. But “teruah” is from the root for shaking and dislodging; its sound is broken and moving — so it comes for setting the camps in motion.",
          ["titkeu", "harueotem"],
          "Mecklenburg (19th-c. Germany) reads meaning out of acoustics. The unbroken blast binds the people together; the stammering blast unsettles them into motion. The sound is the message."),

        N("cl67", 4, "Then the trumpet of war: sound it, and you shall be remembered and saved. But what does the blast actually do?", ["harueotem", "nizkartem"]),
        C("cl67", 5, "Abarbanel", "Abarbanel on Numbers 10:9", lbl("Abarbanel", "אברבנאל"),
          "ציוה שיריעו בחצוצרות כדי שהשומעים יחרדו וישובו אל ה', כי בקול המרעיד יחריד לבב האנשים, ובזה יזכרו וישובו... \"ונזכרתם\" — רוצה לומר: עשו באופן שתִזָּכרו.",
          "He commanded the alarm-blast so that those who hear it would tremble and return to the Lord — for the quaking sound shakes the human heart, and through it they remember and repent. “You shall be remembered” means: act so that you become worthy of remembrance.",
          ["harueotem", "nizkartem"],
          "Abarbanel turns the trumpet inward. It is no magic summons to heaven; it shakes the hearer's own heart toward return. “You shall be remembered” is not a promise but an instruction: make yourselves worth remembering.", effect="glow"),
        Q("cl67", 6, "Does the war-trumpet reach up to God — or down into the heart of the one who blows it? What changes if “you shall be remembered” means “make yourselves worthy of being remembered”?", ["harueotem", "nizkartem"]),
    ]
})

# ── Cloud 1969 ──
sections.append({
    "id": "cloud-1969",
    "title": {"en": "1969 · Motion by the Cloud"},
    "primaryText": panel("Numbers 9:19, 21, 23; 10:10", ["9:19", "9:21", "9:23", "10:10"], {
        "arichanan": he_en("וּבְהַאֲרִיךְ הֶעָנָן", "When the cloud lingered"),
        "loyisau": he_en("וְלֹא יִסָּעוּ", "did not journey on"),
        "naala": he_en("וְנַעֲלָה הֶעָנָן בַּבֹּקֶר", "the cloud lifted in the morning"),
        "beyadmoshe": he_en("עַל פִּי יְהֹוָה בְּיַד מֹשֶׁה", "at the Lord’s bidding through Moses"),
        "zikaron": he_en("וְהָיוּ לָכֶם לְזִכָּרוֹן", "a reminder of you"),
    }),
    "steps": [
        N("cl69", 1, "Gilayon תשכ״ט / 1969. The Torah spends eight verses on the cloud's comings and goings — a day, a month, a year. Why such patient detail?", ["arichanan", "loyisau"]),
        C("cl69", 2, "Abarbanel", "Akedat Yitzhak, Sha'ar 72", lbl("Akeidat Yitzhak", "עקדת יצחק"),
          "העם היוצא ממצרים נשתקעו במנהגיהם ונמשכו אחר דעותיהם, אשר כולן מיוסדות על חכמת המזלות... שהעולם נוהג על פי ממשלתם. ולבטל הדעת הנפסד הזה, סידר האלוקים מסעות העם וחנייתם באופן שיתבטל מהם זה הדימוי — שעל פי ה' יחנו ועל פי ה' יסעו, לא על פי החישובים.",
          "The people who came out of Egypt were sunk in their customs and drawn after their opinions, all founded on the science of the constellations — that the world runs by their rule. To uproot this corrupt belief, God arranged the people's journeys and encampments so as to dissolve that illusion: by the word of the Lord they camped and by the word of the Lord they journeyed — not by the reckonings of the stars.",
          ["arichanan", "loyisau"],
          "Arama reads the cloud as a re-education. Egypt taught that the stars govern when to act; the unpredictable cloud teaches that only God's word does. The irregular schedule is the lesson.", effect="glow"),
        N("cl69", 3, "But did the cloud's unpredictable lifting burden the people, or spare them? Ramban and Bekhor Shor disagree.", ["naala"]),
        C("cl69", 4, "Ramban", "Ramban on Numbers 9:19", RAMBAN,
          "אם יאריך הענן ימים רבים והמקום איננו טוב בעיניהם והיו מתאווים לנסוע — אף על פי כן לא יעברו על רצון ה'. ולפעמים יעמוד לילה אחד ויסעו בבוקר, אף על פי שהוא טורח גדול להם.",
          "If the cloud lingered many days and the place did not please them, and they longed to move on — even so they would not transgress the will of the Lord. And sometimes it stayed only a single night and they journeyed in the morning, though this was a great burden to them.",
          ["naala", "loyisau"],
          "For Ramban the schedule is a test of obedience. Whether the cloud overstayed or lifted at an exhausting hour, Israel bent its own will to God's — and the burden was the point."),
        C("cl69", 5, "Ibn Ezra", "Bekhor Shor on Numbers 9:21", lbl("Bekhor Shor", "בכור שור"),
          "ללמדך שלא היה נוסע כי אם בבוקר, ולא הטריחן מעולם בערב.",
          "To teach you that they journeyed only in the morning — and He never burdened them by night.",
          ["naala"],
          "Bekhor Shor (12th-c. France) hears the opposite. The verse singles out the morning to say the march was always merciful: the cloud never lifted at an hour that would wear them out."),
        Q("cl69", 6, "Did the cloud's timing test Israel by burdening them (Ramban) or spare them by always lifting at dawn (Bekhor Shor)? Which reading better fits the plain sense of the verse?", ["naala"]),
    ]
})

# ─── ASSEMBLE ───
title = {
    "en": "Parshat Beha'alotcha",
    "he": "פרשת בהעלותך",
    "author": {"en": "From the work of Nechama Leibowitz", "he": "נחמה ליבוביץ"},
    "questionLabel": {"en": "Nechama asks"}
}
data = nfc({"title": title, "sections": sections})
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2))
print(f'Wrote {OUT}')
print(f'Sections: {len(sections)}')
print(f'Total step cards: {sum(len(s.get("steps", [])) for s in sections)}')
