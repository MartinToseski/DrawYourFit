To set up the testing environment:
On MAC/Linux:

Install poetry:
# curl -sSL https://install.python-poetry.org | python3 -

Add poetry bin directory to configuration file:
#nano ~/.zshrc
Scroll down and add this line (the specific path will be printed in the output of the previous command)
# export PATH="$HOME/.local/bin:$PATH"
Save and exit the file

Refresh the config:
# source ~/.zshrc

Verify the installation:
# poetry --version

Navigate to /backend folder and run:
# poetry install

On Windows:

Open PowerShell and run this command:
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -

Add poetry folder to environment variables:
Start menu -> Edit the system environment variables -> Environment variables -> User variables
-> Path -> Edit -> New
paste this path replacing "YourUser" with your Windows username
# C:\Users\YourUser\AppData\Roaming\Python\Scripts
Click OK

Close and reopen PowerShell, and verify the installation:
# poetry --version

Navigate to /backend folder and run:
# poetry install