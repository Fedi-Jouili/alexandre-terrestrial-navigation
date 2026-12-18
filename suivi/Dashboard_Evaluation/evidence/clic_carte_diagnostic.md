# Diagnostic du clic sur la carte historique (page 18) — 2026-12-17

Méthode : Edge sans fenêtre piloté par le protocole DevTools ; clic souris réel (Input.dispatchMouseEvent) au pixel
où MapLibre projette le marqueur de l'épisode (map.project([lon, lat])).

| Essai | Instance | Épisode visé | Événements Plotly dans le navigateur | Sélection reçue par Python | Fiche affichée après |
|---|---|---|---|---|---|
| 1 | dashboard (8502) | E12 Gaugamèles | plotly_hover, plotly_selected, plotly_click avec customdata E12 | aucune relance du script | inchangée (E01 Hellespont) |
| 2 | copie instrumentée de p18 (8504, hors projet) | E07 Issos (1er clic) | — | aucune relance (carto_sel = None) | inchangée |
| 3 | idem | E07 Issos (2e clic) | — | relance avec sélection VIDE (2e clic = désélection) | inchangée (E01) |
| 4 | idem | E16 Persépolis | — | point du calque 1 « étapes des itinéraires décrits », customdata « lieu:pleiades:922695 » (filtré par la page, qui n'accepte que « E… ») | inchangée |

Témoin : une application Streamlit minimale (même version 1.68, Scattermap, on_select="rerun") renvoie bien le point
cliqué (customdata « B2 ») : la limite n'est pas Streamlit mais la page (marqueurs superposés de plusieurs calques,
premier clic non transmis, second clic qui désélectionne).

Conclusion : la fiche s'ouvre par la liste déroulante, pas de façon fiable par un clic sur la carte. La
fonctionnalité « étapes cliquables » annoncée n'est pas démontrée en usage réel. Le dashboard n'a pas été modifié ;
la copie instrumentée vivait dans un dossier temporaire et a été arrêtée.
