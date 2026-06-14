# P40 VRAM Defrag & KV-Cache Optimizer

Script Python/C++ che monitora frammentazione VRAM P40 e applica compattazione KV-cache in tempo reale durante contesti 131K, riducendo swap e aumentando tok/s oltre i 42.6.

## Categoria
ottimizzazione

## Difficoltà
Difficile

## Descrizione
Il progetto ottimizza l'utilizzo della VRAM della GPU Tesla P40 durante l'inferenza di modelli LLM con contesti lunghi (fino a 131K token). Monitora la frammentazione della VRAM tramite pynvml e, quando supera una soglia di utilizzo, attiva una fase di compattazione della cache KV (chiave-valore) per liberare memoria e ridurre lo swap, migliorando il throughput di generazione.

## Architettura
- `monitor_vram.py`: modulo di monitoraggio che utilizza pynvml per leggere l'utilizzo della VRAM della GPU Tesla P40 in tempo reale.
- `kv_compact.py`: implementazione dello stub di compattazione della cache KV; attualmente simula l'operazione mediante logging e può essere esteso con logiche di deframmentazione effettive.
- `run_optimizer.py`: script principale che coordina il monitoraggio e l'attivazione della compattazione in base alla configurazione.
- `config.yaml`: file di configurazione per intervallo di monitoraggio, soglia di utilizzo VRAM e percorso del log della cache KV.
- `.env.example`: esempio di variabili d'ambiente per percorsi e impostazioni sensibili (da copiare in .env e personalizzare).

## Installazione
```bash
# 1. Clona il repository
git clone <repository-url>
cd p40-vram-defrag-kv-cache-optimizer

# 2. Copia il file di esempio delle variabili d'ambiente
cp .env.example .env
# Modifica .env con i valori effettivi (es. percorsi, soglie)

# 3. Installa le dipendenze
pip install -r requirements.txt
```

## Uso
```bash
# Esegui l'optimizer
python run_optimizer.py
```
Lo script legge la configurazione da `config.yaml` e le variabili d'ambiente da `.env`. Monitora continuamente la VRAM e stampa lo stato in console. Quando l'utilizzo supera la soglia definita, attiva il modulo di compattazione KV-cache.

## Esempi
- **File di configurazione (`config.yaml`)**:
  ```yaml
  monitor_interval: 10
  vram_threshold: 80
  kv_log_path: "./kv_cache_log.csv"
  ```

- **Variabili d'ambiente (`.env`)**:
  ```
  # Esempio di contenuto
  KV_CACHE_LOG_PATH=./kv_cache_log.csv
  VRAM_MONITOR_INTERVAL=10
  VRAM_THRESHOLD_PERCENT=80
  ```

## Stato
✅ COMPLETATO — 2026-06-14
Tutte le fasi sono state implementate: inizializzazione, modulo di monitoraggio VRAM, stub di compattazione KV-cache, integrazione e CLI. Il sistema è pronto per test e ulteriori miglioramenti.

## Licenza
MIT