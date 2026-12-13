# Git repository release steps

Use the team's real repository URL and each member's own Git identity. The project brief checks genuine commit history, so do not create commits under another member's name or invent contributions.

From the extracted `NileCool_IDSS` folder:

```bash
git init
git branch -M main
git add .
git commit -m "Add NileCool inventory decision support system"
git remote add origin <TEAM_REPOSITORY_URL>
git push -u origin main
```

After every team member has committed their actual work and the final version is reviewed:

```bash
git tag v1.0
git push origin v1.0
```

Add the instructor to the private repository if required by the course. Replace `<TEAM_REPOSITORY_URL>` with the team's real URL; do not submit the placeholder.
