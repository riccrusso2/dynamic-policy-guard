# Dynamic Policy Guard

Sistema di redazione PII policy-aware basato su architettura RAG (Retrieval-Augmented Generation).

## Descrizione

Dynamic Policy Guard è un microservizio HTTP che gestisce la redazione di informazioni personali (PII) nei testi in base a policy specifiche per cliente. Invece di hardcodare le regole di redazione nel codice, il sistema usa un approccio basato su retrieval semantico: le policy sono documenti testuali che vengono interrogati dinamicamente per determinare come trattare ogni tipo di dato.


## Caratteristiche principali

- **Retrieval semantico**: Le decisioni di redazione vengono prese cercando la policy corretta in un corpus di documenti usando embeddings vettoriali
- **Tracciabilità**: Ogni trasformazione applicata viene giustificata citando il documento sorgente
- **Estensibilità**: Nuove azioni di redazione possono essere aggiunte senza modificare la logica core
- **Zero hardcoding**: Nessuna logica if/else per cliente nel codice

## Architettura

Il progetto usa un'architettura a grafo (LangGraph) che orchestra quattro fasi principali:

1. **Retrieval**: Cerca nel vector store (ChromaDB) le policy rilevanti in base a customer_id e tipo di entità
2. **Reasoning**: Interpreta il testo della policy trovata e mappa l'azione descritta a una funzione concreta
3. **Execution**: Applica le trasformazioni al testo originale
4. **Rewrite** : Riscrive il testo redacted

### Azioni supportate

- `REDACT`: Sostituisce il valore con `[REDACTED]`
- `HASH`: Calcola SHA-256 e ritorna l'hash in formato hex
- `MASK_LAST_4`: Mostra solo gli ultimi 4 caratteri, maschera il resto con asterischi
- `KEEP`: Mantiene il dato in chiaro


## Requisiti

- Python 3.10 o superiore

## Installazione

```bash
# Clona il repository
git clone <repo-url>
cd dynamic-policy-guard

# Crea virtual environment
python -m venv venv
source venv/bin/activate  

# Installa dipendenze
pip install -r requirements.txt
```

Al primo avvio il sistema scaricherà automaticamente il modello `all-MiniLM-L6-v2` (circa 80MB).

## Avvio

```bash
python run.py
```

Il servizio sarà disponibile su `http://localhost:8000`.

## Utilizzo

### Endpoint principale: POST /redact

Applica la redazione PII a un testo con entità già identificate.

### Endpoint di debug: POST /policy/explain

Mostra quale policy verrebbe applicata senza eseguire la redazione.


## Scelte progettuali

### Perché LangGraph?

LangGraph fornisce un framework orchestrare workflow complessi. In questo caso il flusso Retrieval -> Reasoning -> Execution è naturalmente modellabile come grafo, e LangGraph gestisce automaticamente lo state management e la tracciabilità tra i nodi.

### Perché ChromaDB?

ChromaDB è leggero, non richiede server separati e si integra bene con sentence-transformers. Per un progetto che deve girare completamente in locale è una scelta ottima.

### Perché all-MiniLM-L6-v2?

È un buon compromesso tra dimensioni e qualità degli embeddings. Funziona bene per testi brevi come le nostre policy. 

### Pattern Strategy per le azioni

Ogni azione (REDACT, HASH, etc.) è una classe separata che implementa un'interfaccia comune. Aggiungere una nuova azione richiede solo di creare una nuova classe e registrarla nel factory, senza toccare la logica di orchestrazione.


## Testing

```bash
python examples/test_requests.py
```

