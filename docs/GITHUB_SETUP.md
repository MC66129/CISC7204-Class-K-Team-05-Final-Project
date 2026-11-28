# GitHub Setup — CISC7204 Team 05

The course requires a **public GitHub repository** containing the project
components. The archive includes a `GITHUB_URL.txt` placeholder; replace it with
the real URL before submission.

## Recommended repository name

```text
cisc7204-Class_K-Team_05-FinalProject
```

## Steps

1. Create a public repository on GitHub (empty, no README).
2. From the archive root:

```powershell
git init
git add .
git commit -m "CISC7204 Team 05 final project"
git branch -M main
git remote add origin https://github.com/<account>/cisc7204-Class_K-Team_05-FinalProject.git
git push -u origin main
```

3. Copy the repository URL into `GITHUB_URL.txt`.
4. Make sure the repository is **public**, not private.
5. Check that the repository includes:

```text
README.md
requirements.txt
GITHUB_URL.txt
data/
notebooks/
analysis/
docs/
visuals/
```

## Important

- Do not upload the raw DfT CSV if the repository has a file-size limit; use the
  download manifest and `tools/fetch_data.py` instead. The archive can still
  contain the full raw data.
- Do not commit credentials, tokens or personal data.
- If GitHub blocks a file over 100 MB, use Git LFS or exclude the raw collision
  CSV from the repository and document the official download URL.
- The public URL in `GITHUB_URL.txt` must match the actual repository.
