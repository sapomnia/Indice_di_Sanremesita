import json, re, math, csv
from collections import Counter, defaultdict

# --- STOPWORDS ---
STOPWORDS = set("""
a abbia abbiamo abbiano abbiate ad agl agli ai al alla alle allo anche
avemmo avendo avere avesse avessero avessi avessimo aveste avesti avete
aveva avevamo avevano avevate avevi avevo avrai avranno avrebbe avrebbero
avrei avremmo avremo avreste avresti avrete avrà avrò avuta avute avuti
avuto c ce chi ci co coi col come con contro cui da dagl dagli dai dal
dalla dalle dallo de degl degli dei del dell della delle dello di dov
dove e ebbe ebbero ebbi ed era erano eravamo eravate eri ero essa esse
essendo esser essere esseri essersi essesse essessero essessi essessimo
esseste essesti essete essendo essere essi essiamo essiate essuta essute
essuti essuto eu fa faccia facciamo facciano facciate faccio facemmo
facendo facesse facessero facessi facessimo faceste facesti faceva facevamo
facevano facevate facevi facevo fai fanno farai faranno farebbe farebbero
farei faremmo faremo fareste faresti farete farà farò fate fece fecero
feci fo forse fu fui fummo fur furono gli ha hai hanno ho i il in io
l la ladi le lei li lo loro lui ma me mi mia mie miei mio ne negl negli
nei nel nell nella nelle nello no noi non nostra nostre nostri nostro o
per perchè perché più po poi prima puo può quale quanta quante quanti
quanto quella quelle quelli quello questa queste questi questo qui quindi
s sa sarai saranno sarebbe sarebbero sarei saremmo saremo sareste saresti
sarete sarà sarò se sei si sia siamo siano siate siete sono sta stai
stando stanno starai staranno starebbe starebbero starei staremmo staremo
stareste staresti starete starà starò stava stavamo stavano stavate stavi
stavo stemmo stesse stessero stessi stessimo steste stesti stette stettero
stetti stia stiamo stiano stiate sto su sua sue sugl sugli sui sul sull
sulla sulle sullo suo suoi ti tra tu tua tue tuo tuoi tutti tutto u un
una uno uomo v vi voi vostra vostre vostri vostro è già sì sé così
ancora dove quando come mai sempre solo già molto tanto poco troppo tutto
niente ogni cosa altro bene male qui qua là lì allora dove perché anche
ancora pure però dunque eppure oppure mentre che chi cui quale quanto
nulla alcuna alcuno qualche qualcuna qualcuno qualcosa nessuna nessuno
eh oh ah già né senza sotto sopra dopo prima dentro fuori via avanti
indietro su giù là qua qui dove come se non più
lo la li le mi ti ci vi si ne me te ce ve se un uno una
del della dei delle degli dal dalla dai dalle dagli nel nella nei nelle
negli sul sulla sui sulle sugli al alla ai alle agli col
di a da in con su per tra fra
e o ma ed od
il lo la i gli le
che chi cui
""".split())
STOPWORDS.update("""
è sono sei siamo siete stato stata stati state essere
ho hai ha abbiamo avete hanno avere avuto
faccio fai fa facciamo fate fanno fare fatto
vado vai va andiamo andate vanno andare andato
dico dici dice diciamo dite dicono dire detto
sto stai sta stiamo state stanno stare
so sai sa sappiamo sapete sanno sapere
posso puoi può possiamo potete possono potere
voglio vuoi vuole vogliamo volete vogliono volere
devo devi deve dobbiamo dovete devono dovere
vengo vieni viene veniamo venite vengono venire
vedo vedi vede vediamo vedete vedono vedere
prendo prendi prende prendiamo prendete prendono prendere
metto metti mette mettiamo mettete mettono mettere
""".split())

def tokenize(testo):
    testo = testo.lower()
    testo = re.sub(r'[^\w\sàèéìòùâêîôûäëïöü]', ' ', testo)
    return [p for p in testo.split() if len(p) > 1]

def tokenize_content(testo):
    return [p for p in tokenize(testo) if p not in STOPWORDS]

