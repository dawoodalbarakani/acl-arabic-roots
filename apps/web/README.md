# ACL Web

Next.js App Router frontend for the Arabic roots database. The UI is Arabic-first and RTL, built with Tailwind CSS v4 and shadcn-style primitives under `src/components/ui` (Radix Slot, CVA, Lucide).

Run from repository root with `pnpm dev:web`. API requests are proxied to `ACL_API_INTERNAL_URL` (default `http://127.0.0.1:8017`). Set this in `.env.local` when the API runs elsewhere.
