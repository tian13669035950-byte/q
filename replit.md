# Workspace

## Overview

pnpm workspace monorepo using TypeScript. Each package manages its own dependencies.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Key Commands

- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- `pnpm --filter @workspace/api-server run dev` — run API server locally

See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details.

## External Repository Work

- Cloned `https://github.com/tian13669035950-byte/a` into `upstream-a/`.
- Updated `upstream-a/artifacts/vertex-proxy` to persist subscriptions and node configuration in SQLite, defaulting to `config/vertex_proxy.db`.
- Token retrieval now prioritizes `https://raw.githubusercontent.com/Barabama/FreeNodes/main/nodes/yudou66.txt` and keeps `STRICT_PROXY=1` behavior so token and Vertex traffic do not fall back to direct Racknerd/Replit IPs.
- Added `upstream-a/artifacts/vertex-proxy/deploy.sh`, `.env.example`, and `upstream-a/DEPLOY.md` for one-command deployment and documentation.
- Copied the publishable proxy service into `artifacts/vertex-proxy` and configured `.replit-artifact/artifact.toml` with production run command `bash artifacts/vertex-proxy/deploy.sh`, `STRICT_PROXY=1`, health check `/health`, and root preview path `/`.
- Disabled `.replit-artifact` metadata inside the cloned `upstream-a` backup directories to avoid duplicate publish paths; the active publish target is `artifacts/vertex-proxy`.
