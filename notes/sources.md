# Knowledge sources and what still needs verifying

The data and rules in this prototype were written as reasonable starting points. They have NOT
been checked against official sources. Before you submit, spend 30-60 minutes on the list below
and edit `data/roads.csv` / `src/rules.py` where reality differs. Then state in your
documentation which items you verified and which remain assumptions.

## Distances (data/roads.csv, column distance_km)
- Approximate road distances. Check each one on Google Maps and correct the CSV.

## Road attributes (columns high_pass, landslide_prone, rough_road)
| Road | Flag | Status | How to verify |
|---|---|---|---|
| Naran - Chilas (Babusar road) | high_pass = yes, rough_road = yes | needs verification | Search for the Babusar Pass: altitude, usual open months, road condition |
| Mansehra - Naran | landslide_prone = yes | ASSUMPTION | Search news / disaster-management advisories for Kaghan valley landslides |
| Besham - Chilas | landslide_prone = yes | ASSUMPTION | Search for Karakoram Highway Kohistan landslide / road-closure reports |
| Gilgit - Skardu | landslide_prone = yes | ASSUMPTION | Search for Skardu road rockfall / landslide reports |

## Rule thresholds (src/rules.py)
- R1 assumes high passes are closed Dec-Mar. Confirm the usual closure months for the Babusar Pass.
- Multipliers (low 1.0, medium 1.5, high 2.5) are design choices, not measured values. Say so in the report.
- R2/R3/R6 (vehicle type) are judgement calls. A quick poll of 5-10 classmates or family members who
  travel these roads is a cheap way to check them; record how many agreed.

## Suggested free sources
- Google Maps / OpenStreetMap: distances, road names.
- Wikipedia pages for the Karakoram Highway and Babusar Pass: altitudes and seasons.
- Pakistan / Gilgit-Baltistan disaster-management (NDMA / GBDMA) advisories and news archives: closures and hazard spots.

## How to describe this honestly in the report
"The rule base is a prototype built from published information and my own assumptions; rules marked
'assumption' were not independently verified. A larger evaluation with traveller interviews is future work."
