# graff-skills

A public catalog of Agent Skills (`SKILL.md` playbooks) for [graff](https://github.com/justrach/codegraff) and the CodeGraff app.

Each folder is one skill. graff and the CodeGraff app already load skills from personal and project directories. Clone or copy a folder there.

## Install

Personal, for graff:

```sh
git clone https://github.com/justrach/graff-skills.git
mkdir -p ~/.codegraff/skills
cp -R graff-skills/mcp-setup ~/.codegraff/skills/mcp-setup
```

The CodeGraff app still reads `~/.harness/skills`. Copy the same folder there if that is the directory you already use.

This project only:

```sh
mkdir -p .harness/skills
cp -R path/to/graff-skills/skill-creator .harness/skills/skill-creator
```

A skill is a directory with a `SKILL.md`. Frontmatter needs `name` and `description`. The body loads on demand.

## Template

Copy `_template/` and fill in the frontmatter plus the steps a future session would otherwise forget.

by Standard Harness
