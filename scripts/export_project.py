"""Export a built project page for its existing independent subdomain.

Run build.py first, then: python scripts/export_project.py hamwave --output _site
The output contains no other research pages or personal-homepage assets.
"""
import argparse
from pathlib import Path
import shutil

from build import ROOT, DIST, SITES


def export_project(name, output):
    output = Path(output).resolve()
    root = ROOT.resolve()
    if root not in output.parents or output == DIST or output in DIST.parents:
        raise ValueError('Export output must be a new directory inside the checkout')
    if output.exists():
        raise ValueError(f'Export output already exists: {output}')
    source = DIST / name / 'index.html'
    if not source.exists():
        raise ValueError('Run python scripts/build.py before exporting')
    output.mkdir(parents=True)
    shutil.copy2(source, output / 'index.html')
    shutil.copytree(DIST / name / 'figures', output / name / 'figures')
    for folder, filename in [('styles', 'project.css'), ('scripts', 'project.js')]:
        (output / folder).mkdir()
        shutil.copy2(DIST / folder / filename, output / folder / filename)
    (output / 'CNAME').write_text(f'{name}.sinanw.com\n', encoding='utf-8')
    (output / '.nojekyll').touch()
    print(f'Exported {name}.sinanw.com to {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', choices=[site for site in SITES if site != 'home'])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    export_project(args.project, args.output)
