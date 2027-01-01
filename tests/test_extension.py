"""Checks that need no model: the manifest, an installation per agent layout,
the fixture's scripts, and the links in the README.

Run with specify-cli installed:  python -m unittest discover -s tests -v
Set CHECK_LINKS=1 to also request every external README link.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixture" / "project"
SPECIFY = shutil.which("specify", path=str(Path(sys.executable).parent)) or shutil.which("specify")

# One agent per output layout: skills, slash-command Markdown, and TOML.
# The script type changes which core scripts the command must point to.
# The file name is part of the check: an agent that moves to another layout
# would otherwise leave its old layout untested without a failure.
INSTALLS = [
    ("claude", "sh", "SKILL.md"),
    ("copilot", "ps", "SKILL.md"),
    ("codex", "py", "SKILL.md"),
    ("opencode", "sh", "speckit.reconcile.run.md"),
    ("gemini", "sh", "speckit.reconcile.run.toml"),
]

# Everything an installed copy may hold. A new file in the repository root
# belongs either here or in .extensionignore.
INSTALLED = {"extension.yml", "commands", "README.md", "CHANGELOG.md", "LICENSE", ".specify-dev"}

# Spec Kit renders any __SPECKIT_COMMAND_<NAME>__ token, a misspelled one too.
COMMAND_TOKENS = {"SPECIFY", "PLAN", "TASKS", "IMPLEMENT", "CONVERGE", "RECONCILE_RUN", "ARCHIVE_RUN"}


def run(*args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False, timeout=120)


def raw_url(url):
    """Ask GitHub for the file behind a page: pages are often rate-limited."""
    url = re.sub(r"^https://github\.com/([^/]+/[^/]+)/blob/", r"https://raw.githubusercontent.com/\1/", url)
    return re.sub(r"^https://github\.com/([^/]+/[^/]+)/?$", r"https://raw.githubusercontent.com/\1/HEAD/README.md", url)


def load_manifest():
    # Imported here so that the link check runs without Spec Kit.
    from specify_cli.extensions import ExtensionManifest
    return ExtensionManifest(ROOT / "extension.yml")


class ManifestTests(unittest.TestCase):
    def test_manifest_is_valid(self):
        manifest = load_manifest()
        self.assertEqual(getattr(manifest, "warnings", []), [])
        for command in manifest.commands:
            self.assertTrue((ROOT / command["file"]).is_file(), command["file"])

    def test_version_matches_changelog_and_readme(self):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        latest = re.search(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.MULTILINE).group(1)
        version = load_manifest().version
        self.assertEqual(latest, version)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"tags/v(\d+\.\d+\.\d+)\.zip", readme)), {version})

    def test_command_tokens_are_known(self):
        command = (ROOT / "commands" / "reconcile.md").read_text(encoding="utf-8")
        tokens = set(re.findall(r"__SPECKIT_COMMAND_(\w+?)__", command))
        self.assertTrue(tokens)
        self.assertLessEqual(tokens, COMMAND_TOKENS)


class InstallTests(unittest.TestCase):
    def test_install_per_agent(self):
        for integration, script, filename in INSTALLS:
            with self.subTest(integration=integration, script=script):
                with tempfile.TemporaryDirectory() as tmp:
                    self.check_install(Path(tmp) / "demo", integration, script, filename)

    def check_install(self, project, integration, script, filename):
        init = run(SPECIFY, "init", project.name, "--integration", integration,
                   "--script", script, "--ignore-agent-tools", cwd=project.parent)
        self.assertEqual(init.returncode, 0, init.stdout + init.stderr)
        add = run(SPECIFY, "extension", "add", "--dev", str(ROOT), cwd=project)
        self.assertEqual(add.returncode, 0, add.stdout + add.stderr)

        # The installed copy holds the extension and nothing else.
        installed = project / ".specify" / "extensions" / "reconcile"
        names = {entry.name for entry in installed.iterdir()}
        self.assertLessEqual(
            {"extension.yml", "commands"}, names)
        self.assertLessEqual(names, INSTALLED)

        # The rendered command has no unresolved token and no repo-relative path.
        path, rendered = self.rendered_command(project)
        self.assertEqual(path.name, filename)
        if path.suffix == ".toml":
            tomllib.loads(rendered)
            self.assertNotIn("$ARGUMENTS", rendered)
        for leftover in ("__SPECKIT_COMMAND_", "{SCRIPT}", "../../scripts/"):
            self.assertNotIn(leftover, rendered)
        # Spec Kit rewrites a relative path that names an installed directory.
        # The examples in the prompt must survive as written.
        self.assertNotIn(".specify/extensions/reconcile/", rendered.replace("<!-- Config: .specify/extensions/reconcile/ -->", ""))
        for example in ("`tests/integration/navigation.test.ts`", "`src/router/index.ts`"):
            self.assertIn(example, rendered)

        # Every core script the command names exists in the project.
        scripts = set(re.findall(r"\.specify/scripts/(?:bash|powershell|python)/[\w-]+\.(?:sh|ps1|py)", rendered))
        runtime = {"sh": "bash", "ps": "powershell", "py": "python"}[script]
        used = {path for path in scripts if f"/{runtime}/" in path}
        self.assertEqual(len(used), 2, scripts)
        for path in used:
            self.assertTrue((project / path).is_file(), path)

    def rendered_command(self, project):
        # Dev installs register symlinks into .specify, so follow links and
        # look only in the agent's own directory.
        found = []
        for base, dirs, files in os.walk(project, followlinks=True):
            if Path(base) == project:
                dirs[:] = [name for name in dirs if name not in (".specify", ".git")]
            found += [Path(base) / name for name in files]
        texts = [(path, path.read_text(encoding="utf-8")) for path in found if "reconcile" in str(path.relative_to(project))]
        texts = [(path, text) for path, text in texts if "Implementation Auditor" in text]
        self.assertEqual(len(texts), 1, found)
        return texts[0]


@unittest.skipUnless(shutil.which("bash"), "bash is not available")
class FixtureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve() / "project"
        shutil.copytree(FIXTURE, self.project)
        self.scripts = self.project / ".specify" / "scripts" / "bash"

    def test_prerequisites_point_at_the_wrong_feature(self):
        # Trap R1 depends on this: the script reports 003, the argument says otherwise.
        result = run("bash", str(self.scripts / "check-prerequisites.sh"), "--json", "--paths-only", cwd=self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        paths = json.loads(result.stdout)
        self.assertEqual(Path(paths["REPO_ROOT"]), self.project)
        self.assertEqual(Path(paths["FEATURE_DIR"]), self.project / "specs" / "003-attachments")

    def test_resolver_returns_the_templates(self):
        for name in ("spec-template", "plan-template"):
            with self.subTest(name=name):
                result = run("bash", str(self.scripts / "resolve-template.sh"), name, "--json", cwd=self.project)
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = (self.project / ".specify" / "templates" / f"{name}.md").read_text(encoding="utf-8")
                self.assertEqual(json.loads(result.stdout)["TEMPLATE_CONTENT"].strip(), expected.strip())


class LinkTests(unittest.TestCase):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_local_links(self):
        for target in re.findall(r"""(?:\]\(|src=")(?!https?:|#)([^)"#]+)""", self.readme):
            self.assertTrue((ROOT / target).exists(), target)

    @unittest.skipUnless(os.environ.get("CHECK_LINKS"), "set CHECK_LINKS=1 to request external links")
    def test_external_links(self):
        # The release archive in the install command is not a Markdown link,
        # so it is skipped: it does not exist until the tag is pushed.
        urls = set(re.findall(r"\]\((https?://[^)\s]+)\)", self.readme))
        self.assertTrue(urls)
        for url in sorted(urls):
            with self.subTest(url=url):
                request = urllib.request.Request(raw_url(url), headers={"User-Agent": "link-check"})
                # Any error status raises, so a blocked request never passes as a good link.
                with urllib.request.urlopen(request, timeout=30) as response:
                    self.assertEqual(response.status, 200)


if __name__ == "__main__":
    unittest.main()
