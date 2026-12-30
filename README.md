# Ramayana: The Adventure of Rama

A story-driven 3D browser game of Valmiki's Ramayana. Players walk through key episodes, face the same dilemmas as the characters, and compare their counsel with the cited epic. Short quizzes before and after measure what changed.

The first chapter is **The Golden Deer** (Aranya Kanda, sargas 31 to 56). It is playable from start to end: fourteen scenes, four pauses for counsel, a before and after quiz, and a library of cards. You play Rama, Sita, Lakshmana and Jatayu.

## Folders

- `web/` is the site: plain JavaScript modules and three.js, with no build step.
- `tools/` holds the Python scripts that sculpt the characters, animals and textures into `web/assets/`.

## Run it on your computer

```
cd web
python3 -m http.server 8000
```

Then open http://localhost:8000. `?scene=8` starts at a scene, and `viewer.html?c=rama` shows one character.

## Check it

`tools/check.sh` parses every module. `tools/runs.sh 6 90 7 8` plays scenes 7 and 8 by itself in headless Chrome and saves frames. `tools/hand.mjs 12` plays a scene with real keys and mouse. `tools/uitest.mjs 390 844 touch` walks the menus and quiz at phone size. The scripts expect Chrome and puppeteer-core; set the paths at the top of each file.

## Sources and credits

- Story: Valmiki Ramayana, paraphrased from the translation at sanskritdocuments.org. Lines are never quotations, and anything the text does not say is marked "Filled in".
- Bodies are shaped from the MakeHuman base mesh (CC0).
- Faces, clothes and ornaments follow AI-generated reference pictures supplied by the project owner; face colours are projected from those pictures onto the models.
- Skin detail on faces and bodies is blended from the MakeHuman project skin photographs (the images are marked CC0 / public domain).
- Rocks, ferns, bark, ground and moss are scans from [Poly Haven](https://polyhaven.com) (CC0): rock_moss_set_01, rock_moss_set_02, fern_02, bark_brown_02, forest_leaves_02, forest_leaves_03, forest_ground_06.
- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- three.js (MIT). Rozha One and Tiro Devanagari Sanskrit (SIL Open Font Licence).
