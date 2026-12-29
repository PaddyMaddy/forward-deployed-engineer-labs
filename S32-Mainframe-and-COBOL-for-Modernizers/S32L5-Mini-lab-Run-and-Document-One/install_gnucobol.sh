#!/usr/bin/env bash
# Install GnuCOBOL 3.2 with indexed-file support (Berkeley DB) on Ubuntu 24.04 / WSL 2. Takes about 5 minutes.
# (Ubuntu's own package "gnucobol3" is 3.1.2; the course uses the current release 3.2.)
set -euo pipefail
sudo apt-get update
sudo apt-get install -y build-essential libgmp-dev libdb-dev libncurses-dev libxml2-dev libjson-c-dev curl
cd /tmp
curl -fsSLO https://ftp.gnu.org/gnu/gnucobol/gnucobol-3.2.tar.xz
tar xf gnucobol-3.2.tar.xz && cd gnucobol-3.2
./configure --prefix=/usr/local --with-db
make -j"$(nproc)"
sudo make install && sudo ldconfig
cobc --version | head -1
cobc --info | grep "indexed file handler"
