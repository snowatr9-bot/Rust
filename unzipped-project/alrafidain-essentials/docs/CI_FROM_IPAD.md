# Running the Windows check from an iPad
1. In Safari, sign in at github.com and create a **private** repository.
2. Add file > Upload files: choose the project zip from the Files app. Commit.
3. Add file > Create new file, name it `.github/workflows/verify.yml`, paste the contents of tools/verify.yml. Commit.
4. Actions tab: wait for both jobs. Open each run and download `results-windows-latest` and `results-ubuntu-latest`.
A hosted runner is Windows Server, not a desktop PC: START.bat, the browser on Windows and your own photos remain untested.
