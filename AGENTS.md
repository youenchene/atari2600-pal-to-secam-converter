# Atelier SECAM

- Périmètre : couleurs uniquement. Conserver instructions, synchronisation, entrées et son. Vérifier pour chaque octet modifié que `(avant ^ après) & 0xF1 == 0`.
- Travailler depuis la racine. Garder les cartouches originales en lecture seule et les sorties dans `out/`. Versionner les profils, jamais les ROM ou captures.
- Nouvelle empreinte : suivre « Ajouter une cartouche » dans `README.md`. Confirmer le rôle de chaque offset avant de le déclarer. Une occurrence d’un octet de couleur ne prouve rien à elle seule.
- Après modification : lancer `python3 -m unittest -v` puis régénérer la revue des jeux concernés. Vérifier le contraste des objets jouables, des scores et des fonds. Rapporter les scènes ou couleurs sans couverture.
- La validation appartient à l’humain. Fournir `out/index.html` et les propositions. Utiliser `build` uniquement avec le JSON exporté par l’utilisateur pour ce dump. Si les captures divergent, corriger le profil et refaire la revue.
