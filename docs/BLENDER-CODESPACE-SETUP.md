# Blender Codespace Setup Backup

Last updated: 2026-12-30

## Verified progress

- Repository: bkpandey10771-create/My-chatgpt-skill
- Codespace: obscure parakeet
- Environment: Ubuntu-based GitHub Codespaces, x86_64
- Python: 3.14.2 (reported by the Codespace)
- Node.js: v24.22.2 (reported by the Codespace)
- Ubuntu package Blender 4.0.2 was installed initially.
- Official Blender Linux archive `blender-5.3.0-linux-x64.tar.xz` was downloaded and extracted under:

  `$HOME/apps/blender-5.3.0-linux-x64/`

- Missing runtime libraries were installed: `libsm6`, `libxrender1`, `libxext6`.
- Verified command:

  ```bash

  "$HOME/apps/blender-5.3.0-linux-x64/blender" -b --factory-startup --python-expr "import bpy; print('BLENDER_TEST_OK', bpy.app.version_string)"

  ```

- Verified output included: `BLENDER_TEST_OK 5.3.0`.

## Important: what is and is not backed up

This file preserves the setup notes and recovery command. The Blender 5.3.0 binary archive and extracted application are in the Codespace home directory, NOT in this GitHub repository. They can disappear if the Codespace is deleted or its storage is lost. Do not assume this note backs up the 388 MB archive.

## Reinstall Blender 5.3.0 in a fresh Codespace

Run:

```bash

sudo apt-get update
sudo apt-get install -y libsm6 libxrender1 libxext6 libegl1 libgl1
mkdir -p "$HOME/apps"
cd /tmp
wget -c -O blender-5.3.0-linux-x64.tar.xz https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz
tar -xf blender-5.3.0-linux-x64.tar.xz -C "$HOME/apps"
"$HOME/apps/blender-5.3.0-linux-x64/blender" --version

```

Then run the background test above.

## Next work

1. Confirm whether a newer official stable Blender release is available before upgrading; do not assume an alpha/daily build is a stable release.
2. Choose and audit a Blender MCP project and confirm its supported Blender version and transport.
3. Test MCP locally in the Codespace before considering any remote endpoint.
4. Never expose an unauthenticated MCP port publicly. MCP tools may execute code in Blender.
5. Configure a secure remote HTTPS/authenticated connection for Claude.ai only after the local test works.

## Secrets and safety

Never commit passwords, API keys, Claude tokens, GitHub tokens, personal access tokens, or other secrets to this repository. Use supported secret storage/environment variables and do not paste secrets into chat.
