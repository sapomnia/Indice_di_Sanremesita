# Indice di Sanremesità 2026

Un algoritmo che misura quanto le canzoni in gara al Festival di Sanremo 2026 somigliano, dal punto di vista testuale, ai brani saliti sul podio nell'ultimo decennio (2016–2025).

L'indice è un valore compreso tra **0** (nessuna somiglianza con il "DNA sanremese") e **1** (perfetta aderenza al profilo dei vincitori).

## L'idea

I testi delle canzoni che vincono Sanremo condividono tratti ricorrenti: una certa ricchezza lessicale, un certo grado di ripetitività (ritornelli, hook), temi che tornano di edizione in edizione, una struttura che alterna strofe e ritornelli in proporzioni simili. L'Indice di Sanremesità prova a catturare questi tratti con un approccio quantitativo.

## I dati

- **`Testi_Sanremo.json`** — Corpus di riferimento: i testi dei primi tre classificati delle ultime 10 edizioni (2016–2025), 29 brani in tutto. Per ogni brano sono indicati edizione, piazzamento, artista, titolo e testo completo.
- **`sanremo2026_testi.json`** — I 30 testi delle canzoni in gara nell'edizione 2026.

## Come funziona l'algoritmo

### Il corpus di riferimento è pesato

Non tutti i brani del corpus contano allo stesso modo. I primi classificati pesano di più nella costruzione del profilo di riferimento:

| Piazzamento | Peso |
|---|---|
| 1° classificato | 3 |
| 2° classificato | 2 |
| 3° classificato | 1 |

Questo significa che le caratteristiche dei vincitori influenzano il modello il triplo rispetto a quelle dei terzi classificati.

### Quattro dimensioni di analisi

L'indice finale è la media pesata di quattro sotto-punteggi, ciascuno compreso tra 0 e 1.

#### 1. Lessico (peso: 29%)

Misura quanto il profilo lessicale della canzone è vicino a quello medio dei vincitori. Si compone di tre sotto-metriche:

- **TTR (Type-Token Ratio)**: rapporto tra parole uniche e parole totali. Valori alti indicano un vocabolario più vario, valori bassi più ripetitività lessicale. La media dei vincitori si aggira intorno a 0.45.
- **Lunghezza media delle parole** (in caratteri): proxy per il registro linguistico — parole più corte tendono a indicare un linguaggio più diretto e colloquiale.
- **Numero totale di parole**: i brani vincitori hanno una "taglia" tipica (~275 parole). Testi molto più corti o molto più lunghi si allontanano dal profilo.

Il punteggio lessicale è la media dei tre sotto-punteggi.

#### 2. Densità delle ripetizioni (peso: 18%)

Rapporto tra le parole che compaiono più di una volta nel testo e il totale delle parole. È un proxy per la presenza di ritornelli e hook: un testo con molta ripetizione ha probabilmente un ritornello forte e ricorrente. I vincitori hanno una densità media di circa 0.73.

#### 3. Profilo tematico (peso: 35%)

È la dimensione più importante. Funziona così:

1. Da tutti i testi del corpus si estraggono le **parole contenuto** (sostantivi, verbi, aggettivi), escludendo una lista estesa di stopwords italiane (articoli, preposizioni, congiunzioni, pronomi, ausiliari e verbi molto comuni come "fare", "dire", "andare").
2. Si costruisce un **vocabolario tematico pesato**: ogni parola ha un peso proporzionale alla sua frequenza nel corpus, moltiplicata per il peso del piazzamento del brano in cui compare.
3. Si applica un **filtro anti-fingerprint**: vengono escluse le parole che compaiono in un solo brano del corpus, anche se con frequenza alta. Parole come "cumbia" (solo in "La noia"), "brividi" (solo nell'omonima canzone), "karma" (solo in "Occidentali's Karma") sono specifiche di un singolo brano, non temi ricorrenti a Sanremo. Dopo il filtro restano circa 300 parole genuinamente trasversali.
4. Per ogni canzone 2026 si calcola quanto del vocabolario tematico è "coperto" dal testo, pesando per l'importanza di ogni parola.

Le parole più pesanti del vocabolario tematico risultante sono: *vita* (14 brani su 29), *amore* (14), *mondo* (11), *tempo* (11), *testa*, *parole*, *giorno*, *cuore*, *occhi*, *paura*.

#### 4. Struttura (peso: 18%)

Rapporto tra le righe di testo che compaiono più di una volta e il totale delle righe. Cattura la presenza di ritornelli e sezioni ripetute: se un blocco di versi torna identico più volte, la metrica sale. I vincitori hanno una media di circa 0.45, cioè quasi metà del testo è composta da sezioni che si ripetono.

### La funzione di confronto: gaussiana

Per ogni dimensione, il punteggio di una canzone 2026 non è un valore assoluto ma una **misura di vicinanza alla media dei vincitori**. La funzione usata è una gaussiana:

```
score = exp(−(valore − media)² / (2 × σ²))
```

Dove `media` e `σ` (deviazione standard) sono calcolati sul corpus di riferimento con pesi per piazzamento.

- Se il valore della canzone è esattamente uguale alla media dei vincitori → punteggio = 1
- Se si discosta di 1 deviazione standard → punteggio ≈ 0.61
- Se si discosta di 2 deviazioni standard → punteggio ≈ 0.13

Questa funzione premia la conformità al profilo medio senza penalizzare troppo bruscamente le deviazioni moderate.

### Il punteggio finale

```
Sanremesità = 0.29 × Lessico + 0.18 × Ripetizioni + 0.35 × Temi + 0.18 × Struttura
```

## Come eseguire

Requisiti: Python 3.

```bash
python sanremesita_v3.py
```

I file JSON di input devono trovarsi nella stessa directory (o vanno aggiornati i percorsi nel codice). L'output è:

- **`sanremesita_2026.csv`** — Classifica con punteggio complessivo e sotto-punteggi, separatore `;`
- **`sanremesita_2026_dettaglio.json`** — Dati completi con metriche grezze per ogni canzone

## Limiti e avvertenze

- L'analisi è **puramente testuale**. Non considera melodia, arrangiamento, performance, carisma dell'artista, dinamiche di voto o fattori extra-musicali che a Sanremo contano eccome.
- Il profilo tematico cattura la **presenza** di parole, non il loro significato o contesto. Una canzone che usa "amore" in senso ironico viene trattata allo stesso modo di una che lo usa in senso romantico.
- La struttura si basa su **righe identiche ripetute**. Ritornelli con piccole variazioni tra una ripetizione e l'altra non vengono catturati come ripetizioni strutturali.
- Il corpus comprende solo i primi tre classificati, non l'intero campo dei partecipanti. Il modello descrive cosa vince, non cosa partecipa.
- Un punteggio alto non è una previsione di vittoria. È una misura di somiglianza stilistica con il passato — e Sanremo a volte premia proprio chi rompe gli schemi.

## Crediti

Progetto di data journalism di [Riccardo Saporiti](https://github.com/riccardosaporiti).

Analisi realizzata con l'assistenza di Claude (Anthropic).
