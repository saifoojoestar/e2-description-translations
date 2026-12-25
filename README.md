# E2 catalog translations

GitHub Actions runs the official LibreTranslate image on a standard Linux runner twice daily, at 01:23 and 13:23 UTC. Scheduled starts can be delayed. Use **Actions → Refresh descriptions → Run workflow** with a space-separated list such as `ar fr` or `all` to refresh manually. Check scheduled runs after 60 days of repository inactivity, since GitHub can disable inactive schedules.

The only input is the public E2 catalog. The runner binds LibreTranslate to loopback, uses English source text and only loads models for changed languages. Each target file maps SHA-256 digests of normalized public descriptions to translated text. Identical input is reused and modified source text gets a new key. No Cloudflare credentials are required. The storefront checks the current published description before serving any translation and renders the output as text. Machine translation can make mistakes. Always refer to the original terms.

Files here are public and previous versions remain in Git history. Never add private catalog data, orders or credentials.
