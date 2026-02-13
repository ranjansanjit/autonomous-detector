#!/bin/bash

# 1. Install Docker & Docker Compose
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2
sudo systemctl enable --now docker

# 2. Configure Docker to allow our "Insecure" Registry (HTTP)
cat <<EOF | sudo tee /etc/docker/daemon.json
{
  "insecure-registries" : ["192.168.56.10"]
}
EOF
sudo systemctl restart docker

# 3. Download and Extract Harbor (Online Installer)
cd /home/vagrant
wget https://github.com/goharbor/harbor/releases/download/v2.10.0/harbor-online-installer-v2.10.0.tgz
tar xzvf harbor-online-installer-v2.10.0.tgz
cd harbor

# 4. Configure harbor.yml for Vagrant environment
cp harbor.yml.tmpl harbor.yml

# Set hostname to the Vagrant IP
sed -i 's/hostname: reg.mydomain.com/hostname: 192.168.56.10/' harbor.yml

# Disable HTTPS (commenting out lines 13 through 18)
sed -i '13,18s/^/#/' harbor.yml

# 5. Run the installation
sudo ./install.sh