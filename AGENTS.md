# Working on this website

- Preserve the migrated visual design unless the user requests a redesign.
- Edit `src/data/*.json` for text/publications; use the existing publication component.
- `public/styles/*.css` and `public/scripts/*.js` preserve original Carrd output.
  Avoid replacing them with a new framework or default styles.
- Run `python scripts/build.py` and `python scripts/check.py` after edits.
- Check responsive layout when changing structure or media.
- Never run `scripts/import_carrd.py` for normal edits: it overwrites source data.
- Keep `migration/original/` immutable as the migration baseline.
- Do not commit `dist/`, verification screenshots, credentials, or local server logs.
- Current publication target is `swang3081.github.io`. DNS cutover is a separate task.