def calcola_ttr(parole):
    if not parole: return 0
    return len(set(parole)) / len(parole)

def calcola_lunghezza_media_parole(parole):
    if not parole: return 0
    return sum(len(p) for p in parole) / len(parole)

def calcola_densita_ripetizioni(parole):
    if not parole: return 0
    counter = Counter(parole)
    ripetute = sum(count for word, count in counter.items() if count > 1)
    return ripetute / len(parole)

def calcola_struttura(testo):
    righe = [r.strip().lower() for r in testo.split('\n') if r.strip()]
    if not righe: return 0
    counter = Counter(righe)
    righe_in_ripetizione = sum(count for line, count in counter.items() if count > 1)
    return righe_in_ripetizione / len(righe)

def gaussiana(valore, media, std):
    if std == 0:
        return 1.0 if abs(valore - media) < 0.001 else 0.0
    return math.exp(-((valore - media) ** 2) / (2 * std ** 2))

def media_pesata(valori, pesi):
    return sum(v * p for v, p in zip(valori, pesi)) / sum(pesi)

def std_pesata(valori, pesi, media):
    return math.sqrt(sum(p * (v - media)**2 for v, p in zip(valori, pesi)) / sum(pesi))

def peso_classifica(c):
    if '1°' in c: return 3
    elif '2°' in c: return 2
    return 1

# --- CARICAMENTO ---
with open('/mnt/user-data/uploads/Testi_Sanremo.json') as f:
    corpus = json.load(f)
with open('/mnt/user-data/uploads/sanremo2026_testi.json') as f:
    gara2026 = json.load(f)

# --- ANALISI CORPUS ---
corpus_metriche = []
for brano in corpus:
    testo = brano['testo']
    parole = tokenize(testo)
    parole_contenuto = tokenize_content(testo)
    peso = peso_classifica(brano.get('classifica', ''))
    corpus_metriche.append({
        'artista': brano['artista'], 'peso': peso,
        'ttr': calcola_ttr(parole),
        'lung_media_parole': calcola_lunghezza_media_parole(parole),
        'num_parole': len(parole),
        'densita_ripetizioni': calcola_densita_ripetizioni(parole),
        'struttura': calcola_struttura(testo),
        'parole_contenuto': parole_contenuto
    })

pesi_corpus = [m['peso'] for m in corpus_metriche]

# Stats metriche quantitative
stats = {}
for nome in ['ttr', 'lung_media_parole', 'num_parole', 'densita_ripetizioni', 'struttura']:
    valori = [m[nome] for m in corpus_metriche]
    media = media_pesata(valori, pesi_corpus)
    std = std_pesata(valori, pesi_corpus, media)
    stats[nome] = {'media': media, 'std': std}
    print(f"Corpus - {nome}: media={media:.4f}, std={std:.4f}")

# --- VOCABOLARIO TEMATICO CON FILTRO FINGERPRINT ---
# Step 1: in quanti brani distinti compare ogni parola
parola_brani = defaultdict(set)
for i, brano in enumerate(corpus):
    for p in set(tokenize_content(brano['testo'])):
        parola_brani[p].add(i)

# Step 2: frequenze pesate
vocab_freq = Counter()
for m in corpus_metriche:
    for p in m['parole_contenuto']:
        vocab_freq[p] += m['peso']

totale = sum(vocab_freq.values())

# Step 3: filtro — almeno 3 occorrenze pesate E presente in almeno 2 brani
vocab_tematico = {p: f/totale for p, f in vocab_freq.items()
                  if f >= 3 and len(parola_brani[p]) >= 2}

print(f"\nVocabolario tematico (filtrato): {len(vocab_tematico)} parole")
print("Top 20:")
for p, w in sorted(vocab_tematico.items(), key=lambda x: -x[1])[:20]:
    print(f"  {p}: {w:.4f} ({len(parola_brani[p])} brani)")

# Score tematico corpus per media/std
def score_tematico(parole_contenuto):
    if not parole_contenuto: return 0
    parole_set = set(parole_contenuto)
    return sum(peso for parola, peso in vocab_tematico.items() if parola in parole_set)

