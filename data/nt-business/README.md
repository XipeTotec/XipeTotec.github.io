# NT Business Finder

Search and filter page over Northern Territory businesses found in public sources: NT Government and council tender awards, NT and Commonwealth grant lists, industry awards, news, and the Supply Nation and NTIBN directories.

- `businesses.json`: the public data. Each business has a stable ID (`NTB-xxxxxxx`) that matches column P of the private prospects workbook.
- Eligibility ratings, size tiers, finance signals and evidence notes are **not** in this repository.

## Adding the private fields later

The page can merge private fields by ID from an encrypted file, so they stay unreadable without a password:

1. Keep the private fields file (`{"NTB-xxxxxxx": {"el": ..., "t": ..., "fs": ..., "ev": ..., "val": ...}}`) on your own computer.
2. Run `node encrypt-private.mjs path/to/private-fields.json` and choose a long password.
3. Commit only the `private.enc` it writes, next to `index.html`. An "Unlock full data" button then appears; the password is checked in the browser and never sent anywhere.

The encrypted file is still public, so its safety rests on the password's length. Don't commit the unencrypted file or put the password in the repository.
