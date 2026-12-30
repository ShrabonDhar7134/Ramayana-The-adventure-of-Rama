# Ramayana: The Adventure of Rama

A story-driven 2D browser game of Valmiki's Ramayana. Players walk through key episodes, face the same dilemmas as the characters, and compare their counsel with the cited epic. Short quizzes before and after measure what changed.

The first chapter is **The Golden Deer** (Aranya Kanda, sargas 31 to 56): fourteen scenes, four pauses for counsel, a before and after quiz, and a library of cards. It is being rebuilt as a painted, side-on 2D game; scenes 6 to 9 (the flowers and the deer, Lakshmana's warning, the chase, Lakshmana leaves the hut) scene 12 (Jatayu's last battle) and scene 13 (Sita leaves her jewels with five Vanaras) are playable now. An earlier 3D version stays in this repository's history, up to commit `35a0525`.

## Folders

- `web/` is the site: plain JavaScript, with no build step.
- `story/` holds the dialogue with its sources, scene by scene.
- `tools/art/` holds the Python scripts that cut and prepare the art. The other files in `tools/` play the game in a test browser.

## Run it on your computer

```
cd web
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Sources and credits

- Story: Valmiki Ramayana, paraphrased from the translation at sanskritdocuments.org. Lines are never quotations, and anything the text does not say is marked "Filled in".
- Characters and backgrounds are cut, repaired and animated from AI-generated pictures supplied by the project owner.
- Rozha One and Tiro Devanagari Sanskrit (SIL Open Font Licence).
