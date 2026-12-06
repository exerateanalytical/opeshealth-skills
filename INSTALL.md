# Install OPES Health Skills in Claude Code

The repository provides one plugin called `opes-health`. Its marketplace is `opes-health-skills`. Each of the 40 skills has a separate slash command. The package check uses Claude Code 2.1.332.

## Install in an application project

Open a terminal at the application repository root. The commands below work in Bash and PowerShell. These commands pin the tested 3.3.1 release. Git commit pins require Claude Code 2.1.324 or later.

```sh
claude plugin marketplace add 'exerateanalytical/opeshealth-skills#ba6bffce67327e98a6ccef22b824faf4430c3d5f' --scope project
claude plugin install opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

The component inventory should show **Skills (40)**. Run `claude plugin list` to check that `opes-health@opes-health-skills` is enabled at project scope, and `claude plugin marketplace list --json` to inspect the source and pinned revision.

The commands record the marketplace and enabled plugin in the application's `.claude/settings.json`. Teams can commit that file to share the declaration. In a fresh clone with an empty Claude Code cache, run the marketplace registration and plugin installation commands in order on that machine. In an interactive session, Claude Code applies the project's marketplace settings after the user trusts the folder.

Start a Claude Code session in the application project. In an existing session, run `/reload-plugins`. For example, enter:

```text
/opes-health:clinical-referrals Trace the synthetic referral from the sender's work queue through recipient acknowledgment, rejection and follow-up. Identify the event and responsible role at each step.
```

The plugin contains engineering instructions for work on software. Use synthetic records for examples. Repository validation and plugin installation can run without submitting any model prompt. Interactive skill use requires the user's configured Claude Code model access.

## Verify a checkout or release offline

The package checks use Python 3.11 or later, jsonschema 4.25.1, PyYAML 6.0.3 and openapi-spec-validator 0.7.2. In a connected build environment install the Python dependencies into a virtual environment with `python -m pip install jsonschema==4.25.1 PyYAML==6.0.3 openapi-spec-validator==0.7.2`. For disconnected review, preinstall these dependencies and Claude Code from your approved software distribution. From the unpacked repository root, run:

```sh
python validate.py
python model_tests.py
python -m quality.test_product_workflows
python -m unittest quality.test_audit_guide quality.test_clinical_pathways quality.test_expected_results quality.test_consultation_queue
python -m quality.test_wire
python quality/check_openapi.py
claude plugin validate . --strict
claude --plugin-dir . plugin details opes-health
```

Use `python3` where that is the installed executable. The inventory command loads the local directory for this command without editing project plugin settings. To install a reviewed revision, check it out in a separate directory and use that directory as the marketplace source. Keep the directory at the approved revision while the local installation depends on it.

## Update or remove the project installation

To upgrade an existing project pinned to an earlier release, run these commands from the project root. The first changes the marketplace revision and the second upgrades the installed plugin. Start a new Claude Code session to load the new version.

```sh
claude plugin marketplace add 'exerateanalytical/opeshealth-skills#ba6bffce67327e98a6ccef22b824faf4430c3d5f' --scope project
claude plugin update opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

The release pin keeps refreshes on the recorded commit. To adopt another reviewed release, use its published commit and check that its plugin manifest declares a new version. Claude Code can reuse the installed payload when the manifest version stays the same. For an exact check, find this plugin's entry for your project path in `plugins/installed_plugins.json` under the Claude Code configuration directory (normally `~/.claude`). Its `gitCommitSha` records the installed revision.

For a project that wants to follow the default branch, omit the `#<commit>` suffix when first adding the marketplace. Refresh a branch-tracking installation with these commands.

```sh
claude plugin marketplace update opes-health-skills
claude plugin update opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

To remove it from this project, run `claude plugin uninstall opes-health@opes-health-skills --scope project`. For an individual skill without plugin packaging, copy its complete directory from `skills/` into a target project's `.claude/skills/` after checking for a same-named skill. That installation uses the unprefixed skill name and receives updates when the directory is replaced.

## References

[Claude Code plugin commands](https://code.claude.com/docs/en/plugins/cli-reference) · [Marketplace source and revision](https://code.claude.com/docs/en/plugins/marketplace-reference) · [Project settings and local installation](https://code.claude.com/docs/en/plugins/loading#enabled-in-project-settings-but-not-installed) · [Claude Code 2.1.332 release](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)
