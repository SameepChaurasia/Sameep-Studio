# The scenes

| Folder | What it draws |
|---|---|
| `motion-kit` | the engine (`kit/engine.js`), 3D charts, maps, documents, story scenes, and `build_project.py`, which turns a video into a web page |
| `teach-kit` | flat scenes: everyday things, characters, quizzes, markets, physics, end card, camera moves between shots (`travel.js`) |
| `stickman-2d` | thin-ink people with poses, props and places |
| `iso-miniature-2d` | isometric towns, companies, ports, mines |
| `explainers-2d` | pixel-art explainer |

The comment above each scene function lists all its settings. Working examples: [GALLERY.md](../GALLERY.md).

## Add a scene

1. Write one function in the kit it fits, for example `teach-kit/kit/fx.js`:

   ```js
   /** lighthouse: a beam lights one word after the other. { words: [{ text, at }] } */
   export function lighthouse(ctx, p, dur) {
     const b = new Board(ctx, p);
     const words = p.words.map((w, i) => ({ ...w, el: b.text(b.layer, w.text, { x: b.W / 2, y: 300 + i * 120, size: 80, anchor: 'middle' }) }));
     return { update(t) { b.tick(t); words.forEach((w) => reveal(w.el, prog(t, w.at, 0.4), 20)); } };
   }
   ```

2. Add its name to `TEMPLATES` at the end of the file: `lighthouse`.
3. Add an example to `gallery/examples.py` and run `studio gallery lighthouse`. It renders the picture, reports overlapping text and writes the entry into GALLERY.md.

## Rules for scenes

- **A frame depends only on `t`.** No clocks, no `Math.random` (use `mulberry32(seed)`), nothing remembered from the frame before. The renderer jumps to any time in any order.
- Physics is simulated once, when the scene is built, and stored.
- Both formats: `ctx.portrait` says which one it is. The lower part of a Short belongs to captions and buttons of the app.
- Colours come from the theme (`b.P.key`, `b.P.gain`, …), never as fixed values, so every channel keeps its look.
- Money signs come from `CURRENCY`, never typed.
- Text shrinks until it fits, and reports itself when it cannot.
- Draw things yourself: no logos, no known characters, no real people.
