# Ramayana: The Adventure of Rama

A story-driven 3D browser game of Valmiki's Ramayana. Players walk through key episodes, face the same dilemmas as the characters, and compare their counsel with the cited epic. Short quizzes before and after measure what changed.

The first chapter is **The Golden Deer** (Aranya Kanda, sargas 31 to 56). It is being built now, and the game does not start yet.

## Folders

- `web/` is the site: plain JavaScript modules and three.js, with no build step.
- `tools/` holds the Python scripts that sculpt the characters, animals and textures into `web/assets/`.

## Run it on your computer

```
cd web
python3 -m http.server 8000
```

Then open http://localhost:8000. Until the chapter is playable, http://localhost:8000/viewer.html?c=rama shows one character. Other names: sita, lakshmana, ravana, mendicant, maricha, surpa, akampana, deer, chital, mule, jatayu, vanara.

## Sources and credits

- Story: Valmiki Ramayana, paraphrased from the translation at sanskritdocuments.org. Lines are never quotations, and anything the text does not say is marked "Filled in".
- Bodies are shaped from the MakeHuman base mesh (CC0).
- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- three.js (MIT). Rozha One and Tiro Devanagari Sanskrit (SIL Open Font Licence).
