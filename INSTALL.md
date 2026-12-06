# Install OPES Health Skills in Claude Code

The repository provides one plugin called `opes-health`. Its marketplace is `opes-health-skills`. Each of the 40 skills has a separate slash command. The package check uses Claude Code 2.1.332.

## Install in an application project

Open a terminal at the application repository root and run these commands. They work in Bash and PowerShell.

```sh
claude plugin marketplace add exerateanalytical/opeshealth-skills --scope project
claude plugin install opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

The component inventory should show **Skills (40)**. Project scope writes settings under the target project's `.claude/` directory. Each collaborator installs the plugin in their clone. To use an already approved local checkout instead of fetching from GitHub, give `claude plugin marketplace add` its absolute directory path in the first command.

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
python -m quality.test_wire
python quality/check_openapi.py
claude plugin validate . --strict
claude --plugin-dir . plugin details opes-health
```

Use `python3` where that is the installed executable. The inventory command loads the local directory for this command without editing project plugin settings. To install a reviewed revision, check it out in a separate directory and use that directory as the marketplace source. Keep the directory at the approved revision while the local installation depends on it.

## Update or remove the project installation

```sh
claude plugin marketplace update opes-health-skills
claude plugin update opes-health@opes-health-skills --scope project
claude plugin details opes-health
```

To remove it from this project, run `claude plugin uninstall opes-health@opes-health-skills --scope project`. For an individual skill without plugin packaging, copy its complete directory from `skills/` into a target project's `.claude/skills/` after checking for a same-named skill. That installation uses the unprefixed skill name and receives updates when the directory is replaced.

## References

[Claude Code plugin commands](https://code.claude.com/docs/en/plugins/cli-reference) · [Installing and managing plugins](https://code.claude.com/docs/en/plugins/install) · [Claude Code 2.1.332 release](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)
