# Working on this website

- Preserve the migrated visual design unless the user requests a redesign.
- Edit `src/data/*.json` for text/publications; use the existing publication component.
- The four redesigned project pages use the `project` object in their JSON,
  `src/pages/project.html`, `scripts/project_pages.py`, and shared
  `public/styles/project.css` / `public/scripts/project.js`.
- `public/styles/*.css` and `public/scripts/*.js` preserve original Carrd output.
  Avoid replacing them with a new framework or default styles.
- Run `python scripts/build.py` and `python scripts/check.py` after edits.
- Check responsive layout when changing structure or media.
- Never run `scripts/import_carrd.py` for normal edits: it overwrites source data.
- Keep `migration/original/` immutable as the migration baseline.
- Do not commit `dist/`, verification screenshots, credentials, or local server logs.
- The central source repository is `swang3081/sinanw-website`, serving `sinanw.com`.
  Each `{project}-project-page` repository builds from this central source for
  its existing subdomain. Run `scripts/publish_projects.py --publish` after a
  source update to publish those sites. See README.md for deployment commands.
- `swang3081/EPIC` remains independent. Do not rename the homepage repository
  back to `swang3081.github.io`: that reintroduces inherited custom-domain redirects.
- DNS changes are separate from normal content edits and require user direction.
