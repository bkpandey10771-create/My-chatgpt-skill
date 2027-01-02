---
name: polyhaven-assets
description: Search, inspect, select, and retrieve Poly Haven HDRIs, PBR textures, and 3D models at the highest resolution actually available. Use when creating 3D scenes, materials, lighting, environments, or Blender projects.
---

# Poly Haven asset skill

## Goal

Use the full live Poly Haven catalog on demand: **HDRIs, PBR textures, and 3D models**. Do not rely on a small hard-coded asset list or assume the catalog is bundled in this repository.

Official sources:

- Website: https://polyhaven.com/
- API documentation and terms: https://polyhaven.com/our-api
- Public API: https://api.polyhaven.com
- Official API source: https://github.com/Poly-Haven/Public-API

## Important operating rules

1. Search the live catalog when the user asks for an asset. The catalog changes over time.
2. Search all three asset types when the request is broad; otherwise filter to the requested type:
   - `hdris`
   - `textures`
   - `models`
3. Never claim that every asset is 8K. Inspect each asset's actual file list and choose its highest available resolution. Some assets offer 8K, 16K, 24K or other sizes; others offer less.
4. Before downloading, show the user the asset name, type, chosen resolution, format, approximate file size (when available), and direct source link. Warn about very large downloads.
5. Download only the assets needed for the current project. Do not mirror the entire catalog into this Git repository.
6. Do not invent asset IDs, formats, maps, resolutions, file sizes, or download URLs. If API access is unavailable, say so and provide the official Poly Haven page/search route instead.
7. Use only tools actually available in the current Claude environment. A skill file does not itself grant network, filesystem, Blender, or download permissions.
8. For actual scene integration, use Blender or filesystem tools only if the environment provides them and the user has authorized the operation. Otherwise give clear import steps.
9. Keep the Poly Haven credit visible in any interface built on the live API: **Powered by Poly Haven**. The API requires a unique User-Agent for API requests; use an honest project identifier such as `MyChatGPTSkill/1.0 (https://github.com/bkpandey10771-create/My-chatgpt-skill; Claude 3D asset workflow)` when the HTTP client permits setting it. Never pretend a request succeeded if the environment cannot set the required header or access the API.

## Live API workflow

Use the documented public endpoints:

- `GET https://api.polyhaven.com/types` — available asset types.
- `GET https://api.polyhaven.com/assets?type=all` — full catalog metadata.
- `GET https://api.polyhaven.com/assets?type=hdris` — HDRIs.
- `GET https://api.polyhaven.com/assets?type=textures` — PBR textures.
- `GET https://api.polyhaven.com/assets?type=models` — 3D models.
- `GET https://api.polyhaven.com/files/{asset_id}` — downloadable files, formats, resolutions, sizes, hashes, and dependencies where supplied.

The API documentation is authoritative. Follow its current schema if it changes.

### Search and selection

1. Convert the user's request into useful search terms (subject, material, environment, style, intended use).
2. Search the catalog by type and inspect metadata such as name, description, category, tags, dimensions, and maximum resolution.
3. Return a small relevant shortlist with the official Poly Haven asset page and preview/thumbnail where available.
4. For a requested resolution such as 8K, select that exact resolution if available. If not, clearly state the highest available alternative. For “highest”, select the largest resolution actually listed in the files response.
5. For models, inspect the returned formats and include/dependency files. Prefer a ready-to-use format compatible with the user's target app; do not assume every model has every format.
6. For textures, inspect the available map set (for example base color/albedo, roughness, normal, displacement/height, ambient occlusion, metallic) and download only maps that actually exist for that asset.
7. For HDRIs, inspect available resolutions and formats. Offer EXR when the user's renderer supports it and HDR when compatibility is more important; only offer formats present in the API response.

### Download and verification

- Use the exact `url` values returned by `/files/{asset_id}`.
- Preserve the original filenames and folder structure where practical.
- If the API supplies file size and MD5, verify the downloaded file against them when a local tool supports verification.
- For Blender files with dependencies, download the required include files as well; do not provide an incomplete .blend package.
- Report completion only after the tool confirms the files exist. If the current environment cannot download files, return the official direct links and explain that the user must download them.

## Blender guidance

When Blender access is available:

- Import models using a supported returned format.
- Build PBR materials by connecting only the maps that exist in the asset response.
- Set color space appropriately: color/albedo maps as color data; roughness, metallic, normal, AO, and displacement maps as non-color data where appropriate.
- Set up HDRI lighting with an environment texture and world shader, using the chosen file.
- Preserve the source asset name and Poly Haven credit in project notes.

When Blender access is not available, provide concise manual import instructions instead of claiming to have modified a scene.

## No-server / browser-only limitation

This repository contains instructions, not a hosted proxy or an always-running MCP server. Claude can use the skill only when the skill is actually loaded and the current Claude environment has suitable web/API tools. A normal Claude Free chat does not gain automatic download, local-file, or Blender control merely because this GitHub repository exists. If those tools are absent, help the user with live asset links and manual browser downloads; do not claim full automation.
