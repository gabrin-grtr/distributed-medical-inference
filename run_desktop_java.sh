#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/pc3_distributed_system/clients/client_desktop_java"
javac -d . DesktopDiagnosticApp.java
java client.DesktopDiagnosticApp "$@"
