#!/bin/bash

# pgvector Installation Script for Local PostgreSQL Server
# This script installs the pgvector extension for PostgreSQL

set -e

echo "=== pgvector Installation Script ==="
echo ""

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script with sudo or as root"
    exit 1
fi

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    OS_VERSION=$VERSION_ID
else
    echo "Cannot detect OS. Please install manually."
    exit 1
fi

echo "Detected OS: $OS"
echo ""

# Install dependencies based on OS
case $OS in
    ubuntu|debian)
        echo "Installing dependencies for Ubuntu/Debian..."
        apt-get update
        apt-get install -y \
            build-essential \
            git \
            postgresql-server-dev-all \
            postgresql-common
        ;;
    centos|rhel|fedora)
        echo "Installing dependencies for CentOS/RHEL/Fedora..."
        yum install -y \
            gcc \
            make \
            git \
            postgresql-devel
        ;;
    *)
        echo "Unsupported OS: $OS"
        echo "Please install build-essential, git, and postgresql-server-dev manually"
        exit 1
        ;;
esac

# Clone pgvector repository
echo ""
echo "Cloning pgvector repository..."
cd /tmp
rm -rf pgvector
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector

# Build and install
echo ""
echo "Building pgvector..."
make
make install

# Clean up
echo ""
echo "Cleaning up..."
cd /tmp
rm -rf pgvector

echo ""
echo "=== pgvector Installation Complete ==="
echo ""
echo "Next steps:"
echo "1. Restart PostgreSQL: sudo systemctl restart postgresql"
echo "2. Connect to your database and run: CREATE EXTENSION vector;"
echo ""
echo "To verify installation, run in psql:"
echo "  SELECT * FROM pg_available_extensions WHERE name = 'vector';"
echo ""
