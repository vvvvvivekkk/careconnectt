import subprocess
import os

def run_command(command, cwd=None):
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=cwd)
    if result.stdout:
        print(f"STDOUT: {result.stdout.strip()}")
    if result.stderr:
        print(f"STDERR: {result.stderr.strip()}")
    return result

project_dir = r"c:\Users\chunk\Desktop\Viv\Proj"
os.chdir(project_dir)

# Clear existing .git folder to fix root issue
if os.path.exists(".git"):
    import shutil
    shutil.rmtree(".git", ignore_errors=True)

run_command("git init")
run_command('git remote add origin "https://github.com/vvvvvivekkk/careconnectt.git"')
run_command("git add .")
run_command('git commit -m "Initial commit — Fixed folder structure — HealthSync Comprehensive Healthcare Platform"')
run_command("git push -u origin master --force")
