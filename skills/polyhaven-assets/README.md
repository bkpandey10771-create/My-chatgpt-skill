# Poly Haven access for Claude

This folder contains a Claude skill guide for working with the **full live Poly Haven catalog**:

- HDRIs
- PBR textures / materials
- 3D models
- Highest resolution actually offered by each asset (including 8K/16K/24K where available)

## Use

Load `SKILL.md` as a skill/instruction file in a Claude environment that supports custom skills. Ask Claude to find an asset by subject or use, compare available resolutions, and return the exact official download links.

## Important limitation

This is a no-server skill/instruction pack. It does not host Poly Haven, mirror the assets, or install an MCP server. Claude still needs suitable web/API access to query the live catalog. Actual downloads and Blender imports require download/filesystem/Blender tools in the active environment. A normal Claude Free chat does not automatically receive those capabilities from a GitHub link alone.

## Official Poly Haven API

- Docs and terms: https://polyhaven.com/our-api
- API: https://api.polyhaven.com
- Official API repository: https://github.com/Poly-Haven/Public-API

The live API is free to use, but API integrations must show a **Powered by Poly Haven** credit and send a unique User-Agent. The asset files are CC0. Always inspect the actual file list: not every asset is available in 8K or higher.

