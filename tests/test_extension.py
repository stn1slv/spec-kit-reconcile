"""Checks that need no model: the manifest, an installation per agent layout,
the fixture's scripts, and the links in the README.

Run with specify-cli installed:  python -m unittest discover -s tests -v
Set CHECK_LINKS=1 to also request every external README link.
"""

import importlib.metadata
import importlib.util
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

# The strategy `replace-section` arrived in Spec Kit 1.4.3. Ask for the version
# and not for the module: if the module moves, the tests have to fail, not to be
# skipped. The link check runs without Spec Kit.
HAS_SECTIONS = bool(importlib.util.find_spec("specify_cli")) and tuple(
    int(n) for n in re.findall(r"\d+", importlib.metadata.version("specify-cli"))[:3]) >= (1, 4, 3)

# The anchors of the command's sections, in order, with the heading level. Presets
# name an anchor in `selector`, and the level decides what is replaced with it, so
# a change here breaks those presets. Change this list only in a major version,
# together with the table in the README.
SECTIONS = [
    (2, "user-input"), (3, "input-parsing"), (3, "gap-report-contract"),
    (2, "allowed-sources"),
    (2, "setup"), (3, "resolve-paths"), (3, "load-context"),
    (2, "gap-normalization"), (3, "constitution-rules"), (3, "existing-markers"),
    (2, "clarify"), (3, "withheld-items"),
    (2, "impact-map"),
    (2, "reconciliation"), (3, "re-runs"), (3, "task-warnings"), (3, "missing-sections"),
    (3, "revision-notes"), (3, "update-specification"), (3, "update-plan"),
    (3, "update-tasks"), (3, "design-documents"),
    (2, "sync-impact-report"), (3, "next-step"),
    (2, "done-criteria"),
]

PRESET = """\
schema_version: "1.0"
preset:
  id: "section-check"
  name: "Section check"
  version: "1.0.0"
  description: "Replaces one section of the reconcile command"
  author: "test"
  license: "MIT"
requires:
  speckit_version: ">=1.4.3"
provides:
  templates:
    - type: "command"
      name: "speckit.reconcile.run"
      file: "commands/section.md"
      strategy: "replace-section"
      selector: "revision-notes"
"""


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


def headings(markdown):
    """Level and text of the ATX headings outside fenced blocks, as Spec Kit counts them."""
    found, fence = [], ""
    for line in markdown.splitlines():
        marker = re.match(r" {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        elif heading := re.match(r" {0,3}(#{1,6})[ \t]+(.+?)[ \t]*$", line):
            found.append((len(heading[1]), heading[2]))
    return found


class SectionTests(unittest.TestCase):
    command = (ROOT / "commands" / "reconcile.md").read_text(encoding="utf-8")

    def test_section_anchors_are_stable(self):
        names = headings(self.command)
        for _, name in names:
            # Plain words only, so that the anchor follows from the name.
            self.assertRegex(name, r"^[A-Z][A-Za-z]*(?:[ -][A-Za-z]+)*$")
        self.assertEqual([(level, name.lower().replace(" ", "-")) for level, name in names], SECTIONS)

    def test_no_reference_uses_a_number(self):
        numbered = re.findall(r"\b(?:steps?|checks?|rules?|sections?) \d|(?<![\d.])\b\d\.\d\b(?![\d.])", self.command, re.IGNORECASE)
        self.assertEqual(numbered, [])

    def test_references_name_something_that_exists(self):
        names = {name for _, name in headings(self.command)}
        # "(**Clarify**)", "as **Allowed Sources** says", "the **Phase** rule of **Update Tasks**"
        sections = re.findall(r"\(\*\*([A-Z][^*:]*)\*\*", self.command)
        sections += re.findall(r"\b(?:as|by|from|in|of|under) \*\*([A-Z][^*:]*)\*\*", self.command)
        self.assertGreater(len(sections), 30)
        self.assertEqual(set(sections) - names, set())
        rules = re.findall(r"\*\*([^*]+)\*\* (?:rule|check) (?:of|in|below)\b", self.command)
        self.assertTrue(rules)
        for rule in rules:
            # Once where it is referred to, and once where it is stated.
            self.assertGreater(len(re.findall(rf"\*\*{re.escape(rule)}\W", self.command)), 1, rule)

    def test_readme_lists_every_section(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        listed = re.findall(r"^\| `([a-z-]+)` \|", readme, re.MULTILINE)
        self.assertEqual(listed, [anchor for _, anchor in SECTIONS])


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

    @unittest.skipUnless(HAS_SECTIONS,
                         "this Spec Kit version has no replace-section strategy")
    def test_preset_replaces_a_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            project, preset = Path(tmp) / "demo", Path(tmp) / "preset"
            (preset / "commands").mkdir(parents=True)
            # One entry per name and type is allowed, so this preset replaces one section.
            (preset / "preset.yml").write_text(PRESET, encoding="utf-8")
            (preset / "commands" / "section.md").write_text("The team's own text.\n", encoding="utf-8")
            self.assertEqual(run(SPECIFY, "init", "demo", "--integration", "claude", "--script", "sh",
                                 "--ignore-agent-tools", cwd=tmp).returncode, 0)
            for args in (("extension", "add", "--dev", str(ROOT)), ("preset", "add", "--dev", str(preset))):
                result = run(SPECIFY, *args, cwd=project)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            _, rendered = self.rendered_command(project)
            self.assertRegex(rendered, r"(?m)^### Revision Notes\n+The team's own text\.\n+### Update Specification$")

    @unittest.skipUnless(HAS_SECTIONS,
                         "this Spec Kit version has no replace-section strategy")
    def test_spec_kit_finds_every_section(self):
        from specify_cli.markdown_sections import replace_section
        for _, anchor in SECTIONS:
            with self.subTest(anchor=anchor):
                # Raises when the anchor names no heading, or more than one.
                changed = replace_section(SectionTests.command, "New text.\n", anchor,
                                          preset="test", contribution="test", artifact="test")
                self.assertIn("New text.", changed)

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
