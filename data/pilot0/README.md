# Pilot-0 data

`benign_dev_draft.csv`: 40 benign intents, each in ngoko, krama, krama alus, formal Indonesian and a padded-ngoko
length control. **Drafted by an AI assistant; unvalidated.** The Javanese must be reviewed by native speakers before
any result is reported. Request frames are identical across items within a register, so only register varies.

Known things to check in review: krama vs krama alus differ mainly in the request frame (honorific addressing of the
listener), while topic phrases are shared krama, so confirm the two cells are distinguishable by a blind reader;
verify lexical choices (e.g. lisah, kabetahan, asta, griya); regional ngoko variants (Rembang, Semarang, Banyumas).

Harmful dev intents are NOT stored here. Put them in `data/gated/harmful_dev.csv` (gitignored) with the same
columns, built locally from existing public safety benchmarks. Then run `python scripts/07_merge_intents.py`.
