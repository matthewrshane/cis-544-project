# Genetic Algorithm-Based Automated Network Attack Detection in a Simulated Network Environment

This project was developed for CIS-544 in the Spring 2026 semester at UMassD. This document includes information on project requirements, steps to build the project, and how to run the project code.

## Requirements

### Docker

Docker is a container engine, which allows for applications to be run in a sort
of independent environment, similar (but not equal) to a virtual machine. If you
are on Linux, you can opt for [installing just the
engine](https://docs.docker.com/engine/install/), but for Windows or Mac users
you must install Docker Desktop (you can also choose to install this on Linux).

Installing Docker Desktop differs slightly based on operating system, so the
major three are described below (also more extensively in [Docker's
documentation](https://docs.docker.com/desktop/)).

#### Windows

[Docker Desktop for
Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
requires the use of either
[Hyper-V](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/get-started/install-hyper-v?tabs=powershell&pivots=windows)
or [WSL](https://learn.microsoft.com/en-us/windows/wsl/install). Hyper-V is only
supported on Pro and Enterprise versions of Windows, so it's recommended to use
WSL instead. Instructions for installing WSL can be found in the
[WSL](#wsl-windows-only) section below.

Then, follow the instructions from Docker to install as you would any program.

#### Mac

[Docker Desktop for
Mac](https://docs.docker.com/desktop/setup/install/mac-install/) doesn't require
any extra software packages to be installed first. Follow the instructions
provided by Docker to install like any other software, or follow the alternate
command line instructions on the same page.

#### Linux

[Docker Desktop for Linux](https://docs.docker.com/desktop/setup/install/linux/)
has separate instructions for each supported Linux distribution. Follow the
specific instructions for your Linux setup. Alternatively, you can opt to just
install the Docker engine, but you lose out on some features for visually
inspecting images and containers.

### Python

Although the Docker container will handle running Python, you will still need
Python installed locally for code highlighting and other IDE features. You
likely already have Python installed, but if not below are resources for
installation based on operating system. Any Python 3 version should suffice for
this project, but opting for a release after Python 3.11 is your best option at
the time of writing.

#### Windows

The Python installer can be downloaded from the [Python
downloads](https://www.python.org/downloads/) page. From there, install as you
would any software.

#### Mac

The Python installer can be downloaded from the [Python downloads for
Mac](https://www.python.org/downloads/macos/) page. From there, install as you
would any software.

#### Linux

Installation will vary by distribution. Some examples include:

- Ubuntu/Debian-based: `sudo apt update` followed by `sudo apt install python3`.

- Fedora/RHEL-based: `sudo dnf install python3`

- Other distros: Consult the internet.

### Make

This allows you to use the provided `Makefile` which simplifies building and
running code. While the underlying commands can be run manually, using make
simplifies these processes significantly. Once again, installation can be broken
up by operating system.

#### Windows

You can install make using one of the following package managers.

Follow the instructions to install [Chocolatey](https://chocolatey.org/install).
Then run `choco install make` from the command line.

Follow the instructions to install [Scoop](https://scoop.sh/), or install
directly from the command line using
```
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
```

Then install make using `scoop install make` from the command line.

#### Mac

Install Homebrew if you don't already have it installed. To do this, open a
terminal and execute `/bin/bash -c "$(curl -fsSL
https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`.

Then, install make with `brew install make`.

#### Linux

Many distributions come with `make` installed, and if not they often have a
`build-essential` package that can be installed, which includes make.

For instance, Debian-based systems can use `sudo apt update` followed by `sudo
apt install build-essential` or `sudo apt install make`.

Other distributions may require the use of `apk install make` or similar
commands, and a [quick Google
search](https://www.google.com/search?q=install+make+on+linux&) will likely give
you more detailed info.

### WSL (Windows only)

To install WSL, open a new PowerShell terminal as administrator and enter `wsl
--install`. Follow the prompts to install the default Ubuntu distribution. If
necessary, follow the [WSL best practices
guide](https://learn.microsoft.com/en-us/windows/wsl/setup/environment#set-up-your-linux-username-and-password)
to finish setting up your WSL development environment.

## Build Steps

### Building All Images

To build all the images necessary to run the program, simply run `make build` which will handle building each image automatically.

### Building Individual Images

If you instead want to build only one image (or more likely re-build an image) there exists commands to build each image separately:

- `make build-attack`: Builds the attacker node.

- `make build-client`: Builds the client node.

- `make build-server`: Builds the server node.

- `make build-monitor`: Builds the monitor node.

Note that most containers rely on others, so you will likely need to build the entire project at least once first before you can execute the program.

## Usage Instructions

### Running the Client, Server, and Monitor

To run the bulk of the program, which handles generating and capturing normal traffic, you can execute `make up`. From here, capture files should begin appearing in the `data/captures` directory, or wherever you configure them to go in the `.env` file.

### Running the Attacker

You have two choices when running network attacks: manually or automatically. To run the manual network attack script, execute `make attack`. This will prompt you to choose one attack at a time to execute.

To instead allow attacks to randomly execute in the background, simulating real-world random attacks, execute `make attack-auto`. This executes detached, so you will need to check the logs for more information. If the main log has too many other messages, you can individually inspect this node using `docker compose logs attacker-auto -f`.

### Training the Model

To train the model, make sure you have generated some training data beforehand using the client and attacker nodes to generate traffic. Then, simply run `make train` to launch the training script, and follow the instructions provided to label each set of features with the correct attack type. Once you have labeled all pending capture files, the model will automatically be trained, and the results of the testing split are printed. At any point in time, you can run this command again to retrain the model, and only newly generated packet files will need to be labeled.

Note that a pretrained model has been provided, which will be overridden if you choose to train the model.

### Analyzing Traffic

Once you have a trained model, it's time to test the IDS in action. To run the analysis script, execute `make analyze`. From here, every time a new packet capture file is produced, it will be analyzed, and the classification will be predicted.

Try opening a second terminal and launching the manual attack script to see how the model predicts network attacks in real-time!

### Utility Functions

To shut down all running containers (including stopping the generation of packet captures), run `make down`.

To see what all containers have been doing in the background, execute `make logs`, where any print statements from containers running in the background are located. You can exit this log using `Ctrl + C`.

To check which containers are currently running, use `make ps`.

To shut down all containers and remove any extra unnecessary Docker artifacts, run `make clean`.