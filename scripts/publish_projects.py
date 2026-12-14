"""Publish standalone project Pages sites from swang3081/sinanw-website.

Default: dispatch existing workflows. Use --setup once to create/configure repos,
--status to inspect them, or --enforce-https after certificates are approved.
Authentication: GH_TOKEN, otherwise the noninteractive Git credential helper.
The token needs repository/Pages administration, contents, and workflow access.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

OWNER = 'swang3081'
CENTRAL = f'{OWNER}/sinanw-website'
MARKER = f'Managed by {CENTRAL}'
PROJECTS = ('hamwave', 'ogpp', 'vpfm', 'evm')
WORKFLOW = '.github/workflows/publish-project.yml'
ROOT = Path(__file__).resolve().parents[1]


def credential():
    token = os.environ.get('GH_TOKEN', '').strip()
    if not token:
        env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='Never',
                   GCM_GUI_PROMPT='0', GIT_ASKPASS='', SSH_ASKPASS='')
        result = subprocess.run(
            ['git', 'credential', 'fill'],
            input=f'protocol=https\nhost=github.com\nusername={OWNER}\n\n',
            text=True, capture_output=True, env=env, timeout=30, check=False)
        fields = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
        token = fields.get('password', '') if result.returncode == 0 else ''
    if not token:
        raise RuntimeError('No GitHub credential available; set GH_TOKEN or sign in with Git.')
    if any(character.isspace() for character in token):
        raise RuntimeError('GitHub credential contains whitespace.')
    return token


class GitHub:
    def __init__(self, token):
        self.token = token

    def request(self, method, path, data=None, missing=False):
        payload = json.dumps(data).encode() if data is not None else None
        request = Request('https://api.github.com' + path, data=payload, method=method,
                          headers={'Authorization': f'Bearer {self.token}',
                                   'Accept': 'application/vnd.github+json',
                                   'X-GitHub-Api-Version': '2022-11-28',
                                   'Content-Type': 'application/json',
                                   'User-Agent': 'sinanw-project-publisher'})
        try:
            with urlopen(request, timeout=45) as response:
                body = response.read()
                return json.loads(body) if body else None
        except HTTPError as error:
            if missing and error.code == 404:
                return None
            try:
                message = json.loads(error.read()).get('message', 'Request failed')
            except (ValueError, AttributeError):
                message = 'Request failed'
            message = str(message).replace(self.token, '[redacted]').replace('\n', ' ')[:250]
            raise RuntimeError(f'{method} {path}: HTTP {error.code}: {message}') from None
        except (URLError, TimeoutError):
            raise RuntimeError(f'{method} {path}: network request failed') from None


def content(file):
    if not file or file.get('type') != 'file' or file.get('encoding') != 'base64':
        return b''
    return base64.b64decode(file['content'])


def put_file(api, repo, path, text, current=None):
    current = current or api.request('GET', f'{repo}/contents/{path}?ref=main', missing=True)
    raw = text.encode('utf-8')
    if current and content(current) == raw:
        return False
    body = {'message': f'Update managed {path}', 'branch': 'main',
            'content': base64.b64encode(raw).decode('ascii')}
    if current:
        body['sha'] = current['sha']
    api.request('PUT', f'{repo}/contents/{path}', body)
    return True


def dispatch(api, repo):
    api.request('POST', f'{repo}/actions/workflows/{WORKFLOW.rsplit("/", 1)[1]}/dispatches',
                {'ref': 'main'})


def run_project(api, project, mode, template=None):
    name, domain = f'{project}-project-page', f'{project}.sinanw.com'
    repo = f'/repos/{OWNER}/{name}'
    metadata = api.request('GET', repo, missing=True)
    if mode == 'status':
        if not metadata:
            print(f'{project}: repository missing')
            return
        pages = api.request('GET', f'{repo}/pages', missing=True)
        runs = api.request('GET', f'{repo}/actions/workflows/{WORKFLOW.rsplit("/", 1)[1]}/runs?per_page=1', missing=True)
        latest = (runs or {}).get('workflow_runs', [])
        run = latest[0] if latest else {}
        certificate = (pages or {}).get('https_certificate') or {}
        print(f'{project}: pages={(pages or {}).get("status", "missing")} '
              f'cname={(pages or {}).get("cname")} cert={certificate.get("state", "none")} '
              f'https={(pages or {}).get("https_enforced", False)} '
              f'run={run.get("conclusion") or run.get("status", "none")}')
        return
    created = metadata is None
    if created:
        if mode != 'setup':
            raise RuntimeError(f'{project}: repository missing; run --setup first.')
        metadata = api.request('POST', '/user/repos', {
            'name': name, 'private': False, 'auto_init': True,
            'description': f'{domain} — {MARKER}'})
        if metadata['default_branch'] != 'main':
            api.request('POST', f'{repo}/branches/{quote(metadata["default_branch"], safe="")}/rename',
                        {'new_name': 'main'})
            metadata['default_branch'] = 'main'
    if metadata.get('private') or metadata.get('archived') or metadata.get('default_branch') != 'main':
        raise RuntimeError(f'{project}: expected a public, active repository with main as default.')
    readme = api.request('GET', f'{repo}/contents/README.md?ref=main', missing=True)
    if not created and MARKER not in content(readme).decode('utf-8', errors='replace').splitlines():
        raise RuntimeError(f'{project}: repository is not marked as managed by this publisher.')
    pages = api.request('GET', f'{repo}/pages', missing=True)
    if pages and pages.get('cname') not in (None, domain):
        raise RuntimeError(f'{project}: refusing to replace unexpected CNAME {pages["cname"]!r}.')
    if mode == 'setup':
        put_file(api, repo, 'README.md',
                 f'# {project.upper()} project page\n\n{MARKER}\n\n'
                 f'Published at https://{domain}/.\n\n'
                 f'Content and build scripts: https://github.com/{CENTRAL}\n'
                 'Edit the central repository, then dispatch this repository\'s publishing workflow.\n', readme)
        if not pages:
            api.request('POST', f'{repo}/pages', {'build_type': 'workflow'})
            pages = {'build_type': 'workflow'}
        settings = {}
        if pages.get('build_type') != 'workflow':
            settings['build_type'] = 'workflow'
        if pages.get('cname') != domain:
            settings['cname'] = domain
        if settings:
            api.request('PUT', f'{repo}/pages', settings)
        changed = put_file(api, repo, WORKFLOW, template.replace('PROJECT_SLUG', project))
        if not changed:
            dispatch(api, repo)
        print(f'{project}: configured; publishing {"triggered by workflow update" if changed else "dispatched"}')
    elif mode == 'enforce_https':
        certificate = (pages or {}).get('https_certificate') or {}
        if not pages or pages.get('cname') != domain or certificate.get('state') != 'approved' or domain not in certificate.get('domains', []):
            raise RuntimeError(f'{project}: expected-domain certificate is not approved; HTTPS unchanged.')
        if not pages.get('https_enforced'):
            api.request('PUT', f'{repo}/pages', {'https_enforced': True})
        print(f'{project}: HTTPS enforced')
    else:
        if not pages or pages.get('cname') != domain:
            raise RuntimeError(f'{project}: Pages domain is not configured; run --setup first.')
        dispatch(api, repo)
        print(f'{project}: publishing dispatched')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('projects', nargs='*', metavar='PROJECT', help=', '.join(PROJECTS) + ' (default: all)')
    modes = parser.add_mutually_exclusive_group()
    for mode in ('setup', 'publish', 'status', 'enforce-https'):
        modes.add_argument('--' + mode, dest='mode', action='store_const', const=mode.replace('-', '_'))
    args = parser.parse_args()
    projects = list(dict.fromkeys(args.projects or PROJECTS))
    if any(project not in PROJECTS for project in projects):
        parser.error('PROJECT must be one of: ' + ', '.join(PROJECTS))
    mode = args.mode or 'publish'
    try:
        template = (ROOT / 'deployment/project-page.yml').read_text(encoding='utf-8') if mode == 'setup' else None
        if template is not None and 'PROJECT_SLUG' not in template:
            raise RuntimeError('Deployment template is missing PROJECT_SLUG.')
        api = GitHub(credential())
        if api.request('GET', '/user').get('login', '').lower() != OWNER:
            raise RuntimeError(f'The credential must authenticate as {OWNER}.')
        for project in projects:
            run_project(api, project, mode, template)
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
