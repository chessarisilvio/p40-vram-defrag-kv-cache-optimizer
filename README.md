# P40 VRAM Defrag & KV-Cache Optimizer

Script Python/C++ che monitora frammentazione VRAM P40 e applica compattazione KV-cache in tempo reale durante contesti 131K, riducendo swap e aumentando tok/s oltre i 42.6.

## Categoria
ottimizzazione

## Difficoltà
Difficile

## Struttura del progetto

- `monitor_vram.py` – monitora l'utilizzo della VRAM della GPU Tesla P40 tramite pynvml.
- `kv_compact.py` – funzione di compattazione della cache KV (chiave-valore) per modelli LLM.
- `run_optimizer.py` – script principale che integra monitoraggio e compattazione.
- `config.yaml` – configurazione (intervalli, soglie, percorsi).
- `.env.example` – variabili d'ambiente di esempio.

## Avvio rapido

```bash
# 1. Clona il repository
git clone <repository-url>
cd p40-vram-defrag-kv-cache-optimizer

# 2. Copia il file di esempio delle variabili d'ambiente
cp .env.example .env
# Modifica .env con i valori effettivi

# 3. Installa le dipendenze
pip install -r requirements.txt

# 4. Esegui l'optimizer
python run_optimizer.py
```

## Licenza

MIT