# Publishing n8n-nodes-cadroam (owner steps)

Status: builds and lints clean (`npm run build`, `npm run lint`, n8n-node CLI 1.6.4). Not published.

1. `cd n8n && npm ci && npm run build && npm run lint`
2. Smoke test locally: `npm run dev` (starts n8n with the node loaded). Add a CadRoam API credential with a key (free key: https://api.cadroam.com/trial), then run Read Binary File > CadRoam (Convert, STL) and CadRoam (Get Usage).
3. Publish (needs the owner's npm passkey/2FA): `npm publish --access public` from `n8n/`. `prepublishOnly` runs `n8n-node prerelease`, which blocks a plain publish.
   For n8n verification (listing in the in-app community node browser) n8n expects publishing from GitHub Actions with npm provenance (`npm publish --provenance`, workflow permission `id-token: write`). A plain publish still lets users install by name (Settings > Community Nodes > Install > `n8n-nodes-cadroam`).
4. Optional verification: submit the package at the n8n Creator Portal (https://creators.n8n.io).
5. Bump `version` in `package.json` for each later release.
