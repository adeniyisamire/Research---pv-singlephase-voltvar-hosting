# Step-by-step: put your project on GitHub, then get a DOI from Zenodo

You do these steps yourself (I can't log in to your accounts). Button names on websites change, so if a label differs slightly, look for the closest one. A parent or guardian should be nearby for the account sign-ups, because you are under 18 and sites have age rules.

## Part A. Prepare your computer (once)
1. Install Git: go to git-scm.com, download it, and install with the default choices.
2. Create a GitHub account at github.com if you don't have one. Pick a username you are happy to have public.
3. Unzip `github_repo.zip`. You get a folder called `github_repo`. Remember where it is.

## Part B. Put the folder on GitHub
1. On github.com, click the **+** at the top right, then **New repository**.
2. Repository name: for example `pv-singlephase-voltvar-hosting`.
3. Choose **Public**. Leave "Add a README", ".gitignore" and "license" **unchecked** (the folder already has them). Click **Create repository**.
4. GitHub now shows a page with a web address like `https://github.com/YOUR-USERNAME/pv-singlephase-voltvar-hosting.git`. Copy it.
5. Open a terminal in the `github_repo` folder. On Windows: open the folder, click the address bar, type `cmd`, press Enter. On Mac: right-click the folder, choose "New Terminal at Folder".
6. Run these commands one at a time (replace the address with yours in the fifth one):
```
git init
git add .
git commit -m "Initial commit: code, results and documentation"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/pv-singlephase-voltvar-hosting.git
git push -u origin main
```
   If Git says it doesn't know who you are, run `git config --global user.name "Samuel I. Adeniyi"` and `git config --global user.email "your-email"` first, then repeat the commit. GitHub may ask you to sign in or use a personal access token instead of a password.
7. Refresh your repository page. You should see the folders `src`, `results`, `docs` and the files `README.md`, `LICENSE`.
8. Open `CITATION.cff` on GitHub (click it, then the pencil icon) and replace `YOUR-USERNAME/YOUR-REPO` with your real repository name. Click **Commit changes**.

## Part C. Do the full rerun and keep the proof (this is the verification step)
1. Install Python 3.12 and a C compiler (gcc) on your computer. On Windows, the easiest way is to use WSL or ask your mentor for help; on Mac run `xcode-select --install`.
2. In the terminal, inside `github_repo`:
```
python -m venv .venv
source .venv/bin/activate        (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
bash scripts/smoke_test.sh       (about 1 minute; must end with SMOKE TEST PASSED)
bash scripts/run_all.sh 2>&1 | tee rerun_log.txt     (several hours; leave the computer on)
```
3. When it finishes, compare the new files with the ones in `results/`. Write down what matched and what did not. Do not hide differences.
4. Edit the **Verification status** section of `README.md` to say exactly what you ran, on what date, and the result. Add `rerun_log.txt` and commit:
```
git add .
git commit -m "Add full rerun log and verification notes"
git push
```
   If something fails, copy the error and send it to me; I'll help fix it. Don't claim a successful rerun until it is.

## Part D. Get the DOI from Zenodo
1. Go to zenodo.org and click **Log in**, then **Log in with GitHub**. Approve the request. Read and accept Zenodo's terms (have a parent or guardian read them with you).
2. Click your name at the top right, then **GitHub**. You see a list of your repositories.
3. Find your repository and flip its switch to **On**.
4. Go back to your repository on github.com. On the right side click **Releases**, then **Create a new release**.
5. Tag: type `v1.0.0`. Title: `Version 1.0.0`. Click **Publish release**.
6. Wait a few minutes, then return to Zenodo, open your name menu, then **Upload** (or **GitHub**). Your release appears with a DOI that looks like `10.5281/zenodo.1234567`. Click it and check that the title, author name and ORCID are right. Edit the description if needed.
7. Copy the DOI.

## Part E. Finish the paper
1. Send me the DOI, and tell me honestly what happened in Part C.
2. I will put the DOI into the Data availability and Code availability statements and remove those two highlights. I will only do this after the deposit exists. Never put a DOI in the paper before it works.
3. Before step 5 of Part D, check that no personal information is in the files (I found no e-mail addresses or phone numbers) and that the numbers in the manuscript still match `results/`. If you change any code or results later, make a new release and a new DOI.

## If you get stuck
- Git or GitHub problems: paste the exact error message to me.
- Zenodo question about age or terms: ask a parent or guardian, or use Zenodo's support form.
