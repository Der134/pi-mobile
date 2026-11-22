#!/system/bin/sh
set -e
SUPPORT=/data/user/0/com.pipocket.pipoc/files
NODE=/data/app/~~1nY0PYQrEeyOXZTs1Lwadw==/com.pipocket.pipoc--B7M2NzCkLhio0horSG4qA==/lib/x86_64/libnode.so
export HOME="$SUPPORT"
export PI_CODING_AGENT_DIR="$SUPPORT/pihome"
export LD_LIBRARY_PATH="$SUPPORT/node_libs"
export OPENSSL_CONF=/dev/null
exec "$NODE" "$SUPPORT/pi-apk/dist/bundle/cli.js" uninstall npm:pi-subagents
