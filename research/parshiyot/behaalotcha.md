# Parshat Beha'alotcha — Nechama Leibowitz Research Pack

> Source-of-truth for `data/behaalotcha.json`. Every claim about Nechama in the close-read
> should be traceable to an entry below. Built from the
> [Gilyonot Nechama](https://www.sefaria.org/profile/nechama-leibowitz) collection
> on Sefaria (user 54380), topic slug `parashat-behaalotcha`.

**Status:** ✅ Shipped. `data/behaalotcha.json` built (25 sections, 134 cards, 13 leaves),
index entry added, validation `problems: 0`, browser-verified. Build is reproducible via
`research/scripts/build_behaalotcha.py` (+ `beha_verses.json`, `harvest_beha.py`, `pull_beha.py`).

---

## 1. Corpus inventory

Nechama wrote **27 sheets on Parshat Beha'alotcha** between 1942 and 1971 — thirty years of
returns. The parsha is unusually rich in narrative crisis (Numbers 9–12), and her attention
sat heavily on two passages: **the murmurers of Numbers 11** and **Miriam's slander of Moses
in Numbers 12**. Together those two chapters account for 17 of the 27 sheets.

The sheets cluster into **five strong themes** plus three lone outliers:

| # | Theme | Verses | Sheets | Years |
|---|---|---|---|---|
| 1 | **המתאוננים / המתאווים** — The Murmurers & the Craving | Num 11 | 10 | 1942–1963 |
| 2 | **מרים ונבואת משה** — Miriam & the Uniqueness of Moses | Num 12 | 7 | 1943–1970 |
| 3 | **ויהי בנסוע הארון** — When the Ark Journeyed | Num 10:35–36 | 3 | 1945–1971 |
| 4 | **שבעים הזקנים / אלדד ומידד** — The Elders & Eldad and Medad | Num 11:16–30 | 2 | 1946–1957 |
| 5 | **הענן והחצוצרות** — The Cloud & the Trumpets | Num 9:15–10:10 | 2 | 1967–1969 |
| — | יתרו / חובב (inviting Hobab) | Num 10:29–32 | 1 | 1954 (outlier) |
| — | פסח שני (the Second Passover) | Num 9:1–14 | 1 | 1964 (outlier) |
| — | הפטרה (Zechariah) | Zech 2–4 | 1 | 1968 (outlier) |

**Conspicuous absence:** the parsha is *named* for the lighting of the menorah —
בהעלותך את הנרות (Num 8:1–4) — and continues into the consecration of the Levites
(Num 8:5–26). In twenty-seven sheets across thirty years Nechama **never once** made the
menorah or the Levites the headline of a gilayon. Every sheet begins at Numbers 9 or later.
The ritual opening of the parsha held nothing she found teachable; the human crises that
follow held almost everything. (Worth naming in the overview narration — it's a real datum
about where her attention went.)

### 1.1 Full sheet list

Each row: year (Gregorian + Hebrew), Sefaria sheet ID, the sub-topic Nechama named the sheet
after, and the count of her internal lettered sections (her own א/ב/ג… cruxes).

| Year | Heb | Sheet | Sub-topic | §§ |
|---|---|---|---|---|
| 1942 | תש"ב | [161917](https://www.sefaria.org/sheets/161917) | תלונות ישראל (Israel's complaints) | 10 |
| 1943 | תש"ג | [162014](https://www.sefaria.org/sheets/162014) | דברי מרים ואהרן במשה | 6 |
| 1944 | תש"ד | [161972](https://www.sefaria.org/sheets/161972) | נבואת משה (Moses' prophecy) | 6 |
| 1945 | תש"ה | [161750](https://www.sefaria.org/sheets/161750) | "ויהי בנסוע הארון" | 4 |
| 1946 | תש"ו | [161572](https://www.sefaria.org/sheets/161572) | שבעים הזקנים (the seventy elders) | 3 |
| 1947 | תש"ז | [161814](https://www.sefaria.org/sheets/161814) | המתאווים (the cravers) | 4 |
| 1949 | תש"ט | [161862](https://www.sefaria.org/sheets/161862) | המתאווים | 9 |
| 1950 | תש"י | [161521](https://www.sefaria.org/sheets/161521) | "מי יאכילנו בשר" | 8 |
| 1951 | תשי"א | [161631](https://www.sefaria.org/sheets/161631) | השלו (the quail) | 12 |
| 1952 | תשי"ב | [161765](https://www.sefaria.org/sheets/161765) | תלונת משה (Moses' complaint) | 3 |
| 1953 | תשי"ג | [161362](https://www.sefaria.org/sheets/161362) | תלונת ישראל | 4 |
| 1954 | תשי"ד | [161429](https://www.sefaria.org/sheets/161429) | יתרו - חובב | 4 |
| 1955 | תשט"ו | [161283](https://www.sefaria.org/sheets/161283) | דברי מרים ואהרן במשה | 2 |
| 1956 | תשט"ז | [161337](https://www.sefaria.org/sheets/161337) | "ויהי בנסוע הארון" | 3 |
| 1957 | תשי"ז | [161144](https://www.sefaria.org/sheets/161144) | אלדד ומידד | 9 |
| 1958 | תשי"ח | [161184](https://www.sefaria.org/sheets/161184) | תלונת העם ותגובת משה | 5 |
| 1961 | תשכ"א | [161072](https://www.sefaria.org/sheets/161072) | תלונות ישראל | 3 |
| 1962 | תשכ"ב | [161081](https://www.sefaria.org/sheets/161081) | "ומדוע לא יראתם לדבר בעבדי במשה" | 7 |
| 1963 | תשכ"ג | [160791](https://www.sefaria.org/sheets/160791) | תבערה (Taberah) | 7 |
| 1964 | תשכ"ד | [160692](https://www.sefaria.org/sheets/160692) | פסח (Pesach Sheni) | 6 |
| 1965 | תשכ"ה | [160615](https://www.sefaria.org/sheets/160615) | דברי מרים ואהרן | 4 |
| 1966 | תשכ"ו | [161624](https://www.sefaria.org/sheets/161624) | תחינת אהרן (Aaron's plea) | 7 |
| 1967 | תשכ"ז | [160556](https://www.sefaria.org/sheets/160556) | החצוצרות (the trumpets) | 3 |
| 1968 | תשכ"ח | [160478](https://www.sefaria.org/sheets/160478) | הפטרה (Zechariah) | 5 |
| 1969 | תשכ"ט | [160759](https://www.sefaria.org/sheets/160759) | הענן והחצוצרות | 9 |
| 1970 | תש"ל | [162334](https://www.sefaria.org/sheets/162334) | האשה הכושית (the Cushite woman) | essay |
| 1971 | תשל"א | [162062](https://www.sefaria.org/sheets/162062) | "ויהי בנסוע הארון" | 3 |

### 1.2 Theme groupings

**Theme 1 — The Murmurers (Num 11), 10 sheets:** 1942, 1947, 1949, 1950, 1951, 1952, 1953,
1958, 1961, 1963. Her single largest cluster anywhere in the corpus. She circles the craving
for meat, the contempt for the manna, the quail, Moses' own breakdown ("why have you dealt
ill with your servant"), and Taberah (the fire). Repeated cruxes across the decade: the force
of the *kaf* in כמתאוננים (as-if complainers); what "we ate in Egypt **free**" (חנם) could
possibly mean; the rhetoric of the cravers; the law that fish "are not subject to slaughter."

**Theme 2 — Miriam & the Uniqueness of Moses (Num 12), 7 sheets:** 1943, 1944, 1955, 1962,
1965, 1966, 1970. The Cushite woman; the psychology of Miriam's sin; the parenthetical
"now the man Moses was very humble"; the contrast between Moses' prophecy and all other
prophecy (פה אל פה / מראה / חידות / ותמונת ה' יביט — the Rambam-vs-Rashi material); God's
rebuke "and why were you not afraid to speak against My servant"; and Aaron's plea for Miriam.

**Theme 3 — When the Ark Journeyed (Num 10:35–36), 3 sheets:** 1945, 1956, 1971. The two
inverted *nuns* and the rabbinic claim that ויהי בנסוע is "a book unto itself." She returns to
קומה ה'/שובה ה', to "your enemies… those who hate you," and to "the myriads and thousands of
Israel." A tight, iconic three-sheet cluster spanning the decades.

**Theme 4 — The Elders & Eldad and Medad (Num 11:16–30), 2 sheets:** 1946, 1957. The seventy
elders, the prophecy that "rested" on them, the dispute between Moses and Joshua over Eldad and
Medad, and Moses' "would that all the Lord's people were prophets." 1957 is dense (Gemara on
the content of their prophecy, Rashi's handling of his midrashic sources).

**Theme 5 — The Cloud & the Trumpets (Num 9:15–10:10), 2 sheets:** 1967, 1969. How Israel knew
to move and to camp — the cloud by day, fire by night — and the silver trumpets: תקיעה vs
תרועה, "you shall be remembered," the trumpet-blast as a victory cry, and (1969) the structure
of the paragraphs and the philosophy of motion-by-the-cloud (Akedat Yitzhak).

**Outliers (single sheets):** 1954 — Moses inviting his father-in-law Hobab to stay
(Num 10:29–32); 1964 — the Second Passover for the ritually impure (Num 9:1–14); 1968 — the
haftarah from Zechariah. Each is a lone treatment with no sibling sheet to set decade-to-decade
contrast against; better held for a v2 expansion than forced into a thin branch now.

---

## 2. Proposed structure for `data/behaalotcha.json`

A two-level branching garden whose shape grows from her oeuvre: **themes (her clusters) at
Level 0, individual gilyonot (her angles across years) at Level 1.** Same engine and shape as
`data/nasso.json`.

### 2.1 The frame

The overview names the corpus honestly: 27 sheets, five themes, three decades — and the
conspicuous absence of the menorah (the very image the parsha is named for). The reader gets
the lay of the garden before walking in.

### 2.2 Level 0 — five themes

| # | Theme | Anchor verses |
|---|---|---|
| 1 | **The Murmurers** — craving, contempt for the manna, the quail, Taberah | Num 11 |
| 2 | **Miriam & the Uniqueness of Moses** — the slander, Moses' prophecy, Aaron's plea | Num 12 |
| 3 | **When the Ark Journeyed** — the inverted nuns, "a book unto itself" | Num 10:35–36 |
| 4 | **The Elders & Eldad and Medad** — prophecy spreads, Joshua's jealousy | Num 11:16–30 |
| 5 | **The Cloud & the Trumpets** — how Israel moved and camped | Num 9:15–10:10 |

### 2.3 Level 1 — selected gilyonot per theme (13 leaves)

Selection criterion: spread across decades (so the reader feels her return), at least one
multi-crux-dense sheet per theme, and interpretive contrast between the chosen sheets.

| Theme | Year picks | Why this set |
|---|---|---|
| **1 · Murmurers** | **1942**, **1951**, **1963** | 1942 = the foundational broad treatment (10 cruxes: כמתאוננים, the manna, "free in Egypt") · 1951 *השלו* = her densest on the quail (12 cruxes — Ramban vs Ibn Ezra, "fish are not subject to slaughter," how Moses could doubt) · 1963 *תבערה* = the late grammatical sharpening (the *kaf* of כמתאוננים; וישמע ה' / וישמע משה) |
| **2 · Miriam & Moses** | **1943**, **1962**, **1966** | 1943 = the founding sheet (the Cushite woman; the *psychology* of Miriam's sin; placement of "the man Moses was very humble") · 1962 = God's rebuke "and why were you not afraid," with the Rashi-precision material on Moses' prophecy (במראה אליו אתודע) · 1966 *תחינת אהרן* = the late, most human leaf — Aaron pleading "let her not be as one dead" |
| **3 · Ark Journeyed** | **1945**, **1956**, **1971** | The full three-decade arc on Num 10:35–36 — 1945 broad (the inverted nuns, קומה/שובה, the enemies), 1956 mid, 1971 the late return. Different cruxes from the same six words across thirty years is the across-the-decades contrast working. |
| **4 · Elders / Eldad-Medad** | **1946**, **1957** | 1946 = the seventy elders and the Moses–Joshua dispute · 1957 *אלדד ומידד* = the dense return (Gemara on the content of their prophecy; Rashi vs his midrashic sources; Joshua's jealousy and Moses' "would that all were prophets") |
| **5 · Cloud & Trumpets** | **1967**, **1969** | 1967 *החצוצרות* = the trumpets (תקיעה vs תרועה, the victory-cry) · 1969 *הענן והחצוצרות* = the dense companion (paragraph structure, motion-by-the-cloud as a philosophy — Akedat Yitzhak) |

**Total: 3 + 3 + 3 + 2 + 2 = 13 leaves.** (Matches the Nasso build's depth.)

### 2.4 Within each leaf

Each leaf renders *that gilayon's* actual internal structure, faithfully:

1. **Sheet-opening narration** — names the year, the sheet, the verses she's working on.
2. **3–5 of her cruxes** — narration → her chosen commentary card(s) → her question
   (`questionLabel: "Nechama asks"`). Prefer the cruxes where she stages a mahloket.
3. **Her closing question** — the leaf ends where she ended, usually on a question. No invented
   carry-forward.

### 2.5 Alternatives noted (if you want to swap during harvest)

- **Murmurers:** 1950 *"מי יאכילנו בשר"* (Ramban's two answers + Akedat Yitzhak — a clean
  mahloket) is a strong substitute for 1951 if you prefer the meat-doubt over the quail-law.
- **Miriam & Moses:** 1944 *נבואת משה* is the dedicated treatment of the seven-levels-of-Moses'-
  prophecy material (Rambam vs Rashi on פה אל פה / מראה / חידות) — swap in for 1962 if you want
  the prophecy-grades crux as its own leaf rather than folded into the rebuke sheet.

---

## 3. Open choice points (please confirm before harvest)

1. **Five themes, or trim to four?** Recommended five — all five have a genuine multi-sheet
   cluster and strong material. Dropping to four would mean cutting Cloud & Trumpets (the
   thinnest at 2 sheets) and folding nothing — the parsha's two-chapter center of gravity
   (Themes 1–2) carries it either way.
2. **13 leaves, or lighter first pass?** Could ship Themes 1–3 (9 leaves) first and add 4–5
   in a second pass, the way Nasso staged its themes.
3. **The three outliers** (Hobab, Pesach Sheni, Zechariah haftarah) — hold for v2, or fold one
   in as a lone leaf? Recommended: hold. Lone leaves break the decade-contrast premise.
4. **Murmurers / Miriam swaps** (§2.5) — keep the recommended picks, or substitute?

---

## 4. Next steps once you sign off

- **Stage 3 — Harvest** (~2 hr): fetch each chosen sheet's full content, extract her cruxes and
  cited commentaries, fetch every cited text, pull + clean the anchor verses, stash under
  `research/parshiyot/behaalotcha-harvest/<theme>/<year>.json`.
- **Stage 4 — Draft `data/behaalotcha.json`** (~3 hr): 13 leaves via a `build_behaalotcha.py`
  script (copy `build_nasso.py`). Add a `behaalotcha` entry to `data/index.json`.
- **Stage 5 — Validate & verify** (~30 min): validation script `problems: 0`, browser-verify
  every leaf, commit.

---

## 5. Rendered cruxes (audit trail)

Every commentary card in `data/behaalotcha.json` traces to a source Nechama chose, recorded
in the harvest files under `behaalotcha-harvest/<theme>/<year>.json`. What each leaf renders:

**Murmurers · 1942** (sheet 161917) — anchor Num 11:1, 6–7, 12, 15.
(a) What was the sin: Rashi (pretext/תואנה) vs Ramban (real pain, מר נפש). (b) The manna
paradox מי שאמר זו לא אמר זו: Rashi 11:7 + Rashbam (the grinding changed its taste).
(c) Moses' collapse: Rashi on כָּכָה אַתְּ (תשש כוחו כנקבה) + Rashi on וְאַל אֶרְאֶה בְּרָעָתִי (tikkun soferim).

**Murmurers · 1951** (161631, *השלו*) — anchor Num 11:4, 13, 21–22.
(a) The shifting cry (מי יאכילנו → תנה לנו). (b) How could Moses doubt: Abarbanel's question +
Rabbi Akiva vs Rabbi Shimon (Sifrei/Rashi 11:22). (c) Fish need no slaughter: Chullin 27b.

**Murmurers · 1963** (160791, *תבערה*) — anchor Num 11:1, 10.
(a) וישמע ה' vs וישמע משה. (b) כמתאוננים — the Tannaitic split (Sifrei: R. Eliezer/R. Yehuda/Rabbi)
+ Ramban's critique of Ibn Ezra. (c) The kaf: Shadal (immediacy, "as soon as").

**Miriam · 1943** (162014) — anchor Num 12:1–3, 6, 8.
(a) The Cushite woman: Rashi (Zipporah, beauty) vs Rashbam (a literal Cushite queen, Divrei
Hayamim of Moses). (b) Psychology of the sin: Chovot HaLevavot (envy of the holier). (c) "Moses
was very humble": Ramban (God defended him because he would not defend himself). (d) Moses'
prophecy: Rambam (Yad, Yesodei haTorah 7) on פה אל פה.

**Miriam · 1962** (161081) — anchor Num 12:6, 8–9.
(a) Rashi recasts אֶתְוַדָּע (1st person → "My Presence is not revealed except…"). (b) Three
rewards for three: Berakhot 7a on ותמנת ה' יביט. (c) וַיֵּלַךְ: Haamek Davar (the anger left
before the punishment — mercy in the sequence).

**Miriam · 1966** (161624, *תחינת אהרן*) — anchor Num 12:10–12.
(a) בִּי אֲדֹנִי: Alshekh (Aaron confesses first — "the fault is in me too"). (b) מרחם אמו / חצי בשרו:
Rashi (כינה הכתוב — too ominous to say "our mother/our flesh") vs (c) Ibn Ezra (a plain
stillbirth, no euphemism needed).

**Ark · 1945** (161750) — anchor Num 10:35–36.
(a) The inverted nuns / why it is here: Rashi (a divider between punishments, Shabbat 116a) vs
Ramban (the first punishment = fleeing Sinai "like a child from school"). (b) קומה ה': Rambam
(Moreh I:12, anthropomorphism). (c) The enemies: Sifrei (Israel's foes are God's).

**Ark · 1956** (161337) — anchor Num 10:35–36.
(a) The king & his friend: Sifrei (Moses says "Arise" yet they journey "by God's word"). (b) Whose
vengeance: Bamidbar Rabbah 22:2 (Num 31 — God says "Israel's," Moses says "the Lord's").

**Ark · 1971** (162062) — anchor Num 10:35–36.
(a) Hirsch on רבבות אלפי ישראל (not a number — the generations to come, a hint of the end of days).
(b) The "book unto itself" pointing to Zechariah 2:15 (the nations streaming in).

**Elders · 1946** (161572, *שבעים הזקנים*) — anchor Num 11:16–17, 26, 29.
(a) The lottery of the slips: Sanhedrin 17a (seventy from seventy-two without envy). (b) Eldad &
Medad's humility: R. Shimon (rewarded with unceasing prophecy). (c) The candle undiminished:
Rashi 11:17.

**Elders · 1957** (161144, *אלדד ומידד*) — anchor Num 11:16–17, 26, 29.
(a) Candle-from-candle vs vessel-poured-out: Bamidbar Rabbah 15:19 (the seventy) vs 21:15 (Joshua).
(b) What they prophesied: three views (Sanhedrin 17a). (c) "Would that all were prophets":
Akedat Yitzhak (the humblest man, no envy) + Malbim.

**Cloud & Trumpets · 1967** (160556, *החצוצרות*) — anchor Num 10:2, 7, 9–10.
(a) תקיעה vs תרועה: HaKtav VeHaKabbalah (joining-sound vs breaking-sound). (b) והרעותם / ונזכרתם:
Abarbanel (the blast shakes the heart toward return; "be remembered" = "make yourselves worthy").

**Cloud & Trumpets · 1969** (160759, *הענן והחצוצרות*) — anchor Num 9:19, 21, 23; 10:10.
(a) Motion-by-the-cloud as re-education against astrology: Akedat Yitzhak (Sha'ar 72). (b) Did the
schedule burden or spare them: Ramban (a test of obedience) vs Bekhor Shor (it only ever lifted
at dawn).

**Source-token note:** the sheet leans heavily on commentators with no dedicated CSS color token
(Sforno, Rashbam, Hirsch, Akedat Yitzhak, Malbim, Chovot HaLevavot, Alshekh, HaKtav VeHaKabbalah,
Bekhor Shor, Haamek Davar, Shadal, Abarbanel). They render in the neutral warm-brown fallback;
Rashi / Ramban / Ibn Ezra carry their dedicated colors. A follow-up could add tokens for the
recurring voices (Hirsch, Sforno, Abarbanel) — one CSS line each in `close-read.css`.
