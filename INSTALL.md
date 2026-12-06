# Installation

From a target project root, after extracting the archive:

```bash
mkdir -p .claude/skills
cp -R /path/to/opes-healthcare-engineering-skills/skills/. .claude/skills/
```

PowerShell:

```powershell
New-Item -ItemType Directory -Force .claude/skills
Copy-Item -Recurse C:/path/to/opes-healthcare-engineering-skills/skills/* .claude/skills/
```

Review existing skill names before copying to avoid overwriting. Start with a synthetic sandbox. Ask Claude to use the relevant skill and report unmet gates.