scores_tema_corpus = [score_tematico(m['parole_contenuto']) for m in corpus_metriche]
media_tema = media_pesata(scores_tema_corpus, pesi_corpus)
std_tema = std_pesata(scores_tema_corpus, pesi_corpus, media_tema)
stats['tema'] = {'media': media_tema, 'std': std_tema}
print(f"\nCorpus - score_tematico: media={media_tema:.4f}, std={std_tema:.4f}")

# --- ANALISI 2026 ---
PESI = {'lessico': 0.29, 'ripetizioni': 0.18, 'temi': 0.35, 'struttura': 0.18}

risultati = []
for brano in gara2026:
    testo = brano['testo']
    parole = tokenize(testo)
    parole_contenuto = tokenize_content(testo)
    
    ttr = calcola_ttr(parole)
    lung_media = calcola_lunghezza_media_parole(parole)
    num_parole = len(parole)
    dens_rip = calcola_densita_ripetizioni(parole)
    strutt = calcola_struttura(testo)
    tema = score_tematico(parole_contenuto)
    
    score_lessico = (
        gaussiana(ttr, stats['ttr']['media'], stats['ttr']['std']) +
        gaussiana(lung_media, stats['lung_media_parole']['media'], stats['lung_media_parole']['std']) +
        gaussiana(num_parole, stats['num_parole']['media'], stats['num_parole']['std'])
    ) / 3
    score_ripetizioni = gaussiana(dens_rip, stats['densita_ripetizioni']['media'], stats['densita_ripetizioni']['std'])
    score_struttura = gaussiana(strutt, stats['struttura']['media'], stats['struttura']['std'])
    score_tema = gaussiana(tema, stats['tema']['media'], stats['tema']['std'])
    
    sanremesita = (
        PESI['lessico'] * score_lessico +
        PESI['ripetizioni'] * score_ripetizioni +
        PESI['temi'] * score_tema +
        PESI['struttura'] * score_struttura
    )
    
    risultati.append({
        'artista': brano['artista'], 'titolo': brano['titolo'],
        'sanremesita': round(sanremesita, 4),
        'score_lessico': round(score_lessico, 4),
        'score_ripetizioni': round(score_ripetizioni, 4),
        'score_temi': round(score_tema, 4),
        'score_struttura': round(score_struttura, 4),
        'ttr': round(ttr, 4), 'num_parole': num_parole,
        'dens_ripetizioni': round(dens_rip, 4),
        'struttura_raw': round(strutt, 4), 'tema_raw': round(tema, 4)
    })

risultati.sort(key=lambda x: -x['sanremesita'])

print("\n" + "="*80)
print("INDICE DI SANREMESITÀ 2026 (v3 — con filtro fingerprint)")
print("="*80)
for i, r in enumerate(risultati, 1):
    print(f"\n{i:2d}. {r['artista']} - \"{r['titolo']}\"")
    print(f"    SANREMESITÀ: {r['sanremesita']:.4f}")
    print(f"    Lessico: {r['score_lessico']:.4f} | Ripetizioni: {r['score_ripetizioni']:.4f} | Temi: {r['score_temi']:.4f} | Struttura: {r['score_struttura']:.4f}")

# --- EXPORT ---
csv_path = '/home/claude/sanremesita_2026_v3.csv'
with open(csv_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f, delimiter=';')
    writer.writerow(['Posizione','Artista','Titolo','Indice_Sanremesita','Score_Lessico','Score_Ripetizioni','Score_Temi','Score_Struttura'])
    for i, r in enumerate(risultati, 1):
        writer.writerow([i, r['artista'], r['titolo'], r['sanremesita'], r['score_lessico'], r['score_ripetizioni'], r['score_temi'], r['score_struttura']])

json_path = '/home/claude/sanremesita_2026_v3.json'
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(risultati, f, ensure_ascii=False, indent=2)

print(f"\nCSV: {csv_path}")
print(f"JSON: {json_path}")
