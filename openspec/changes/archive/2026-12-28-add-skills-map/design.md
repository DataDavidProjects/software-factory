# Design

- The roles stay the same in each project. Only the skills change, so the walls stay the same too.
- The hook gives the names, not the skill text. The role loads the text with the Skill tool. This works for project, user and plugin skills.
- The `skills` field of a role file is static. A plugin file cannot name the skills of one project.
- A map that does not load does not stop the role. The role reports it.
- A hook cannot force a role to load a skill.
