# Dashboard de pilotage — Demo

Dashboard interactif de suivi de rentabilite par dossier, mission ou mandat, construit avec Streamlit. Les donnees sont lues en direct depuis une source externe et se mettent a jour automatiquement, sans intervention sur le code.

## Fonctionnalites

- Indicateurs cles : CA facture, couts, marge totale, nombre de dossiers en perte
- Filtres croises par client et par statut
- Evolution de la marge par mois
- Marge par client
- Tableau detaille trie par marge

## Stack technique

- [Streamlit](https://streamlit.io) — interface
- [Pandas](https://pandas.pydata.org) — traitement des donnees
- [Plotly](https://plotly.com/python/) — graphiques interactifs
